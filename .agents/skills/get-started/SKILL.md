---
name: get-started
description: Start a GaussianLab checkout from a repository link and verify the first reconstruction.
---

# GaussianLab · 从零开始

从仓库根目录执行 `python -m gaussianlab methods --json`。选择目标引擎，先用 `doctor --method 4dgs` 检查示例所需环境，再按 [安装说明](../install/SKILL.md) 处理缺项。普通照片或视频另需 media。

首次验证优先使用已有 D-NeRF 目录。缺少样例时可执行 `python -m gaussianlab sample` 获取官方数据压缩包中的 bouncingballs，或用 `--archive PATH` 从已有 ZIP 导入。按返回的 input 路径运行 [低显存测试](../run-4dgs/SKILL.md)。
