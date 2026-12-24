# 上游与第三方组件

[English](THIRD_PARTY_LICENSES.md) · **简体中文** · [返回首页](README_zh.md)

上游代码通过 [固定提交清单](manifests/engines.json) 按需获取。现有仓库的许可证、文件头、补丁涉及的上游代码和第三方条款分别适用。此处未授予任何额外许可。公开分发前需复核所有来源及补丁。

- [4D Gaussian Splatting for Real-Time Dynamic Scene Rendering](https://github.com/hustvl/4DGaussians/tree/843d5ac) · Wu 等，CVPR 2024。[根许可](https://github.com/hustvl/4DGaussians/blob/843d5ac/LICENSE.md)。本地适配基于 aBearKeeper 的 4DGaussians 工作副本，涉及参数、训练、D-NeRF 读取及独立渲染。保留 Inria / GRAPHDECO 文件头和原始版权要求。另见 [depth-diff-gaussian-rasterization](https://github.com/ingra14m/depth-diff-gaussian-rasterization) 与 [simple-knn](https://gitlab.inria.fr/bkerbl/simple-knn)。
- [Dynamic 2D Gaussians](https://github.com/hustvl/Dynamic-2DGS/tree/ab4cafd) · Zhang 等，ACM MM 2025。[根许可](https://github.com/hustvl/Dynamic-2DGS/blob/ab4cafd/LICENSE) 和 [Surfel 光栅化器条款](https://github.com/hustvl/Dynamic-2DGS/blob/ab4cafd/submodules/diff-surfel-rasterization/LICENSE.md)。补丁延迟加载训练报告模块，解除 GUI 导入并调整网格清理和掩码设备。
- [LonGaussian](https://github.com/hustvl/LonGaussian/tree/9ad3893) · Xie 等，2026。完整推理调用参数沿用官方评估驱动。参见 [NOTICE](https://github.com/hustvl/LonGaussian/blob/9ad3893/NOTICE)、[第三方清单](https://github.com/hustvl/LonGaussian/blob/9ad3893/THIRD_PARTY_LICENSES.md) 和 [权重说明](https://github.com/hustvl/LonGaussian/blob/9ad3893/WEIGHTS.md)。LoGeR 授权、CroCo 非商业条款与 Marepo 的独立限制需逐项确认。
- 样例来自 [D-NeRF](https://github.com/albertpumarola/D-NeRF)。数据集、模型权重、编译产物和完整上游源码均不随本地 Git 提交分发。
