# Agent 接口

每次执行使用同一工作区。命令默认输出 JSON，--json 可显式传入。下表中省去前缀 `python -m gaussianlab`。参数错误由 argparse 返回。业务失败请检查 error.code、error.message 和 log，服务进程与 API Key 均无需配置。

| 操作 | 用途 |
|---|---|
| methods / doctor --method METHOD | 查询能力和环境 |
| install METHOD --dry-run / weights | 检查安装配方和权重 |
| sample --archive data.zip | 导入 D-NeRF bouncingballs |
| inspect --input PATH / prepare --input PATH --method METHOD | 识别结构、处理素材 |
| reconstruct --method METHOD --input PATH --profile smoke --gpu 0 | 逐场景训练及测试，或执行前馈推理 |
| runs / status ID / result ID | 发现历史任务、阶段进度、完整清单 |
| cancel ID | 请求取消，随后查询到终态 |
| render --run ID / evaluate --run ID | 使用同一迭代新建渲染任务，或重新评估现有渲染 |
| extract-mesh --run ID --time 0.5 | Dynamic 2DGS 单时刻提取。序列用 --frames N 替代 --time |
| export --run ID --output NEW_DIR | 导出已登记的文件与原记录。保留原工作区以便重渲染 |

```python
from gaussianlab.api import reconstruct, execute, result
job = reconstruct("4dgs", "./data/bouncingballs", profile="smoke", background=True)
print(result(job["run_id"]))
# 完成后可使用 execute("render", run=job["run_id"])
```

默认前台执行。长任务可加 --background，保存 run_id。任务状态为 running、succeeded、failed、needs_input、cancelled 或 interrupted。收到 GPU_BUSY 时检查返回的持锁 ID。锁按工作区和物理 GPU 编号划分，其他程序占用需另查。只在进程可以独立于终端存活的宿主使用后台模式。Linux 通过进程组回收子进程，Windows 通过 Job Object 管理。退出后重新查询会识别失去所有者的任务。

4DGS smoke 为 200×200、300+700 步，standard 为 800×800、3000+20000 步。Dynamic 2DGS smoke 以 200 像素宽度执行 100 步节点和 600 步主训练，standard 使用原始分辨率与合计 80000 步。LonGaussian smoke 为半分辨率，standard 为完整分辨率，帧数由输入和 --frames 决定。

每个 runs/ID 保存 run.json、progress.json、阶段日志、配置、资源统计及可用产物。时间包含子进程启动与验证。显存按 100 ms 采样，含同卡其他进程，缺测时为 null。图像质量为配对 RGB 测试帧 PSNR 的算术平均。无真值的场景输出统计信息。不同数据集或不同背景协议下的数值不宜直接比较。
