# GaussianLab

[English](README.md) · **简体中文**

GaussianLab 为编程 Agent 提供统一的本地接口，支持三种高斯重建方法。用 **4DGS** 从新视角回放动态场景，用 **Dynamic 2DGS** 提取运动物体的表面，或用 **LonGaussian** 从长图像序列重建场景。

[Agent 操作指南（英文）](AGENTS.md) · [安装说明](docs/install_zh.md) · [输入规范](docs/data_zh.md) · [命令行与 Python API](docs/interface_zh.md) · [实测记录](docs/verification_zh.md)

## 通过 Agent 开始

把仓库地址或本地项目路径发给能执行本机命令的 Agent，请它先阅读 [AGENTS.md](AGENTS.md)，再按任务选择对应的 [Skill](.agents/skills)。GaussianLab 在本地运行，无需配置 API Key 或聊天服务。用户指南提供中英双语版本，Agent 指令和 Skill 统一使用英文。

> 读取 AGENTS.md，检查这台机器的运行环境。用 `bouncingballs` 跑一次 4DGS 低显存验证，返回测试视角视频、PSNR、训练和渲染耗时，以及整卡显存峰值。

使用自己的素材时，在请求中附上本地路径。你可以让 Agent 提取网格，或从较长的图像序列重建场景。

> 用我提供的前景掩码，对这段动态序列运行 Dynamic 2DGS，提取 `t=0.5` 时刻的三角网格。

> 从这段有序图像序列中取 24 帧，使用我提供的相机内参运行 LonGaussian，返回融合后的高斯场景。

## 选择重建方法

| 目标 | 方法 | 输入 | 产物 |
|---|---|---|---|
| 从新视角回放动态场景 | `4dgs` | D-NeRF 数据，或具有相机视差的有序照片或视频 | 规范空间高斯、形变权重、测试视角 PNG、MP4 和 PSNR |
| 重建运动物体表面 | `dynamic-2dgs` | 带前景 Alpha 通道或配套掩码的动态序列 | 控制节点模型、测试视角图像和指定时刻的网格 |
| 从长序列重建场景 | `longaussian` | 至少 24 帧有序图像及已知相机内参 | 融合后的 3D 高斯场景（PLY）和推理报告 |

处理普通照片或视频时，先用 `python -m gaussianlab install media` 安装媒体处理环境。运行 LonGaussian 前，还需按[安装说明](docs/install_zh.md)准备模型权重。

## 运行 4DGS 低显存验证

在仓库根目录执行以下命令。建议用 Python 3.11 运行命令行工具。管理命令只依赖标准库，各重建引擎分别使用独立的 Python 环境。

### 1. 预览安装计划

```sh
python -m gaussianlab methods
python -m gaussianlab install 4dgs --dry-run
```

先检查磁盘空间、网络和 GPU 是否可用。从零安装需要 Conda、Git、NVIDIA 驱动、兼容的 CUDA Toolkit 和 C++ 编译器。

### 2. 配置并检查引擎

```sh
python -m gaussianlab install 4dgs
python -m gaussianlab doctor --method 4dgs
```

如果已有兼容的 CUDA 环境，将安装命令替换为 `python -m gaussianlab install 4dgs --python /absolute/path/to/python`，并填入实际的解释器绝对路径。确认 `doctor` 返回 `ready: true` 后继续。

### 3. 重建示例场景

```sh
python -m gaussianlab sample
python -m gaussianlab reconstruct --method 4dgs --input .lab/datasets/bouncingballs --profile smoke --json
```

`sample` 会下载完整的 D-NeRF ZIP 压缩包，仅解压 `bouncingballs`。如果设置了 `GAUSSIANLAB_HOME`，请将 `sample` 返回的 `input` 路径传给 `--input`。如果已有 D-NeRF 数据集，可跳过下载并直接指定数据目录。

`smoke` 预设在 200 × 200 像素下执行 300 步粗训和 700 步细训，随后渲染并评估留出的测试视角。保存 JSON 输出中的 `run_id`，将它代入 `python -m gaussianlab result RUN_ID`，即可查询产物路径、PSNR、耗时和显存统计。

## 平台支持

首选平台为配备 NVIDIA CUDA 的 Linux。三个引擎均已在 Linux 上验证，Windows 上已验证 4DGS 和媒体预处理。测试复用了已有的 Python 环境，从零创建 Conda 环境的完整安装流程尚未验证。具体配置和限制见[实测记录](docs/verification_zh.md)。

## 开发

- `gaussianlab/` 包含命令行工具、任务执行器、媒体预处理和引擎适配器。
- `manifests/` 记录上游提交和权重校验值，`engines/` 存放补丁和启动参数，`environments/` 提供依赖清单。
- [AGENTS.md](AGENTS.md) 索引了 14 个 Skill。没有原生 Skill 支持的 Agent 也可以直接读取这些 Markdown 文件。
- 运行 `python -m unittest discover -s tests -v` 执行单元测试。缺少媒体依赖时会跳过相关测试。真实 GPU 验收需单独执行。

安装程序会按选定的引擎获取固定版本的上游源码。数据集和模型权重需另行准备。来源和适用条款见[第三方声明](THIRD_PARTY_LICENSES_zh.md)。
