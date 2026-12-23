---
name: doctor
description: Diagnose a GaussianLab interpreter, GPU, extension, tracking files or model weight check.
---

# GaussianLab · 环境诊断

从仓库执行 `python -m gaussianlab doctor --method METHOD --gpu 0 --json`。按用户指定的物理 GPU 编号替换 0。核对解释器路径、torch、扩展、sources 及 details。

`tools.nvcc` 反映当前编译工具，`nvidia-smi` 驱动版本与 PyTorch 构建版本要分别检查。检查只覆盖导入和基础 CUDA 运算，完整判断还需执行真实样例。
