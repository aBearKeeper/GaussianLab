---
name: install
description: Install or bind isolated GaussianLab engine and preprocessing environments on Linux or Windows.
---

# GaussianLab · 安装或绑定解释器

在仓库根目录执行。METHOD 取 4dgs、dynamic-2dgs、longaussian 或 media。

- 复用已有环境时先运行 `python -m gaussianlab install METHOD --python ABSOLUTE_PYTHON --dry-run`。核对路径后去掉 --dry-run，绑定解释器并准备源码。
- 新建环境时用 `python -m gaussianlab install METHOD --dry-run` 查看完整安装步骤。核实 Conda、Git、编译器和与引擎匹配的 nvcc 后去掉 --dry-run。

按 [环境说明](../../../docs/install.md) 处理 CUDA 编译或权重问题。用 `python -m gaussianlab doctor --method METHOD` 复核 ready。资源不足时给出缺项，保留用户原有环境。
