# Input formats

**English** · [简体中文](data_zh.md) · [Home](../README.md)

## Prepared datasets

**D-NeRF** requires `transforms_train.json`, `transforms_test.json` and matching PNGs. Each manifest contains `camera_angle_x`. Each frame supplies a relative `file_path` without an extension, a normalized `time` and a 4 × 4 camera-to-world matrix named `transform_matrix`. Dynamic 2DGS also requires a valid foreground alpha channel.

**LonGaussian** requires `transforms.json` with `w`, `h`, `fl_x`, `fl_y`, `cx`, `cy` and an ordered `frames` list. The loader maps paths from `images/` to `images_8/`. You can omit extrinsics for inference. Provide at least 24 frames.

## Photos and videos

First [install the media environment](install.md). Substitute your own paths, camera intrinsics and GPU selection. Use `prepare` for preprocessing alone and pass the returned `dataset_path` to `reconstruct`. You can also call `reconstruct` directly to prepare raw inputs automatically.

```sh
python -m gaussianlab inspect --input movie.mp4
python -m gaussianlab prepare --method 4dgs --input movie.mp4 --fps 4 --frames 36 --edge 640
python -m gaussianlab reconstruct --method dynamic-2dgs --input photos --order filename --masks masks
python -m gaussianlab reconstruct --method longaussian --input photos --order filename --intrinsics 1200 1200 960 540 --frames 24
```

## Ordering, cropping and masks

- Photos use EXIF `DateTimeOriginal` by default. If timestamps are missing or tied, confirm the order before passing `--order filename` for natural numeric sorting. Videos use presentation timestamps at 5 fps by default. With `--frames N`, the loader takes the first N sampled video frames or N evenly spaced photos. There is no implicit 150-frame limit.
- `--crop X Y W H` applies after EXIF orientation correction. `--edge` limits the longer dimension. For a single camera, provide LonGaussian with calibrated pinhole intrinsics `FX FY CX CY` in pixels after orientation correction and before cropping. Cropping and scaling update these values. Missing intrinsics pause the run.
- Dynamic 2DGS accepts RGBA images or matching PNG masks. A mask must match the oriented image dimensions, with white marking the foreground. For video, number the masks in extracted frame order starting at `00000001.png`. This version requires you to supply the segmentation.

## Camera registration

For raw media, the dynamic methods use a single `SIMPLE_RADIAL` camera. Supply at least 10 equal-sized images. If sequential matching fails and there are at most 200 frames, the pipeline tries exhaustive matching.

Registration must cover at least 10 frames and 70% of the input, with a mean reprojection error of at most 2 pixels. The normalized camera translation span must exceed 0.01 and at least 30 sparse points must survive filtering. Inspect `matching.json` if registration fails.

The pipeline retains registered frames, normalizes their original timestamps and holds out about 10% of the views. It produces a centered square pinhole camera and converts OpenCV poses to Blender conventions.

Keep static background features visible and move the camera enough to generate parallax. Input quality affects the reconstruction. A short training run checks that the pipeline can complete.
