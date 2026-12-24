# 安装与环境复用

[English](install.md) · **简体中文** · [返回首页](../README_zh.md)

管理入口推荐 Python 3.11，直接在项目根目录执行 `python -m gaussianlab`。在源码仓库中，默认工作区为 `.lab/`。可选 `python -m pip install -e .` 以启用 `gaussianlab` 命令。若使用 wheel，默认数据目录为用户目录下的 `.gaussianlab`。建议显式指定一个有足够空间的工作区，所有对话保持相同设置。

```sh
export GAUSSIANLAB_HOME=/path/to/workspace
python -m gaussianlab install dynamic-2dgs --dry-run
python -m gaussianlab install dynamic-2dgs
python -m gaussianlab doctor --method dynamic-2dgs --gpu 0
```

PowerShell 设置用 `$env:GAUSSIANLAB_HOME = 'D:\GaussianLabData'`。将引擎名换成 `4dgs`、`dynamic-2dgs`、`longaussian` 或 `media`。

Git 负责应用补丁。首次获取源码需要 GitHub 或本地已准备的同版本缓存。离线迁移时复制 `sources/METHOD` 整个目录，包含 `source.json` 及 LonGaussian 嵌套的 `loger/submodules/alltracker`。安装与运行使用受信任的代码、数据清单和权重。

## 有现成环境

```sh
python -m gaussianlab install 4dgs --python /path/to/cuda/bin/python
python -m gaussianlab install media --python /path/to/media/bin/python
python -m gaussianlab doctor --method 4dgs
python -m gaussianlab doctor --method media
```

绑定命令只记录解释器绝对路径并准备引擎源码。要隔离新增的包，可先用已有解释器运行 `python -m venv --system-site-packages /path/to/new-env` 再绑定新解释器。不要原地更新用户已有的研究环境。

工作区下的 `config.json` 是本机绑定，迁移后需重新绑定。只获取源码用 `install METHOD --source-only`。

## 从空环境安装

自动配方依赖 Conda、Git、足够的磁盘空间。准备与 torch 构建匹配的 CUDA Toolkit、受支持的 C++ 编译器和 NVIDIA 驱动。Linux 设置 `CUDA_HOME` 和 `PATH`，Windows 使用已配置 MSVC 和 `nvcc` 的开发者终端。

先用 `--dry-run` 检查参数数组。创建失败时先检查工作区 `envs` 下的残留，保留日志并使用新工作区或显式绑定修复后的解释器。

| 方法 | 推荐起点 | 特别检查 |
|---|---|---|
| `4dgs` | Python 3.8，torch 2.1 cu121 | 深度光栅化器返回颜色、半径和深度。普通 3DGS 的同名模块可能不兼容 |
| `dynamic-2dgs` | Python 3.8，torch 2.1 cu121 | Surfel 光栅化、simple-knn、PyTorch3D v0.7.5、nvdiffrast 和 Open3D |
| `longaussian` | Linux Python 3.11，torch 2.6 cu124 | 使用上游 `requirements-lock.txt`、gsplat、AllTracker 及四份权重 |
| `media` | Python 3.11 | PyCOLMAP CPU 模式，`PATH` 另需 FFmpeg |

4DGS 使用固定的 D-NeRF 参数，不需要 MMCV 解析外部配置。两个逐场景引擎均需独立编译扩展。为避免多次编译占满内存可设置 `MAX_JOBS`。权重、扩展编译缓存和样例会占用额外空间。

## LonGaussian 权重

```sh
python -m gaussianlab install longaussian
python -m gaussianlab weights --download
python -m gaussianlab weights
python -m gaussianlab doctor --method longaussian
```

也可以按[权重清单](../manifests/weights.json)核对四份文件的校验值，再将它们放到工作区的 `weights/` 目录下，保留 `LoGeR_star` 子目录。下载依赖上游及 Hugging Face。首次下载请了解[模型条款和来源](../THIRD_PARTY_LICENSES_zh.md)。未验证的权重不能用于推理。
