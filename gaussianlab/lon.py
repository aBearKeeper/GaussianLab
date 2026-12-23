"""Full LonGaussian inference. No GT camera extrinsics required."""
import math
import os
import runpy
import sys
from pathlib import Path
from .core import Error, ASSETS, read, write, WEIGHTS
from .install import weights


def scene_input(folder, requested):
    data = read(folder / "transforms.json")
    for name in ("w", "h", "fl_x", "fl_y", "cx", "cy"):
        value = data.get(name)
        if value is None or not math.isfinite(value) or (name not in ("cx", "cy") and value <= 0):
            raise Error("MISSING_INTRINSICS", "Check transforms.json: " + name)
    count = len(data["frames"]) if requested is None else requested
    if not 24 <= count <= len(data["frames"]):
        raise Error("INVALID_DATASET", "Select at least 24 consecutive frames within this scene")
    files = []
    for frame in data["frames"][:count]:
        path = (folder / frame["file_path"].replace("images/", "images_8/")).resolve()
        if folder not in path.parents or not path.is_file():
            raise Error("INVALID_DATASET", str(path))
        files.append(path)
    return data, files


def infer(run, spec, progress):
    folder = Path(spec["dataset_path"])
    data, paths = scene_input(folder, spec["options"].get("frames"))
    progress("weights", 0, 1)
    base = weights()
    os.environ.update(
        ALLTRACKER_CHECKPOINT=str(base / "alltracker.pth"),
        ALLTRACKER_SHA256=WEIGHTS["alltracker.pth"],
        CUBLAS_WORKSPACE_CONFIG=":4096:8",
        LOGER_DISABLE_TORCH_COMPILE="1",
        PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True",
    )
    import torch
    from PIL import Image
    from torchvision.transforms.functional import to_tensor
    import run as engine

    def load(scene_path, num_frames, image_scale=1.0, **kwargs):
        size = engine._dl3dv_target_size(data, None, image_scale)
        images = []
        for i, path in enumerate(paths):
            with Image.open(path) as src:
                images.append(to_tensor(src.convert("RGB").resize(size, Image.Resampling.LANCZOS)))
            progress("context", i + 1, len(paths))
        progress("neural_merge", 0, 1)
        return torch.stack(images), None, engine._build_dl3dv_K(data, *size)

    # The evaluation loader reads GT poses even though the inference branch ignores them.
    engine.load_dl3dv_scene = load
    dest = run / "inference"
    scale = "0.5" if spec["profile"] == "smoke" else "1"
    sys.path.insert(0, str(Path.cwd() / "scripts"))
    sys.argv = [
        "scripts/evaluate_reconstruction.py",
        "--inference_scene",
        str(folder),
        "--dataset_root",
        str(folder),
        "--output_dir",
        str(dest),
        "--num_scenes",
        "0",
        "--model_name",
        str(base / "LoGeR_star/latest.pt"),
        "--gaussian_head",
        str(base / "stage2b.pt"),
        "--config",
        "configs/LoGeR_star/original_config.yaml",
        "--sky_mask_onnx",
        str(base / "skyseg.onnx"),
        "--num_frames",
        str(len(paths)),
        "--image_scale",
        scale,
        *read(ASSETS / "engines/lon-options.json"),
    ]
    write(
        run / "resolved.json",
        dict(argv=sys.argv, weights=WEIGHTS, context_count=len(paths), image_scale=float(scale)),
    )
    runpy.run_path(sys.argv[0], run_name="__main__")
    from plyfile import PlyData

    info = read(dest / "inference.json")
    vertices = PlyData.read(str(dest / "scene.ply"))["vertex"]
    if (
        vertices.count <= 0
        or vertices.count != info["num_gaussians"]
        or info["context_count"] != len(paths)
        or info["merge_stats"]["merge_mode"] != "neural"
        or not info["sky_sphere"]
        or info["depth_filter"] is None
    ):
        raise Error("ARTIFACT_INVALID", "Incomplete Gaussian scene")
    progress("neural_merge", 1, 1)
