---
name: prepare-data
description: Prepare ordered photos, video, alpha masks, crops and scaled intrinsics for GaussianLab.
---

# GaussianLab · Prepare input media

Run `python -m gaussianlab prepare --method METHOD --input PATH` for raw media. Use `reconstruct` directly for calibrated native datasets. Videos default to 5 fps. If photo timestamps are unreliable, have the user confirm the capture order before using `--order filename`.

Choose `--crop X Y W H`, `--edge PIXELS`, `--masks DIR` or `--intrinsics FX FY CX CY` as appropriate. See the [input guide](../../../docs/data.md). On success, pass the returned `dataset_path` to reconstruction.
