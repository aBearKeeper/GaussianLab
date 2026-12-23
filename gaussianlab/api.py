"""Host API. Only engine subprocesses may import CUDA libraries."""
import os
import re
import shutil
import subprocess
import sys
import time
import uuid
from pathlib import Path
from contextlib import contextmanager, ExitStack

from .core import IMAGE_SUFFIXES, ROOT, HOME, METHODS, Error, interpreter, environment, read, write
from .fetch import source
from .fourd import dataset_info

RUNS = HOME / "runs"


def locate(run_id):
    if not re.fullmatch("[0-9a-f]{32}", run_id or ""):
        raise Error("INVALID_RUN_ID", "Expected a 32-digit hexadecimal ID")
    run = RUNS / run_id
    if not (run / "run.json").is_file():
        raise Error("RUN_NOT_FOUND", run_id)
    return run


def result(run_id):
    run = locate(run_id)
    record = read(run / "run.json")
    if record["state"] == "running" and ("pid" in record or time.time() - record["started"] > 30):
        from .process import gpu_slot

        with gpu_slot(run / "worker.lock") as lost:
            if lost:
                record = read(run / "run.json")
                if record["state"] == "running":
                    record.update(
                        state="interrupted",
                        finished=time.time(),
                        error=dict(code="WORKER_LOST", message="Worker exited before completing"),
                    )
                    write(run / "run.json", record)
    if (run / "progress.json").exists():
        record["progress"] = read(run / "progress.json")
    return record


def require_files(folder, names):
    for name in names:
        path = folder / name
        if not path.is_file() or not path.stat().st_size:
            raise Error("ARTIFACT_MISSING", str(path))


def validate_model(model, method):
    root = Path(model["path"])
    iteration = "iteration_" + str(model["iteration"])
    cloud = root / "point_cloud" / iteration
    require_files(cloud, ["point_cloud.ply"])
    with (cloud / "point_cloud.ply").open("rb") as f:
        if not re.search(rb"element vertex [1-9]\d*", f.read(4096)):
            raise Error("ARTIFACT_INVALID", "Missing vertices")
    if method == "4dgs":
        require_files(cloud, ["deformation.pth", "deformation_table.pth", "deformation_accum.pth"])
    else:
        require_files(root / "deform" / iteration, ["deform.pth"])


@contextmanager
def measure(run, phase, spec):
    started = time.monotonic()
    from .process import process_tree

    log = run / (phase + ".gpu.csv")
    with log.open("wb") as out:
        try:
            with ExitStack() as children:
                if shutil.which("nvidia-smi") and phase != "prepare":
                    children.enter_context(
                        process_tree(
                            [
                                "nvidia-smi",
                                "--query-gpu=memory.used",
                                "--format=csv,noheader,nounits",
                                "-i",
                                str(spec["gpu"]),
                                "-lms",
                                "100",
                            ],
                            stdout=out,
                            stderr=subprocess.DEVNULL,
                            handshake=False,
                        )
                    )
                    time.sleep(0.2)
                yield
        finally:
            out.flush()
            values = [int(line) for line in log.read_text().splitlines() if line.strip().isdigit()]
            spec["stats"][phase] = dict(
                seconds=round(time.monotonic() - started, 3),
                samples=len(values),
                device_baseline_mib=values[0] if values else None,
                device_peak_mib=max(values) if values else None,
            )


def run_phase(run, phase, spec):
    from .process import process_tree

    method = "media" if phase == "prepare" else spec["method"]
    python = interpreter(method)
    if not python.is_file():
        raise Error("PYTHON_MISSING", f"Install {method} or bind --python")
    cwd = ROOT if method == "media" else source(method)
    if not cwd.exists():
        raise Error("SOURCE_MISSING", str(cwd))
    if method != "media":
        from .install import patch

        if read(cwd / "source.json") != METHODS[method]:
            raise Error("SOURCE_MISMATCH", "Expected pinned source version")
        patch(method)
    env = environment(python, spec["gpu"])
    env["PYTHONPATH"] = str(ROOT)
    cmd = [str(python), "-u", "-m", "gaussianlab.stage", str(run), phase]
    with (run / (phase + ".log")).open("wb") as output:
        with process_tree(cmd, stdout=output, stderr=subprocess.STDOUT, cwd=cwd, env=env) as proc:
            while proc.poll() is None:
                if (run / "cancel").exists():
                    raise Error("CANCELLED", "Cancellation requested")
                time.sleep(0.2)
            if proc.returncode:
                problem = run / (phase + ".error.json")
                if problem.exists():
                    details = read(problem)
                    raise Error(details.pop("code"), details.pop("message"), **details)
                raise Error(phase.upper() + "_FAILED", f"Process exited {proc.returncode}")


def work(run):
    spec = read(run / "run.json")
    try:
        for phase in spec["phases"]:
            spec.update(phase=phase, log=str(run / (phase + ".log")))
            write(run / "run.json", spec)
            write(run / "progress.json", {"phase": phase})
            if (run / "cancel").exists():
                raise Error("CANCELLED", "Cancelled")
            with measure(run, phase, spec):
                run_phase(run, phase, spec)
            method = spec["method"]
            runtime = run / (phase + ".runtime.json")
            if runtime.exists():
                spec["runtime"] = read(runtime)
            if phase == "prepare":
                spec.update(read(run / "prepared.json"))
                spec["artifacts"]["dataset"] = spec["dataset_path"]
            if phase == "train":
                cfg = read(run / "resolved.json")
                model = dict(
                    path=cfg["model"]["model_path"],
                    iteration=cfg["iterations"],
                    resolved=str(run / "resolved.json"),
                )
                validate_model(model, method)
                spec.update(model=model, config=cfg)
                spec["artifacts"]["model"] = model["path"]
            if phase == "render":
                rendered = (
                    run / "render" / "test" / ("ours_" + str(spec["model"]["iteration"]))
                    if method == "4dgs"
                    else run / "render"
                )
                if len(list((rendered / "renders").glob("*.png"))) != spec["frames"]["test"]:
                    raise Error("ARTIFACT_INVALID", "Incorrect test output count")
                spec["artifacts"]["render"] = str(run / "render")
                if method == "4dgs":
                    spec["artifacts"]["video"] = str(
                        run / f"render/test/ours_{spec['model']['iteration']}/video_rgb.mp4"
                    )
            if phase == "evaluate":
                spec["metrics"] = read(run / "metrics.json")
            if phase == "mesh":
                spec["meshes"] = read(run / "meshes.json")
                spec["artifacts"]["meshes"] = str(run / "meshes")
            if phase == "infer":
                spec["config"] = read(run / "resolved.json")
                spec["inference"] = read(run / "inference/inference.json")
                spec["artifacts"]["ply"] = str(run / "inference/scene.ply")
            spec["completed"].append(phase)
            write(run / "progress.json", dict(phase=phase, step="complete", current=1, total=1))
            write(run / "run.json", spec)
        spec["state"] = "succeeded"
    except Exception as exc:
        spec["error"] = getattr(exc, "data", dict(code="FAILED", message=str(exc)))
        spec["state"] = {
            "CANCELLED": "cancelled",
            "POSE_QUALITY": "needs_input",
            "MASK_REQUIRED": "needs_input",
            "ORDER_REQUIRED": "needs_input",
            "MISSING_INTRINSICS": "needs_input",
        }.get(spec["error"]["code"], "failed")
    spec["finished"] = time.time()
    write(run / "run.json", spec)
    return spec


def execute(action, **args):
    if action == "runs":
        items = []
        for p in RUNS.glob("*/run.json"):
            r = result(p.parent.name)
            items.append(
                {
                    k: r.get(k)
                    for k in ("run_id", "method", "action", "state", "phase", "dataset", "started")
                }
            )
        return {"runs": sorted(items, key=lambda x: x["started"], reverse=True)}
    if action == "result":
        return result(args["run"])
    if action == "status":
        r = result(args["run"])
        return {
            k: r[k]
            for k in ("run_id", "state", "phase", "progress", "error", "log", "pid", "completed")
            if k in r
        }
    if action == "cancel":
        run = locate(args["run"])
        if result(run.name)["state"] == "running":
            (run / "cancel").touch()
        return result(run.name)
    if action not in {
        "reconstruct",
        "prepare",
        "inspect",
        "render",
        "evaluate",
        "extract-mesh",
        "export",
    }:
        raise Error("UNSUPPORTED_OPERATION", action)
    gpu = args.pop("gpu", 0)
    if gpu < 0:
        raise ValueError("Invalid GPU")
    for key in ("frames", "edge", "fps"):
        if args.get(key) is not None and not 0 < args[key] < float("inf"):
            raise Error("INVALID_OPTION", key)
    if args.get("time") is not None and not 0 <= args["time"] <= 1:
        raise Error("INVALID_OPTION", "Mesh time must be in [0,1]")
    if args.get("masks"):
        args["masks"] = str(Path(args["masks"]).resolve())
    background = args.pop("background", False)
    spec = dict(
        action=action,
        run_id=uuid.uuid4().hex,
        state="running",
        started=time.time(),
        gpu=gpu,
        stats={},
        artifacts={},
        completed=[],
        options=args,
    )
    if "run" in args:
        old = result(args["run"])
        method = old["method"]
        if action == "export":
            dest = Path(args["output"]).absolute()
            if any(
                Path(src).resolve() in dest.resolve().parents for src in old["artifacts"].values()
            ):
                raise Error("INVALID_OUTPUT", "Output inside source")
            if not old["artifacts"]:
                raise Error("ARTIFACT_MISSING", "No verified artifacts")
            dest.mkdir(parents=True, exist_ok=False)
            for name, path in old["artifacts"].items():
                if Path(path).is_dir():
                    shutil.copytree(path, dest / name)
                else:
                    shutil.copy2(path, dest / Path(path).name)
            write(dest / "result.json", old)
            return dict(output=str(dest))
        if action not in METHODS[method]["operations"]:
            raise Error("UNSUPPORTED_OPERATION", action)
        if "model" not in old:
            raise Error("ARTIFACT_MISSING", "No verified model")
        validate_model(old["model"], method)
        for k in ("model", "profile", "config", "dataset_path", "frames", "dataset"):
            spec[k] = old[k]
        spec["source_run_id"] = old["run_id"]
        spec["artifacts"]["model"] = old["model"]["path"]
        phases = {
            "render": ["render", "evaluate"],
            "extract-mesh": ["mesh"],
            "evaluate": ["evaluate"],
        }[action]
        if action == "evaluate":
            if "render" not in old["artifacts"]:
                raise Error("ARTIFACT_MISSING", "No verified render")
            spec["render_source"] = old["artifacts"]["render"]
    else:
        path = Path(args["input"]).resolve()
        if not path.exists():
            raise Error("INVALID_DATASET", str(path))
        method = args.get("method")
        native = (path / "transforms_train.json").is_file()
        lon = (path / "transforms.json").is_file() and (path / "images_8").is_dir()
        kind = "dnerf" if native else "dl3dv" if lon else "images" if path.is_dir() else "video"
        if action == "inspect":
            counts = None
            if native:
                counts = dataset_info(path)
            elif lon:
                from .lon import scene_input

                _, files = scene_input(path, args.get("frames"))
                counts = {"context": len(files)}
            elif kind == "images":
                counts = {
                    "images": sum(
                        p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES for p in path.iterdir()
                    )
                }
                if not counts["images"]:
                    raise Error("INVALID_DATASET", "Directory contains no supported images")
            elif path.suffix.lower() in IMAGE_SUFFIXES:
                raise Error("INVALID_DATASET", "Provide an ordered directory of images")
            return dict(path=str(path), kind=kind, frames=counts)
        spec.update(dataset=path.name, dataset_path=str(path), profile=args.get("profile", "smoke"))
        if native and method == "longaussian" or lon and method != "longaussian":
            raise Error("INVALID_DATASET", "Input schema does not match the engine")
        if (native or lon) and action == "prepare":
            raise Error("INVALID_DATASET", "Input already prepared. Use inspect or reconstruct.")
        if (native or lon) and any(
            args.get(k) is not None for k in ("edge", "crop", "order", "masks", "fps", "intrinsics")
        ):
            raise Error("INVALID_OPTION", "Preprocessing flags only apply to raw images or video")
        if native and args.get("frames"):
            raise Error("INVALID_OPTION", "Use the complete native D-NeRF split")
        if native and method != "longaussian" and action != "prepare":
            try:
                spec["frames"] = dataset_info(path)
            except (KeyError, ValueError, TypeError, OSError) as exc:
                raise Error("INVALID_DATASET", str(exc)) from exc
            phases = []
        elif lon and method == "longaussian" and action != "prepare":
            from .lon import scene_input

            _, files = scene_input(path, args.get("frames"))
            spec["frames"] = {"context": len(files)}
            phases = []
        else:
            phases = ["prepare"]
        if action == "reconstruct":
            phases += ["infer"] if method == "longaussian" else ["train", "render", "evaluate"]
    if method not in METHODS:
        raise Error("INVALID_METHOD", str(method))
    spec.update(
        method=method,
        phases=phases,
        revision=METHODS[method]["revision"],
        python=str(interpreter(method)),
    )
    run = RUNS / spec["run_id"]
    run.mkdir(parents=True)
    spec["directory"] = str(run)
    write(run / "run.json", spec)
    from .worker import start

    return start(run, background)


def reconstruct(method, input, **options):
    return execute("reconstruct", method=method, input=str(input), **options)
