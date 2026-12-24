---
name: get-started
description: Start a GaussianLab checkout from a repository link and verify the first reconstruction.
---

# GaussianLab · Get started

Run `python -m gaussianlab methods --json` from the repository root. Choose the engine for the user's goal. For the first 4DGS example, run `python -m gaussianlab doctor --method 4dgs` and follow the [installation skill](../install/SKILL.md) to resolve missing dependencies. Raw photos and videos also require `media`.

Prefer an existing D-NeRF directory for the first test. Otherwise, use `python -m gaussianlab sample` to extract bouncingballs from the official dataset archive, or add `--archive PATH` to import a local ZIP. Pass the returned `input` path to the [low-memory 4DGS test](../run-4dgs/SKILL.md).
