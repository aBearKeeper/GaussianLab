# 命令行与 Python API

[English](interface.md) · **简体中文** · [返回首页](../README_zh.md)

每次执行使用同一工作区，无需服务进程或 API Key。命令默认输出 JSON，也可显式传入 `--json`。参数错误由命令行解析器提示。任务失败时检查 `error.code`、`error.message` 和 `log`。

## 命令

在表中每条命令前加上 `python -m gaussianlab`。将 `ID` 替换为任务返回的 `run_id`。

| 命令 | 用途 |
|---|---|
| `methods` | 列出可用方法 |
| `doctor --method METHOD` | 检查运行环境 |
| `install METHOD --dry-run` | 预览安装计划 |
| `weights` | 校验 LonGaussian 权重 |
| `sample --archive data.zip` | 导入 D-NeRF 的 bouncingballs 样例 |
| `inspect --input PATH` | 识别输入格式 |
| `prepare --input PATH --method METHOD` | 预处理照片或视频 |
| `reconstruct --method METHOD --input PATH --profile smoke --gpu 0` | 执行逐场景训练和测试，或进行前馈推理 |
| `runs` | 列出工作区中的任务 |
| `status ID` | 查询阶段和进度 |
| `result ID` | 读取完整任务记录 |
| `cancel ID` | 请求取消，随后查询状态直至任务结束 |
| `render --run ID` | 使用同一模型迭代新建渲染任务 |
| `evaluate --run ID` | 重新评估已有渲染结果 |
| `extract-mesh --run ID --time 0.5` | 提取指定时刻的 Dynamic 2DGS 网格。提取序列时用 `--frames N` 替换 `--time 0.5`。 |
| `export --run ID --output NEW_DIR` | 导出已登记文件和原始记录。保留原工作区以便重渲染。 |

## Python API

```python
from gaussianlab.api import reconstruct, execute, result

job = reconstruct("4dgs", "./data/bouncingballs", profile="smoke", background=True)
print(result(job["run_id"]))
```

示例会启动后台任务，首次查询可能仍显示 `running`。模型就绪后，可用 `execute("render", run=job["run_id"])` 发起重渲染。

## 任务生命周期

默认前台执行。长任务可加 `--background` 并保存 `run_id`。仅在宿主允许进程独立于终端存活时使用后台模式。

任务状态包括 `running`、`succeeded`、`failed`、`needs_input`、`cancelled` 和 `interrupted`。收到 `GPU_BUSY` 时，检查返回的持锁任务 ID。锁按工作区和物理 GPU 编号划分，其他程序的显存占用需另行检查。

Linux 通过进程组管理子进程，Windows 通过 Job Object 管理。工作进程退出前未写入最终状态时，再次查询可识别中断。

## 运行预设

| 方法 | `smoke` | `standard` |
|---|---|---|
| 4DGS | 200 × 200，粗训 300 步、细训 700 步 | 800 × 800，粗训 3000 步、细训 20000 步 |
| Dynamic 2DGS | 宽度 200 像素，节点训练 100 步、主训练 600 步 | 原始分辨率，合计 80000 步 |
| LonGaussian | 半分辨率 | 完整分辨率 |

LonGaussian 处理的帧数由输入和 `--frames` 决定。

## 结果与统计口径

每个 `runs/ID` 目录保存 `run.json`、`progress.json`、阶段日志、配置、资源统计及可用产物。

- 耗时包含子进程启动与验证。
- 每 100 ms 采样一次整卡显存，包含同卡其他进程的占用。缺测值为 `null`。
- PSNR 为配对 RGB 测试图像逐帧 PSNR 的算术平均值。无真值的场景输出场景统计信息。不同数据集或不同背景处理方式下的数值不宜直接比较。
