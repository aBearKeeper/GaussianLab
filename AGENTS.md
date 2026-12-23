# GaussianLab for agents

从此仓库根目录运行 `python -m gaussianlab`。用户提供的是本地素材路径。无需 API Key。首先了解目标，读取下列与任务匹配的 Markdown。未启用 Skills 的客户端也可以直接读取文件。

- [从零开始](.agents/skills/get-started/SKILL.md) — Start a GaussianLab checkout from a repository link and verify the first reconstruction.
- [安装或绑定解释器](.agents/skills/install/SKILL.md) — Install or bind isolated GaussianLab engine and preprocessing environments on Linux or Windows.
- [环境诊断](.agents/skills/doctor/SKILL.md) — Diagnose a GaussianLab interpreter, GPU, extension, tracking files or model weight check.
- [选择算法](.agents/skills/select-method/SKILL.md) — Choose a GaussianLab method for dynamic playback, a surface sequence, or a long scene scan.
- [准备素材](.agents/skills/prepare-data/SKILL.md) — Prepare ordered photos, video, alpha masks, crops and scaled intrinsics for GaussianLab.
- [检查相机配准](.agents/skills/estimate-cameras/SKILL.md) — Run and interpret GaussianLab PyCOLMAP registration for a moving camera in a dynamic sequence.
- [动态新视角](.agents/skills/run-4dgs/SKILL.md) — Run Wu 4DGS dynamic view reconstruction or a low-memory bouncingballs smoke test in GaussianLab.
- [训练动态表面](.agents/skills/run-dynamic-2dgs/SKILL.md) — Train GaussianLab Dynamic 2DGS with node and main phases to obtain a reloadable surface model.
- [前馈场景重建](.agents/skills/run-longaussian/SKILL.md) — Run full pretrained LonGaussian long-sequence inference and verify the merged Gaussian scene.
- [重渲染](.agents/skills/render/SKILL.md) — Re-render a verified GaussianLab 4DGS or Dynamic 2DGS model after training, including failed downstream jobs.
- [网格提取](.agents/skills/extract-mesh/SKILL.md) — Extract one timestamp or a sequence of validated TSDF meshes from a Dynamic 2DGS run.
- [评估](.agents/skills/evaluate/SKILL.md) — Compute or interpret paired held-out PSNR for a GaussianLab run.
- [查询及取消](.agents/skills/manage-runs/SKILL.md) — Find, monitor, cancel or export a GaussianLab job across conversations.
- [故障诊断](.agents/skills/troubleshoot/SKILL.md) — Resolve GaussianLab installation, GPU, registration, missing model and output failures.

## 执行约定

- 先确认 `GAUSSIANLAB_HOME` 和指定 GPU。默认工作目录为仓库下的 `.lab/`。仅下载所选引擎所需的依赖、示例和权重。保护用户素材及既有环境。
- 通过 CLI 或 Python API 执行任务。不要将路径拼成 Shell 命令。以 JSON 的 state 和已校验的 artifacts 为准。命令参数用 `--help` 获取。
- 允许长时间运行的宿主可用 `--background`。保存 32 位 run_id，查询到终态。未完成时准确报告当前阶段。缺少关键信息时使用 error 和日志说明原因。
- 报告实际配置、指标及其口径、耗时、整卡显存基线和峰值、产物链接。没有样本的显存用“缺测”。机器配置、数据、权重与生成产物不得提交到 Git。
