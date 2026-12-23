---
name: run-longaussian
description: Run full pretrained LonGaussian long-sequence inference and verify the merged Gaussian scene.
---

# GaussianLab · 前馈场景重建

在仓库运行 `python -m gaussianlab weights` 校验四份权重。对 DL3DV 场景执行 `python -m gaussianlab reconstruct --method longaussian --input PATH --frames 24 --profile smoke`。普通素材需提供传感器对应的像素内参和 media。

smoke 使用半分辨率。省略 frames 会处理整个序列，先确认资源。核对 inference.context_count、num_gaussians、神经融合、深度过滤、天空处理和 artifacts.ply。全上下文推理没有留出集 PSNR。
