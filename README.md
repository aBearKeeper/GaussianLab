# GaussianLab

**English** · [简体中文](README_zh.md)

GaussianLab gives coding agents a local interface to three Gaussian reconstruction methods. Use **4DGS** to render a dynamic scene from new viewpoints, **Dynamic 2DGS** to extract a moving surface, or **LonGaussian** to reconstruct a scene from a long image sequence.

[Agent guide](AGENTS.md) · [Installation](docs/install.md) · [Input formats](docs/data.md) · [CLI and Python API](docs/interface.md) · [Test results](docs/verification.md)

## Start with an agent

Give an agent with local shell access the repository URL or the path to your checkout. Ask it to read [AGENTS.md](AGENTS.md) and use the relevant [skills](.agents/skills). GaussianLab runs locally without an API key or a chat service. The user guides are available in English and Simplified Chinese. Agent instructions and skills are in English.

> Read AGENTS.md and check this machine. Run the low-memory 4DGS smoke test on `bouncingballs`. Return the test-view video, PSNR, training and rendering times, and peak GPU memory usage across the whole device.

For your own data, include the local paths in your request. For example, you can ask the agent to extract a mesh or reconstruct a longer sequence.

> Run Dynamic 2DGS on this dynamic sequence using the supplied foreground masks. Extract a triangle mesh at `t=0.5`.

> Run LonGaussian on 24 frames from this ordered sequence using the supplied camera intrinsics. Return the merged Gaussian scene.

## Choose a method

| Goal | Method | Input | Outputs |
|---|---|---|---|
| Render a dynamic scene from new viewpoints | `4dgs` | D-NeRF data, or ordered photos or video with camera parallax | Canonical Gaussians, deformation weights, test-view PNGs, MP4 and PSNR |
| Reconstruct a moving surface | `dynamic-2dgs` | A dynamic sequence with foreground alpha or matching masks | Control-node model, test views and meshes at requested times |
| Reconstruct a scene from a long sequence | `longaussian` | At least 24 ordered frames with known camera intrinsics | Merged 3D Gaussian scene in PLY format and an inference report |

For ordinary photos or videos, install the `media` environment with `python -m gaussianlab install media`. For LonGaussian, follow the [weight setup instructions](docs/install.md) before inference.

## Run the 4DGS smoke test

Run the following commands from the repository root. Python 3.11 is recommended for the CLI. Management commands use only the standard library. Each reconstruction engine runs in its own Python environment.

### 1. Preview the installation

```sh
python -m gaussianlab methods
python -m gaussianlab install 4dgs --dry-run
```

Check disk space, network access and GPU availability. A fresh installation requires Conda, Git, an NVIDIA driver, a compatible CUDA Toolkit and a C++ compiler.

### 2. Set up and check the engine

```sh
python -m gaussianlab install 4dgs
python -m gaussianlab doctor --method 4dgs
```

To reuse a compatible CUDA environment, replace the install command with `python -m gaussianlab install 4dgs --python /absolute/path/to/python`. Continue once `doctor` reports `ready: true`.

### 3. Reconstruct the sample

```sh
python -m gaussianlab sample
python -m gaussianlab reconstruct --method 4dgs --input .lab/datasets/bouncingballs --profile smoke --json
```

The `sample` command downloads the full D-NeRF ZIP and extracts only `bouncingballs`. If you set `GAUSSIANLAB_HOME`, pass the `input` path returned by `sample` to `--input`. If you already have a D-NeRF dataset, skip the download and use its directory.

The `smoke` profile runs 300 coarse and 700 fine training steps at 200 × 200 pixels, then renders and evaluates the held-out views. Save the `run_id` from the JSON output. Use `python -m gaussianlab result RUN_ID` to retrieve the artifact paths, PSNR, timings and GPU memory statistics.

## Platform support

Linux with NVIDIA CUDA is the primary platform. All three engines have been tested on Linux. Windows testing covers 4DGS and media preprocessing. The tests used existing Python environments. A fresh Conda installation has yet to be verified end to end. See the [test results](docs/verification.md) for configurations and limitations.

## Development

- `gaussianlab/` contains the CLI, job runner, media preprocessing and engine adapters.
- `manifests/` pins upstream commits and weight checksums. `engines/` holds patches and launch settings. `environments/` lists dependencies.
- [AGENTS.md](AGENTS.md) indexes 14 skills. Agents without native skill support can read the Markdown files directly.
- Run `python -m unittest discover -s tests -v` for unit tests. Media tests are skipped when their dependencies are missing. GPU validation runs separately.

The installer fetches pinned upstream source code for the selected engine. Datasets and model weights are obtained separately. See [third-party licenses and sources](THIRD_PARTY_LICENSES.md) for the applicable terms.
