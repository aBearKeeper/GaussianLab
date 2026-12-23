---
name: troubleshoot
description: Resolve GaussianLab installation, GPU, registration, missing model and output failures.
---

# GaussianLab · 故障诊断

从仓库运行 `python -m gaussianlab result ID`，检查 phase、error、log、completed，再读对应日志末尾。预检失败用 `python -m gaussianlab doctor --method METHOD`。

遇到 GPU_OOM 先检查同卡占用，说明调整配置的影响。缺顺序、内参、掩码或相机配准失败时补充数据。已有有效模型优先重渲染，禁止将失败的任务报告为成功。
