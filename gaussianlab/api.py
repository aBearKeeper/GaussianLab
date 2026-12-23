"""Host API. Only engine subprocesses may import CUDA libraries."""
import os
import re
import shutil
import subprocess
import sys
import time
import uuid
from pathlib import Path
from contextlib import contextmanager

from .core import ROOT, HOME, METHODS, Error, interpreter, environment, read, write
from .fetch import source
from .fourd import dataset_info

RUNS=HOME/"runs"


def locate(run_id):
    if not re.fullmatch("[0-9a-f]{32}",run_id or ""):
        raise Error("INVALID_RUN_ID","Expected a 32-digit hexadecimal ID")
    run=RUNS/run_id
    if not (run/"run.json").is_file():
        raise Error("RUN_NOT_FOUND",run_id)
    return run


def result(run_id):
    run=locate(run_id)
    record=read(run/"run.json")
    if (run/"progress.json").exists():
        record["progress"]=read(run/"progress.json")
    return record


def require_files(folder,names):
    for name in names:
        path=folder/name
        if not path.is_file() or not path.stat().st_size:
            raise Error("ARTIFACT_MISSING",str(path))


def validate_model(model,method):
    root=Path(model["path"])
    iteration="iteration_"+str(model["iteration"])
    cloud=root/"point_cloud"/iteration
    require_files(cloud,["point_cloud.ply"])
    with (cloud/"point_cloud.ply").open("rb") as f:
        if not re.search(rb"element vertex [1-9]\d*",f.read(4096)):
            raise Error("ARTIFACT_INVALID","Missing vertices")
    if method=="4dgs":
        require_files(cloud,["deformation.pth","deformation_table.pth","deformation_accum.pth"])
    else:
        require_files(root/"deform"/iteration,["deform.pth"])


@contextmanager
def measure(run,phase,spec):
    started=time.monotonic()
    sampler=None
    log=run/(phase+".gpu.csv")
    with log.open("wb") as out:
        try:
            if shutil.which("nvidia-smi") and phase!="prepare":
                sampler=subprocess.Popen(["nvidia-smi","--query-gpu=memory.used",
                    "--format=csv,noheader,nounits","-i",str(spec["gpu"]),"-lms","100"],
                    stdout=out,stderr=subprocess.DEVNULL)
                time.sleep(.2)
            yield
        finally:
            if sampler:
                sampler.terminate()
                sampler.wait()
            out.flush()
            values=[int(line) for line in log.read_text().splitlines() if line.strip().isdigit()]
            spec["stats"][phase]=dict(seconds=round(time.monotonic()-started,3), samples=len(values),
                device_baseline_mib=values[0] if values else None,device_peak_mib=max(values) if values else None)


def run_phase(run,phase,spec):
    from .process import process_tree
    method="media" if phase=="prepare" else spec["method"]
    python=interpreter(method)
    if not python.is_file():
        raise Error("PYTHON_MISSING",f"Install {method} or bind --python")
    cwd=ROOT if method=="media" else source(method)
    if not cwd.exists():
        raise Error("SOURCE_MISSING",str(cwd))
    env=environment(python,spec["gpu"])
    env["PYTHONPATH"]=str(ROOT)
    cmd=[str(python),"-u","-m","gaussianlab.stage",str(run),phase]
    with (run/(phase+".log")).open("wb") as output:
        with process_tree(cmd,stdout=output,stderr=subprocess.STDOUT,cwd=cwd,env=env) as proc:
            while proc.poll() is None:
                if (run/"cancel").exists():
                    raise Error("CANCELLED","Cancellation requested")
                time.sleep(.2)
            if proc.returncode:
                problem=run/(phase+".error.json")
                if problem.exists():
                    details=read(problem)
                    raise Error(details.pop("code"),details.pop("message"),**details)
                raise Error(phase.upper()+"_FAILED",f"Process exited {proc.returncode}")


def work(run):
    spec=read(run/"run.json")
    try:
        for phase in spec["phases"]:
            spec.update(phase=phase,log=str(run/(phase+".log")))
            write(run/"run.json",spec)
            write(run/"progress.json",{"phase":phase})
            if (run/"cancel").exists():
                raise Error("CANCELLED","Cancelled")
            with measure(run,phase,spec):
                run_phase(run,phase,spec)
            method=spec["method"]
            if phase=="prepare":
                spec.update(read(run/"prepared.json"))
                spec["artifacts"]["dataset"]=spec["dataset_path"]
            if phase=="train":
                cfg=read(run/"resolved.json")
                model=dict(path=cfg["model"]["model_path"],iteration=cfg["iterations"],resolved=str(run/"resolved.json"))
                validate_model(model,method)
                spec.update(model=model,config=cfg)
                spec["artifacts"]["model"]=model["path"]
            if phase=="render":
                spec["artifacts"]["render"]=str(run/"render")
                if method=="4dgs":
                    spec["artifacts"]["video"]=str(run/f"render/test/ours_{spec['model']['iteration']}/video_rgb.mp4")
            if phase=="evaluate":
                spec["metrics"]=read(run/"metrics.json")
            if phase=="mesh":
                spec["meshes"]=read(run/"meshes.json")
                spec["artifacts"]["meshes"]=str(run/"meshes")
            if phase=="infer":
                spec["inference"]=read(run/"inference/inference.json")
                spec["artifacts"]["ply"]=str(run/"inference/scene.ply")
            spec["completed"].append(phase)
            write(run/"run.json",spec)
        spec["state"]="succeeded"
    except Exception as exc:
        spec["error"]=getattr(exc,"data",dict(code="FAILED",message=str(exc)))
        spec["state"]={"CANCELLED":"cancelled","POSE_QUALITY":"needs_input","MASK_REQUIRED":"needs_input",
                       "ORDER_REQUIRED":"needs_input","MISSING_INTRINSICS":"needs_input"}.get(spec["error"]["code"],"failed")
    spec["finished"]=time.time()
    write(run/"run.json",spec)
    return spec


def execute(action,**args):
    if action=="runs":
        return {"runs":[{"run_id":p.parent.name,"state":result(p.parent.name)["state"]} for p in RUNS.glob("*/run.json")]}
    if action in ("status","result"):
        return result(args["run"])
    if action=="cancel":
        run=locate(args["run"])
        if result(run.name)["state"]=="running":
            (run/"cancel").touch()
        return result(run.name)
    gpu=args.pop("gpu",0)
    if gpu<0:
        raise ValueError("Invalid GPU")
    for key in ("frames","edge","fps"):
        if args.get(key) is not None and not 0<args[key]<float("inf"):
            raise Error("INVALID_OPTION",key)
    if args.get("time") is not None and not 0<=args["time"]<=1:
        raise Error("INVALID_OPTION","Mesh time must be in [0,1]")
    if args.get("masks"):
        args["masks"]=str(Path(args["masks"]).resolve())
    background=args.pop("background",False)
    spec=dict(action=action,run_id=uuid.uuid4().hex,state="running",started=time.time(),gpu=gpu,
              stats={},artifacts={},completed=[],options=args)
    if "run" in args:
        old=result(args["run"])
        method=old["method"]
        if action=="export":
            dest=Path(args["output"]).absolute()
            if not old["artifacts"]:
                raise Error("ARTIFACT_MISSING","No verified artifacts")
            dest.mkdir(parents=True,exist_ok=False)
            for name,path in old["artifacts"].items():
                if name=="dataset":
                    continue
                if Path(path).is_dir():
                    shutil.copytree(path,dest/name)
                else:
                    shutil.copy2(path,dest/Path(path).name)
            write(dest/"result.json",old)
            return dict(output=str(dest))
        if action not in METHODS[method]["operations"]:
            raise Error("UNSUPPORTED_OPERATION",action)
        if "model" not in old:
            raise Error("ARTIFACT_MISSING","No verified model")
        validate_model(old["model"],method)
        for k in ("model","profile","config","dataset_path","frames","dataset"):
            spec[k]=old[k]
        spec["source_run_id"]=old["run_id"]
        spec["artifacts"]["model"]=old["model"]["path"]
        phases={"render":["render","evaluate"],"extract-mesh":["mesh"],"evaluate":["evaluate"]}[action]
        if action=="evaluate":
            if "render" not in old["artifacts"]:
                raise Error("ARTIFACT_MISSING","No verified render")
            spec["render_source"]=old["artifacts"]["render"]
    else:
        path=Path(args["input"]).resolve()
        if not path.exists():
            raise Error("INVALID_DATASET",str(path))
        method=args.get("method")
        native=(path/"transforms_train.json").is_file()
        lon=(path/"transforms.json").is_file() and (path/"images_8").is_dir()
        kind="dnerf" if native else "dl3dv" if lon else "images" if path.is_dir() else "video"
        if action=="inspect":
            return dict(path=str(path),kind=kind,frames=dataset_info(path) if native else None)
        spec.update(dataset=path.name,dataset_path=str(path),profile=args.get("profile","smoke"))
        if native and method!="longaussian" and action!="prepare":
            spec["frames"]=dataset_info(path)
            phases=[]
        elif lon and method=="longaussian" and action!="prepare":
            phases=[]
        else:
            phases=["prepare"]
        if action=="reconstruct":
            phases+=["infer"] if method=="longaussian" else ["train","render","evaluate"]
    spec.update(method=method,phases=phases)
    run=RUNS/spec["run_id"]
    run.mkdir(parents=True)
    spec["directory"]=str(run)
    write(run/"run.json",spec)
    return work(run)


def reconstruct(method,input,**options):
    return execute("reconstruct",method=method,input=str(input),**options)
