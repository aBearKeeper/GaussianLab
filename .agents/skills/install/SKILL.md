---
name: install
description: Install or bind isolated GaussianLab engine and preprocessing environments on Linux or Windows.
---

# GaussianLab · Install or bind an interpreter

Run from the repository root. Replace `METHOD` with `4dgs`, `dynamic-2dgs`, `longaussian` or `media`.

- To reuse an environment, preview `python -m gaussianlab install METHOD --python ABSOLUTE_PYTHON --dry-run`. Verify the path, then omit `--dry-run` to bind the interpreter and prepare the source.
- To create an environment, review `python -m gaussianlab install METHOD --dry-run`. Verify Conda, Git, the compiler and the appropriate `nvcc` version before omitting `--dry-run`.

See the [installation guide](../../../docs/install.md) for CUDA builds and model weights. Check `ready` with `python -m gaussianlab doctor --method METHOD`. Report missing resources and preserve the user's existing environments.
