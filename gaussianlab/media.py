"""User media -> timestamped frames -> calibrated, engine-specific input."""
from datetime import datetime
from pathlib import Path
import math
import re
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageOps

from .core import read, write, Error


def sample(items, limit):
    return [items[i] for i in np.linspace(0, len(items) - 1, min(limit, len(items)), dtype=int)]


def sources(run, path, options):
    limit = options.get("frames")
    if path.is_dir():
        images = [
            p
            for p in path.iterdir()
            if p.suffix.lower() in (".png", ".jpeg", ".jpg", ".webp", ".tiff")
        ]
        if not images:
            raise Error("INVALID_DATASET", "No images in directory")
        if options.get("order") == "filename":
            images.sort(
                key=lambda f: [
                    int(n) if n.isdigit() else n.lower() for n in re.split(r"(\d+)", f.name)
                ]
            )
            frames = list(enumerate(images))
        else:
            frames = []
            for p in images:
                with Image.open(p) as im:
                    exif = im.getexif()
                    taken = exif.get_ifd(34665).get(36867) or exif.get(36867)
                if not taken:
                    raise Error(
                        "ORDER_REQUIRED",
                        "Confirm sequence and use --order filename with numbered files",
                    )
                frames.append((datetime.strptime(taken, "%Y:%m:%d %H:%M:%S").timestamp(), p))
            if len(set(t for t, _ in frames)) != len(frames):
                raise Error("ORDER_REQUIRED", "Duplicate EXIF times. Confirm order first.")
            frames.sort()
        return sample(frames, limit) if limit else frames

    raw = run / "raw"
    raw.mkdir()
    fps = options.get("fps") or 5
    select = f"select=isnan(prev_selected_t)+gte(t-prev_selected_t\\,{1/fps-1e-6}),showinfo"
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-protocol_whitelist",
        "file",
        "-format_whitelist",
        "mov,avi,matroska,webm",
        "-i",
        str(path),
        "-an",
        "-vf",
        select,
        "-vsync",
        "0",
        "-threads",
        "2",
    ]
    if limit:
        cmd += ["-frames:v", str(limit)]
    log = run / "ffmpeg.log"
    with log.open("wb") as err:
        subprocess.run(cmd + [str(raw / "%08d.png")], stderr=err, check=True)
    files = sorted(raw.glob("*.png"))
    times = [float(x) for x in re.findall(rb"pts_time:\s*([0-9.e+-]+)", log.read_bytes())][
        : len(files)
    ]
    if not files or len(files) != len(times) or any(a >= b for a, b in zip(times, times[1:])):
        raise Error("ORDER_REQUIRED", "Could not verify frame timestamps")
    return list(zip(times, files))


def preprocess(run, path, options, method, progress):
    items = sources(run, path, options)
    if len(items) < 2:
        raise Error("INVALID_DATASET", "At least two overlapping views are needed")
    folder = run / "images"
    folder.mkdir()
    frames = []
    calibration = None
    for i, (t, p) in enumerate(items):
        with Image.open(p) as src:
            im = ImageOps.exif_transpose(src)
            im = im.convert("RGBA" if "A" in im.getbands() or "transparency" in im.info else "RGB")
        if options.get("masks"):
            with Image.open(Path(options["masks"]) / (p.stem + ".png")) as mask:
                if mask.size != im.size:
                    raise Error("MASK_REQUIRED", "Mask dimensions mismatch for " + p.name)
                im.putalpha(mask.convert("L"))
        if method == "dynamic-2dgs" and "A" not in im.getbands():
            raise Error(
                "MASK_REQUIRED", "Provide RGBA images or --masks with PNG masks named by frame stem"
            )
        x, y, w, h = options.get("crop") or [0, 0, *im.size]
        if min(x, y) < 0 or min(w, h) <= 0 or x + w > im.width or y + h > im.height:
            raise Error("INVALID_CROP", p.name)
        im = im.crop((x, y, x + w, y + h))
        edge = options.get("edge")
        if edge:
            im.thumbnail((edge, edge), Image.Resampling.LANCZOS)
        if frames and list(im.size) != frames[0]["size"]:
            raise Error("INVALID_DATASET", "Mixed resolutions")
        if options.get("intrinsics"):
            fx, fy, cx, cy = options["intrinsics"]
            if not all(map(math.isfinite, (fx, fy, cx, cy))) or min(fx, fy) <= 0:
                raise Error("MISSING_INTRINSICS", "Invalid focal length")
            sx, sy = im.width / w, im.height / h
            calibration = dict(
                fl_x=fx * sx,
                fl_y=fy * sy,
                cx=(cx - x) * sx,
                cy=(cy - y) * sy,
                w=im.width,
                h=im.height,
            )
        name = f"{i:08d}.png"
        im.save(folder / name)
        frames.append(
            dict(name=name, time=t, size=list(im.size), source=p.name, alpha="A" in im.getbands())
        )
        progress("frames", i + 1, len(items))
    write(run / "frames.json", frames)
    return frames, calibration


def prepare(run, spec, progress):
    opts, method = spec["options"], spec["method"]
    frames, K = preprocess(run, Path(spec["dataset_path"]), opts, method, progress)
    dest = run / "dataset"
    dest.mkdir()
    if method == "longaussian":
        if len(frames) < 24:
            raise Error(
                "INVALID_DATASET", "LonGaussian requires at least 24 frames in this profile"
            )
        if K is None:
            raise Error(
                "MISSING_INTRINSICS", "Use --intrinsics FX FY CX CY in oriented source pixels"
            )
        (run / "images").rename(dest / "images_8")
        write(
            dest / "transforms.json",
            dict(
                **K, frames=[dict(file_path="images/" + f["name"], time=f["time"]) for f in frames]
            ),
        )
        counts = {"context": len(frames)}
    else:
        if K:
            raise Error(
                "INVALID_OPTION",
                "This dynamic pipeline estimates SIMPLE_RADIAL intrinsics via COLMAP",
            )
        progress("colmap", 0, 1)
        solve(run)
        progress("colmap", 1, 1)
        convert(run, dest, 200 if spec["profile"] == "smoke" else 800)
        from .fourd import dataset_info

        counts = dataset_info(dest)
    write(run / "prepared.json", dict(dataset_path=str(dest), frames=counts))


def solve(run):
    import pycolmap as pc

    frames = read(run / "frames.json")
    if len(frames) < 10 or len({tuple(f["size"]) for f in frames}) != 1:
        raise ValueError("请提供至少 10 张同尺寸图片，或先统一裁剪和缩放")
    db, images = run / "features.db", run / "images"
    pc.extract_features(
        db,
        images,
        camera_mode=pc.CameraMode.SINGLE,
        reader_options=pc.ImageReaderOptions(camera_model="SIMPLE_RADIAL"),
        device=pc.Device.cpu,
    )
    matching = []
    for attempt in range(2 if len(frames) <= 200 else 1):
        record = dict(strategy="exhaustive" if attempt else "sequential")
        if attempt:
            record["reason"] = "序列匹配没有通过几何检查，扩大匹配范围"
        matching.append(record)
        write(run / "matching.json", matching)
        if attempt:
            pc.match_exhaustive(db, device=pc.Device.cpu)
        else:
            pc.match_sequential(db, device=pc.Device.cpu)
        output = run / f"map{attempt}"
        output.mkdir()
        maps = pc.incremental_mapping(db, images, output)
        if not maps:
            continue
        model = max(maps.values(), key=lambda m: m.num_reg_images())
        cameras = {
            im.name: np.linalg.inv(np.vstack([im.cam_from_world().matrix(), [0, 0, 0, 1]]))
            for im in model.images.values()
            if im.has_pose
        }
        points = list(model.points3D.values())
        if not points or len(cameras) < 2:
            continue
        xyz = np.array([p.xyz for p in points])
        center = np.median(xyz, axis=0)
        scale = np.percentile(np.linalg.norm(xyz - center, axis=1), 95)
        if scale <= 0:
            continue
        xyz = (xyz - center) / scale
        for pose in cameras.values():
            pose[:3, 3] = (pose[:3, 3] - center) / scale
        ordered = {f["name"]: cameras[f["name"]].tolist() for f in frames if f["name"] in cameras}
        span = float(np.linalg.norm(np.ptp([p[:3, 3] for p in cameras.values()], axis=0)))
        error = float(model.compute_mean_reprojection_error())
        quality = dict(
            registered=len(cameras),
            ratio=len(cameras) / len(frames),
            error=error,
            span=span,
            missing=[f["name"] for f in frames if f["name"] not in cameras],
        )
        record.update(quality=quality)
        write(run / "matching.json", matching)
        colors = np.array([p.color for p in points])
        cloud = np.column_stack((xyz, colors))[np.linalg.norm(xyz, axis=1) <= 1.3]
        write(
            run / "poses.json",
            dict(quality=quality, cameras=ordered, points=sample(cloud.tolist(), 5000)),
        )
        if (
            len(cameras) >= 10
            and quality["ratio"] >= 0.7
            and error <= 2
            and span > 0.01
            and len(cloud) >= 30
        ):
            model.write(str(run))
            np.save(run / "cloud.npy", np.array(sample(cloud, 20000)))
            return
    raise Error("POSE_QUALITY", "相机估计未通过，请增加清晰、重叠且有相机平移的画面，检查相机轨迹和未注册帧")


def convert(run, root, size):
    import pycolmap as pc

    data = read(run / "poses.json")
    model = pc.Reconstruction(run)
    camera = next(iter(model.cameras.values()))
    cloud = np.load(run / "cloud.npy")
    with (root / "fused.ply").open("w") as stream:
        stream.write(f"ply\nformat ascii 1.0\nelement vertex {len(cloud)}\n")
        for field in "x y z nx ny nz".split():
            stream.write(f"property float {field}\n")
        for field in "red green blue".split():
            stream.write(f"property uchar {field}\n")
        stream.write("end_header\n")
        np.savetxt(stream, cloud, fmt="%.8f %.8f %.8f 0 0 0 %d %d %d")
    # Render a centered square pinhole directly from the estimated distorted camera.
    focal = camera.focal_length * size / min(camera.width, camera.height)
    grid = (np.indices((size, size))[::-1].reshape(2, -1).T + 0.5 - size / 2) / focal
    pixels = camera.img_from_cam(np.column_stack((grid, np.ones(len(grid)))))
    remap = (pixels.reshape(size, size, 2) - 0.5).astype("float32")
    frames = [f for f in read(run / "frames.json") if f["name"] in data["cameras"]]
    first, last = frames[0]["time"], frames[-1]["time"]
    held = set(np.linspace(1, len(frames) - 2, max(1, round(len(frames) * 0.1)), dtype=int))
    splits = {"train": [], "test": []}
    for split in splits:
        (root / split).mkdir()
    for i, f in enumerate(frames):
        split = "test" if i in held else "train"
        target = f"{split}/{len(splits[split]):05d}"
        image = np.array(Image.open(run / "images" / f["name"]))
        Image.fromarray(cv2.remap(image, remap, None, cv2.INTER_LINEAR)).save(
            root / (target + ".png")
        )
        pose = np.array(data["cameras"][f["name"]]) @ np.diag([1, -1, -1, 1])
        splits[split].append(
            dict(
                file_path=target,
                time=(f["time"] - first) / (last - first),
                transform_matrix=pose.tolist(),
            )
        )
    for split, records in splits.items():
        write(
            root / f"transforms_{split}.json",
            dict(camera_angle_x=2 * math.atan(size / 2 / focal), frames=records),
        )
