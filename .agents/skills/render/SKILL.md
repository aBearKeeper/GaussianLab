---
name: render
description: Re-render a verified GaussianLab 4DGS or Dynamic 2DGS model after training, including failed downstream jobs.
---

# GaussianLab · 重渲染

从仓库执行 `python -m gaussianlab result ID`，确认有 model 和原始数据。即便后续阶段失败也可使用已验证模型。执行 `python -m gaussianlab render --run ID --gpu 0`。

保留新 ID 并检查渲染及评估结果。4DGS 输出测试视频，Dynamic 2DGS 输出测试图像。原任务的指标保持不变。
