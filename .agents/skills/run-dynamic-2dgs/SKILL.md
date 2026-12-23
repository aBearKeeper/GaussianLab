---
name: run-dynamic-2dgs
description: Train GaussianLab Dynamic 2DGS with node and main phases to obtain a reloadable surface model.
---

# GaussianLab · 训练动态表面

从仓库运行 `python -m gaussianlab reconstruct --method dynamic-2dgs --input PATH --profile smoke --json`。原生输入必须有有效 RGBA 前景。原始素材需要相机配准及前景遮罩。

检查 config.node_steps 和 config.iterations。验证渲染和测试指标后，使用 [网格提取](../extract-mesh/SKILL.md) 处理已保存的模型。短训练只检验流程，网格质量需额外判断。
