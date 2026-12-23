"""GPU and evaluation entry points, executed in the configured Python."""
from argparse import Namespace
import math
from pathlib import Path

from .core import Error as TaskError, read as read_json, write as write_json


def dataset_info(root):
    counts = {}
    timestamps = []
    for split in ("train", "test"):
        manifest = root / f"transforms_{split}.json"
        document = read_json(manifest)
        frames = document["frames"]
        if not isinstance(frames, list) or not frames:
            raise ValueError(f"No {split} frames in {manifest}")
        if "camera_angle_x" in document:
            float(document["camera_angle_x"])
        else:
            float(document["fl_x"])
            float(document["w"])
        for frame in frames:
            image = (root / (frame["file_path"] + ".png")).resolve()
            if root not in image.parents or not image.is_file():
                raise ValueError(f"Missing or invalid frame path: {image}")
            matrix = frame["transform_matrix"]
            if len(matrix) != 4 or any(len(row) != 4 for row in matrix):
                raise ValueError(f"Expected a 4x4 transform for {image}")
            if not all(math.isfinite(value) for row in matrix for value in row):
                raise ValueError(f"Invalid transform for {image}")
            time_value = frame["time"]
            if not math.isfinite(time_value) or time_value < 0:
                raise ValueError(f"Invalid time for {image}")
            timestamps.append(time_value)
        counts[split] = len(frames)
    if max(timestamps) <= 0:
        raise ValueError("The D-NeRF timeline has no positive timestamps")
    return counts


def train(run, spec, progress):
    from train import training_args, run_training

    args, groups = training_args(
        [
            "--source_path",
            spec["dataset_path"],
            "--model_path",
            str(run / "model"),
            "--no_gui",
            "--eval",
            "--test_iterations",
            "-1",
        ]
    )
    # Only read pinned engine defaults, never a Python config from the dataset.
    import runpy
    from utils.params_utils import merge_hparams

    for name in ("dnerf_default", "bouncingballs"):
        merge_hparams(args, runpy.run_path("arguments/dnerf/" + name + ".py"))
    if spec["profile"] == "smoke":
        args.dnerf_size, args.coarse_iterations, args.iterations = 200, 300, 700
    args.save_iterations = [args.iterations]
    model, hyper, optimization, pipeline = groups
    resolved = {
        "dataset": spec["dataset"],
        "profile": spec["profile"],
        "resolution": [args.dnerf_size] * 2,
        "coarse_iterations": args.coarse_iterations,
        "iterations": args.iterations,
        "model": vars(model.extract(args)),
        "hyper": vars(hyper.extract(args)),
        "pipeline": vars(pipeline.extract(args)),
        "optimization": vars(optimization.extract(args)),
    }
    write_json(run / "resolved.json", resolved)
    run_training(args, groups, progress)


def render(run, spec, progress):
    from render import render_sets
    from utils.general_utils import safe_state

    model = spec["model"]
    config = read_json(Path(model["resolved"]))
    dataset = Namespace(**config["model"])
    dataset.model_path = model["path"]
    safe_state(False)
    render_sets(
        dataset,
        Namespace(**config["hyper"]),
        model["iteration"],
        Namespace(**config["pipeline"]),
        True,
        False,
        True,
        output_path=str(run / "render"),
        progress=progress,
    )


def render_paths(run, spec):
    iteration = spec["model"]["iteration"]
    directory = Path(spec.get("render_source", run / "render")) / "test" / f"ours_{iteration}"
    rendered = {path.name: path for path in (directory / "renders").glob("*.png")}
    targets = {path.name: path for path in (directory / "gt").glob("*.png")}
    expected = spec["frames"]["test"]
    video = directory / "video_rgb.mp4"
    if set(rendered) != set(targets) or len(rendered) != expected or not video.is_file():
        raise TaskError(
            "ARTIFACT_MISSING", f"Expected {expected} paired PNGs and a video in {directory}"
        )
    return rendered, targets, video


def verify_render(run, spec):
    import imageio_ffmpeg

    _, _, video = render_paths(run, spec)
    if imageio_ffmpeg.count_frames_and_secs(str(video))[0] != spec["frames"]["test"]:
        raise TaskError("ARTIFACT_INVALID", f"Unexpected MP4 frame count in {video}")


def evaluate(run, spec):
    from PIL import Image
    from torchvision.transforms.functional import to_tensor
    from utils.image_utils import psnr

    rendered, targets, _ = render_paths(run, spec)
    size = tuple(read_json(Path(spec["model"]["resolved"]))["resolution"])
    values = {}
    for name in sorted(rendered):
        with Image.open(rendered[name]) as actual, Image.open(targets[name]) as target:
            if actual.size != size or target.size != size:
                raise TaskError("ARTIFACT_INVALID", f"Unexpected image size in {name}")
            actual_tensor = to_tensor(actual.convert("RGB")).unsqueeze(0)
            target_tensor = to_tensor(target.convert("RGB")).unsqueeze(0)
            value = psnr(actual_tensor, target_tensor).item()
            values[name] = value if math.isfinite(value) else "Infinity"
    mean = "Infinity" if "Infinity" in values.values() else sum(values.values()) / len(values)
    write_json(
        run / "metrics.json", {"frames": len(values), "psnr_db": mean, "per_frame_psnr_db": values}
    )
