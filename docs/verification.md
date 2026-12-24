# Verification results

**English** · [简体中文](verification_zh.md) · [Home](../README.md)

## P0 · Test environments

- Windows had Python 3.11, CUDA Toolkit 12.1, an RTX 3050 Ti Laptop GPU with 4 GiB, a dedicated 4DGS environment and the bouncingballs sample.
- Linux x86_64 used an RTX 3090 with 24 GiB and CUDA Toolkit 12.1 / 12.4.
- Recheck GPU availability before each run. Device-wide baseline and peak memory include other processes on the same GPU.

## P1 · Source and environment setup

All three pinned revisions were fetched. Both installation manifest tests passed. On Windows, existing interpreters were bound and `doctor` passed for 4DGS and media. On Linux, a separate virtual environment used existing dependencies as a read-only base. The rasterizer with depth output was compiled separately. A fresh Conda download and installation was not tested.

## P2 · 4DGS training and rendering

The 200 × 200 test ran 300 coarse and 700 fine steps. Checks passed for 20 PNG pairs, video decoding and per-frame PSNR. Times include subprocess startup.

- Windows achieved 25.651 dB. Training took 39.641 seconds and rendering took 20.953 seconds. Device memory rose from 2069 to 2407 MiB during training and from 2171 to 2361 MiB during rendering.
- Linux achieved 26.077 dB. Training took 44.136 seconds and rendering took 17.468 seconds. Other processes on the GPU changed their memory use substantially during training, so these readings cannot establish per-process memory use.

## P3 · Dynamic 2DGS training and meshes

- On Linux, bouncingballs ran for 100 node steps and 600 main steps. Training took 54.764 seconds and test-view rendering took 25.278 seconds. PSNR was 21.722 dB.
- The meshes at `t=0` and `t=1` contained 103840 and 117413 triangles respectively. Reusing the model at `t=0.5` yielded 110862 triangles. The meshes were read back successfully. Geometric accuracy was not evaluated.

## P4 · LonGaussian inference

On Linux, inference used the first 24 frames of a DL3DV scene at half resolution. The initial source transfer omitted AllTracker. Restoring it allowed inference to finish in 107.031 seconds. All four weight files passed SHA256 checks. The scene PLY matched the inference record with 127642 merged Gaussians. The run used no ground-truth extrinsics and had no held-out PSNR. The CUDA median operation warned that deterministic results were not guaranteed.

## P5 · Media preprocessing and registration

- Six installation and media tests passed. Coverage included a 152-frame sequence, alpha, intrinsics updates, missing frame order and missing masks.
- A local video yielded 36 frames at 4 fps with a 640-pixel long edge. Registration succeeded for 30 frames with a mean reprojection error of 1.085 pixels. The 4DGS test used 27 training views and 3 test views, reaching 16.333 dB. A separate conversion of the extracted photos also passed.
- An evenly spaced sample of 30 JPEGs had insufficient registration. The job paused with `POSE_QUALITY` before training, as expected.

## P6 · Job management and recovery

- On Windows, a background job completed rendering and evaluation after the submitting terminal closed, producing 20 frames at 25.651 dB. A host that restricted child process lifetimes led to a correctly detected interruption. A concurrent request for the same GPU returned `GPU_BUSY` and the active `run_id`.
- After cancellation during coarse training, a new job acquired the GPU once the previous process exited. A simulated rendering failure followed a successful training run. Reloading the model yielded a successful render at 26.066 dB. The original run remained `failed`.
- All 13 unit tests in the media environment passed, including concurrency, missing artifacts, model reuse after failure, cancellation and interruption. Real jobs provided additional process lifecycle checks.

## P7 · Independent checkout and cross-platform verification

- A fresh local clone had only a cached copy of upstream sources and paths to existing interpreters and sample data. An independent agent followed [AGENTS.md](../AGENTS.md) and the skills to bind the environments, train, render and evaluate. Independent calculation confirmed 25.811 dB over 20 test pairs. The H.264 video decoded to 20 frames at 30 fps. Training took 38.890 seconds with device memory rising from 2163 to 2413 MiB. Rendering took 20.672 seconds with memory rising from 2171 to 2295 MiB. The working tree stayed clean.
- Feedback led to improvements in binding previews, metric retrieval and GPU memory reporting. All 14 skills passed format checks and local Markdown links resolved. A wheel built from tracked files installed in another directory and could load manifests, patches and installation recipes for all three engines. A local ZIP imported through `sample` yielded 150 training and 20 test frames. The online sample download was not tested.
- PyTorch3D was pinned to the commit for the public v0.7.5 tag. Reusing existing CUDA environments leaves fresh Conda setup unverified.
- All 15 final tests passed on both Windows and Linux. Re-rendering and evaluating in separate processes reproduced 25.651 dB on Windows and 26.077 dB on Linux. The exported video was present on Windows.
- Linux coverage included all three engines. Windows coverage included 4DGS and the FFmpeg / PyCOLMAP media pipeline. Dynamic 2DGS and LonGaussian were not tested on Windows. The checks establish that these configurations ran successfully. They did not cover paper-scale training or full-length video benchmarks.
