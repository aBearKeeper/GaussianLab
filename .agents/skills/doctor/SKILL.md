---
name: doctor
description: Diagnose a GaussianLab interpreter, GPU, extension, tracking files or model weight check.
---

# GaussianLab · Diagnose the environment

Run `python -m gaussianlab doctor --method METHOD --gpu 0 --json`. Substitute the requested physical GPU index for 0. Inspect the interpreter path, PyTorch, extensions, source files and diagnostic details.

Check the compiler reported by `tools.nvcc`, the driver reported by `nvidia-smi` and the PyTorch build separately. The CUDA checks cover imports and basic operations. Use a real sample to verify the full pipeline.
