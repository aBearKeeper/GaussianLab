---
name: run-4dgs
description: Run Wu 4DGS dynamic view reconstruction or a low-memory bouncingballs smoke test in GaussianLab.
---

# GaussianLab · 动态新视角

在仓库运行 `python -m gaussianlab reconstruct --method 4dgs --input PATH --profile smoke --json`。原生 D-NeRF 需要训练和测试清单，视频需要 media。加 `--background` 时用 [任务管理](../manage-runs/SKILL.md) 跟踪至终态。

smoke 为 200×200、粗训 300、细训 700。确认 completed 包含 train、render、evaluate，报告实际模型迭代、视频、帧数、PSNR、各阶段耗时及整卡基线与峰值。保持整套形变文件。

从 `stats.train` 和 `stats.render` 分别读取 `seconds`、`device_baseline_mib` 与 `device_peak_mib`。整卡占用含其他进程，基线与峰值之差不能代表本进程独占显存。
