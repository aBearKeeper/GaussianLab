---
name: prepare-data
description: Prepare ordered photos, video, alpha masks, crops and scaled intrinsics for GaussianLab.
---

# GaussianLab · 准备素材

从仓库调用 `python -m gaussianlab prepare --method METHOD --input PATH`。已标定的原生目录直接 reconstruct。视频默认 5 fps，照片无可靠 EXIF 时请用户核定顺序后用 `--order filename`。

根据目标选 `--crop X Y W H`、`--edge PIXELS`、`--masks DIR` 或 `--intrinsics FX FY CX CY`。详见 [数据规范](../../../docs/data.md)。成功后用返回的 dataset_path 继续。
