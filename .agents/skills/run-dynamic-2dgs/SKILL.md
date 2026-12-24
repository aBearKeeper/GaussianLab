---
name: run-dynamic-2dgs
description: Train GaussianLab Dynamic 2DGS with node and main phases to obtain a reloadable surface model.
---

# GaussianLab · Train a dynamic surface model

Run `python -m gaussianlab reconstruct --method dynamic-2dgs --input PATH --profile smoke --json`. Native input needs RGBA images with valid foreground alpha. Raw inputs require camera registration and foreground masks.

Inspect `config.node_steps` and `config.iterations`. Verify rendered views and test metrics before [extracting meshes](../extract-mesh/SKILL.md) from the saved model. Short training verifies execution. Assess mesh quality separately.
