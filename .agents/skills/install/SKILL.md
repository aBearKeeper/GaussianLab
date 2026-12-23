---
name: install
description: Install or bind isolated GaussianLab engine and preprocessing environments on Linux or Windows.
---

# GaussianLab · 安装或绑定解释器

从根目录运行 `python -m gaussianlab install METHOD --dry-run`。METHOD 取 4dgs、dynamic-2dgs、longaussian 或 media。已有环境用 `install METHOD --python ABSOLUTE_PYTHON`，只绑定解释器并准备源码。新环境使用 `install METHOD`，先核实 Conda、Git、编译器和与引擎匹配的 nvcc。

按 [环境说明](../../../docs/install.md) 处理 CUDA 编译或权重问题。用 `python -m gaussianlab doctor --method METHOD` 复核 ready。资源不足时给出缺项，保留用户原有环境。
