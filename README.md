# GaussianLab

**Agent-native Gaussian reconstruction for dynamic scenes, moving surfaces and long image sequences.**

Give an agent with local shell access this checkout and ask it to read [AGENTS.md](AGENTS.md). It can inspect the hardware, prepare media, launch a job and return verified artifacts. No API key or chat service is needed. See [installation](docs/install.md), [inputs](docs/data.md), [command reference](docs/interface.md) and [test evidence](docs/verification.md).

## 用自然语言开始

> 读取 AGENTS.md。检查这台机器，使用 bouncingballs 跑一次 4DGS 低显存重建。给我测试视频、PSNR、耗时和整卡显存峰值。

> 对这个带前景掩码的动态序列执行 Dynamic 2DGS，提取 t=0.5 的三角网格。

> 用这个带相机内参的连续序列跑 LonGaussian，先取 24 帧，返回完整高斯场景。

| 用户目标 | method | 输入 | 产物 |
|---|---|---|---|
| 动态视角回放 | `4dgs` | D-NeRF 或有视差的有序素材 | 规范高斯和形变权重、测试 PNG、MP4、PSNR |
| 动态物体表面 | `dynamic-2dgs` | 有有效前景 Alpha 的动态数据 | 控制节点模型、测试图、按时间提取的 Mesh |
| 长序列场景扫描 | `longaussian` | 已知内参的有序序列 | 融合后的 3DGS PLY 和推理报告 |

## 快速开始

在仓库根目录用 Python 3.11 运行。管理命令只需标准库。先查看安装计划，在安装前检查可用磁盘、网络、GPU 及编译环境。

```sh
python -m gaussianlab methods
python -m gaussianlab install 4dgs --dry-run
python -m gaussianlab install 4dgs
python -m gaussianlab doctor --method 4dgs
python -m gaussianlab sample
python -m gaussianlab reconstruct --method 4dgs --input .lab/datasets/bouncingballs --profile smoke --json
```

有可复用的 CUDA 环境时，将上面的安装步骤换成 `python -m gaussianlab install 4dgs --python /absolute/path/to/python`。已有 D-NeRF 数据时可跳过 sample 并传入真实目录。sample 下载完整 D-NeRF ZIP，仅提取 bouncingballs。设置了 GAUSSIANLAB_HOME 时请使用 sample 返回的 input。

## 运行环境

Linux NVIDIA CUDA 是首选平台。Windows 验证了媒体转换和 4DGS。测试使用现有 Python 环境，自动安装配方尚未在空白系统上端到端验证。详情见[实测记录](docs/verification.md)。

三个算法有独立的 Python 解释器和进程。首次安装会获取固定版本源码，权重和数据另行准备。仓库只跟踪适配代码、补丁和使用说明。保留外部来源及其条款，见[第三方声明](THIRD_PARTY_LICENSES.md)。

## 开发

- `gaussianlab/` 包含命令行、任务执行器、媒体转换和算法适配器。
- `manifests/` 固定上游提交及权重校验值，`engines/` 存放补丁和启动参数，`environments/` 提供依赖清单。
- [Agent 操作指南](AGENTS.md) 索引 14 个 Skills。只支持 Markdown 的助手也可以逐项读取。
- `python -m unittest discover -s tests -v` 运行单测。媒体测试需要 media 依赖，未安装会跳过。真实 GPU 验收另行执行。
