---
name: estimate-cameras
description: Run and interpret GaussianLab PyCOLMAP registration for a moving camera in a dynamic sequence.
---

# GaussianLab · 检查相机配准

在仓库运行 `python -m gaussianlab prepare --method 4dgs --input VIDEO --edge 640`。该流程使用 CPU PyCOLMAP。检查运行目录的 matching.json、poses.json、frames.json，报告配准数量、未注册帧和重投影误差。

遇到 POSE_QUALITY，优先检查帧间重叠、静态背景和相机平移。固定视点或主体占满画面时，建议补拍。不要伪造变换矩阵。LonGaussian 通过内参和模型估计位姿。
