"""Dynamic 2DGS. Run node sampling and main optimization on separate clocks."""
import argparse
from pathlib import Path
import math
import shutil
from .core import read, write, Error


def inputs(run, spec):
    from PIL import Image

    root = Path(spec["dataset_path"])
    # Upstream writes points3d.ply next to the source. Stage only referenced files.
    folder = run / "input"
    folder.mkdir()
    for split in ("train", "test"):
        data = read(root / f"transforms_{split}.json")
        for index, frame in enumerate(data["frames"]):
            target = f"{split}_{index:05d}"
            src = root / (frame["file_path"] + ".png")
            with Image.open(src) as im:
                if (
                    "A" not in im.getbands()
                    or im.getchannel("A").getextrema()[0] == 255
                    or im.getchannel("A").getextrema()[1] == 0
                ):
                    raise Error("MASK_REQUIRED", f"Expected foreground alpha: {src}")
            shutil.copyfile(src, folder / (target + ".png"))
            frame["file_path"] = target
        write(folder / f"transforms_{split}.json", data)
    return folder


def training(run, spec, progress):
    from arguments import ModelParams, PipelineParams, OptimizationParams
    import train_gui
    from utils.general_utils import safe_state

    parser = argparse.ArgumentParser()
    model, pipe, opt = ModelParams(parser), PipelineParams(parser), OptimizationParams(parser)
    args = parser.parse_args([])
    args.source_path = str(inputs(run, spec))
    args.model_path = str(run / "model_node")
    args.deform_type = "node"
    args.is_blender = args.eval = args.gt_alpha_mask_as_scene_mask = args.local_frame = True
    args.W = args.H = 800
    args.radius, args.fovy = 5, 50
    args.resolution = 1
    if spec["profile"] == "smoke":
        args.resolution = 200
        args.node_num = 128
        args.node_warm_up = 20
        args.iterations_node_sampling = 80
        args.iterations_node_rendering = 101
        args.iterations = 600
        args.warm_up = 60
        args.dynamic_color_warm_up = 120
    else:
        args.iterations -= args.iterations_node_rendering - 1
    train_gui.args = args
    safe_state(False)
    dataset, optimization, pipeline = model.extract(args), opt.extract(args), pipe.extract(args)
    trainer = train_gui.GUI(args, dataset, optimization, pipeline, [], [args.iterations])
    cfg = dict(
        model=vars(dataset),
        optimization=vars(optimization),
        pipeline=vars(pipeline),
        iterations=args.iterations,
        node_steps=optimization.iterations_node_rendering - 1,
    )
    write(run / "resolved.json", cfg)
    for label, count, step in [
        ("nodes", cfg["node_steps"], trainer.train_node_rendering_step),
        ("main", args.iterations, trainer.train_step),
    ]:
        for i in range(count):
            step()
            progress(label, i + 1, count)


def load(spec):
    import torch
    from scene import Scene, GaussianModel, DeformModel
    from utils.mesh_utils import GaussianExtractor
    from gaussian_renderer import render
    from argparse import Namespace

    cfg = spec["config"]
    d = Namespace(**cfg["model"])
    pipe = Namespace(**cfg["pipeline"])
    deform = DeformModel(
        **{
            key: vars(d)[key]
            for key in (
                "K",
                "deform_type",
                "is_blender",
                "skinning",
                "hyper_dim",
                "node_num",
                "pred_opacity",
                "pred_color",
                "use_hash",
                "hash_time",
                "d_rot_as_res",
                "local_frame",
                "progressive_brand_time",
                "max_d_scale",
            )
        }
    )
    if not deform.load_weights(d.model_path, iteration=cfg["iterations"]):
        raise Error("ARTIFACT_MISSING", "Cannot reload node weights")
    gauss = GaussianModel(d.sh_degree, fea_dim=d.hyper_dim, with_motion_mask=d.gs_with_motion_mask)
    scene = Scene(d, gauss, load_iteration=cfg["iterations"], shuffle=False)
    bg = [float(d.white_background)] * 3
    return (
        scene,
        GaussianExtractor(gauss, render, pipe, bg),
        (pipe, torch.tensor(bg, device="cuda"), deform),
    )


def evaluate(run, spec):
    import numpy as np
    from PIL import Image

    path = Path(spec.get("render_source", run / "render"))
    pairs = sorted(p.name for p in (path / "renders").glob("*.png"))
    if len(pairs) != spec["frames"]["test"] or pairs != sorted(
        p.name for p in (path / "gt").glob("*.png")
    ):
        raise Error("ARTIFACT_INVALID", "Invalid frame pairs")
    values = {}
    for name in pairs:
        a, b = (
            np.asarray(Image.open(path / d / name).convert("RGB"), dtype=float)
            for d in ("gt", "renders")
        )
        if a.shape != b.shape:
            raise Error("ARTIFACT_INVALID", name)
        mse = np.mean(((a - b) / 255.0) ** 2)
        values[name] = -10 * math.log10(mse) if mse else "Infinity"
    write(
        run / "metrics.json",
        dict(
            frames=len(pairs),
            per_frame_psnr_db=values,
            psnr_db="Infinity"
            if "Infinity" in values.values()
            else sum(values.values()) / len(values),
        ),
    )


def dynamic(run, spec, phase, progress):
    if phase == "train":
        return training(run, spec, progress)
    if phase == "evaluate":
        return evaluate(run, spec)
    import numpy as np
    import open3d as o3d
    from utils.mesh_utils import post_process_mesh

    scene, extractor, params = load(spec)
    if phase == "render":
        views = scene.getTestCameras()
        extractor.reconstruction(views, *params, state="test", depth_filtering=True)
        extractor.export_image(str(run / "render"))
        progress("test", len(views), len(views))
        return
    options = spec["options"]
    t = options.get("time")
    times = [t] if t is not None else np.linspace(0, 1, options.get("frames") or 2).tolist()
    (run / "meshes").mkdir()
    records = []
    for i, stamp in enumerate(times):
        views = scene.getTrainCameras_mesh(mesh_time=stamp)
        extractor.gaussians.active_sh_degree = 0
        extractor.reconstruction(views, *params, state="mesh", depth_filtering=True)
        voxel = 0.015 if spec["profile"] == "smoke" else 0.004
        mesh = extractor.extract_mesh_bounded(voxel_size=voxel, sdf_trunc=5 * voxel, depth_trunc=6)
        if len(mesh.triangles):
            mesh = post_process_mesh(mesh)
        path = run / "meshes" / f"frame_{i:05d}.ply"
        if not len(mesh.triangles) or not o3d.io.write_triangle_mesh(str(path), mesh):
            raise Error("EMPTY_MESH", str(path))
        mesh = o3d.io.read_triangle_mesh(str(path))
        pts, faces = np.asarray(mesh.vertices), np.asarray(mesh.triangles)
        if (
            not len(faces)
            or not np.isfinite(pts).all()
            or faces.min() < 0
            or faces.max() >= len(pts)
        ):
            raise Error("ARTIFACT_INVALID", str(path))
        records.append(dict(time=stamp, file=path.name, vertices=len(pts), triangles=len(faces)))
        progress("mesh", i + 1, len(times))
    write(run / "meshes.json", records)
