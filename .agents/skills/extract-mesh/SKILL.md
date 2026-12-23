---
name: extract-mesh
description: Extract one timestamp or a sequence of validated TSDF meshes from a Dynamic 2DGS run.
---

# GaussianLab · 网格提取

在仓库执行 `python -m gaussianlab extract-mesh --run ID --time 0.5`，或使用 `--frames 20` 均匀采样归一化时间。两参数互斥。仅适用于 dynamic-2dgs。

逐个检查 meshes 中的文件、顶点数和三角面数，给出 artifacts.meshes 路径。网格单独提取，不保证跨帧同拓扑。
