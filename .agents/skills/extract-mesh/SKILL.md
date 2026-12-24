---
name: extract-mesh
description: Extract one timestamp or a sequence of validated TSDF meshes from a Dynamic 2DGS run.
---

# GaussianLab · Extract surface meshes

For `dynamic-2dgs` only, run `python -m gaussianlab extract-mesh --run ID --time 0.5` for one timestamp. Replace `--time 0.5` with `--frames 20` for uniform sampling over normalized time. The options are mutually exclusive.

Verify the files, vertex counts and triangle counts for every entry in `meshes`. Report the `artifacts.meshes` path. Each mesh is extracted independently, so topology can change between frames.
