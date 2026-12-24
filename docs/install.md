# Installation and environment reuse

**English** · [简体中文](install_zh.md) · [Home](../README.md)

Run `python -m gaussianlab` from the repository root. Python 3.11 is recommended for this command. To enable the `gaussianlab` command, run `python -m pip install -e .`. The default workspace is `.lab/` in a checkout or `.gaussianlab` in your home directory for a wheel installation. Choose a workspace with enough disk space and keep it consistent across sessions.

```sh
export GAUSSIANLAB_HOME=/path/to/workspace
python -m gaussianlab install dynamic-2dgs --dry-run
python -m gaussianlab install dynamic-2dgs
python -m gaussianlab doctor --method dynamic-2dgs --gpu 0
```

In PowerShell, set `$env:GAUSSIANLAB_HOME = 'D:\GaussianLabData'`. Replace the method in the example with `4dgs`, `dynamic-2dgs`, `longaussian` or `media`.

Git applies the patches. The first source download requires access to GitHub or a local cache of the pinned revision. For offline transfers, copy the entire `sources/METHOD` directory, including `source.json` and, for LonGaussian, the nested `loger/submodules/alltracker` directory. Use trusted code, dataset manifests and weights.

## Reuse an existing environment

```sh
python -m gaussianlab install 4dgs --python /path/to/cuda/bin/python
python -m gaussianlab install media --python /path/to/media/bin/python
python -m gaussianlab doctor --method 4dgs
python -m gaussianlab doctor --method media
```

Binding records the absolute interpreter path and prepares the engine source. To isolate new packages, use the existing interpreter to run `python -m venv --system-site-packages /path/to/new-env`, then bind the new interpreter. Leave the original research environment intact.

The workspace file `config.json` holds machine-specific bindings. Bind the interpreters again after moving to another machine. To fetch the source alone, use `install METHOD --source-only`.

## Install from scratch

The automated recipes require Conda, Git and sufficient disk space. Prepare an NVIDIA driver, a supported C++ compiler and a CUDA Toolkit compatible with the PyTorch build. On Linux, set `CUDA_HOME` and `PATH`. On Windows, use a developer shell configured for MSVC and `nvcc`.

Review the command arguments with `--dry-run`. If setup fails, check for partial environments in the workspace’s `envs/` directory. Keep the logs and either use a fresh workspace or bind a repaired interpreter explicitly.

| Method | Suggested starting point | Checks |
|---|---|---|
| `4dgs` | Python 3.8, PyTorch 2.1 cu121 | The rasterizer must return color, radii and depth. The standard 3DGS module with the same name may be incompatible. |
| `dynamic-2dgs` | Python 3.8, PyTorch 2.1 cu121 | Surfel rasterizer, simple-knn, PyTorch3D v0.7.5, nvdiffrast and Open3D |
| `longaussian` | Linux, Python 3.11, PyTorch 2.6 cu124 | Upstream `requirements-lock.txt`, gsplat, AllTracker and four weight files |
| `media` | Python 3.11 | PyCOLMAP in CPU mode and FFmpeg on `PATH` |

4DGS uses fixed D-NeRF settings and needs no MMCV configuration parser. Compile extensions separately for the two per-scene training engines. Set `MAX_JOBS` to limit memory use during parallel builds. Allow extra disk space for weights, build caches and samples.

## LonGaussian weights

```sh
python -m gaussianlab install longaussian
python -m gaussianlab weights --download
python -m gaussianlab weights
python -m gaussianlab doctor --method longaussian
```

You can also place the [four files with matching checksums](../manifests/weights.json) in the workspace’s `weights/` directory. Preserve the `LoGeR_star` subdirectory. Downloads rely on the upstream hosts and Hugging Face. Review the [model terms and sources](../THIRD_PARTY_LICENSES.md) before downloading. Inference requires verified weights.
