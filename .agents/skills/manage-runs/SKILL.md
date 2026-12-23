---
name: manage-runs
description: Find, monitor, cancel or export a GaussianLab job across conversations.
---

# GaussianLab · 查询及取消

从同一工作区执行 `python -m gaussianlab runs`，然后 `python -m gaussianlab status ID`。运行中查看 progress 和 log，终态用 `python -m gaussianlab result ID`。返回码非零也要解析 JSON。

按用户要求用 `cancel ID`，等状态确认 cancelled。用 `export --run ID --output NEW_DIR` 导出。GPU_BUSY 返回当前持锁 ID，避免重复提交。宿主会回收后台进程时使用前台模式。
