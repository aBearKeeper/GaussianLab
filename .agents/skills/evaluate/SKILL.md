---
name: evaluate
description: Compute or interpret paired held-out PSNR for a GaussianLab run.
---

# GaussianLab · 评估

4DGS 和 Dynamic 2DGS 的重建与重渲染会自动评估。查询时先运行 `python -m gaussianlab result ID`，查看 `metrics.psnr_db`、`metrics.per_frame_psnr_db` 和 `config.model.white_background`。

需要重新计算时从仓库执行 `python -m gaussianlab evaluate --run ID`，来源为有渲染目录的 4DGS 或 Dynamic 2DGS 任务。单独评估会生成新 ID。

读取 metrics.frames、psnr_db 和 per_frame_psnr_db。算术平均按帧计算。明确分辨率、划分和背景处理。不将图像 PSNR 当作网格几何精度或对全上下文推理虚报指标。
