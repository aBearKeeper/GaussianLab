---
name: render
description: Re-render a verified GaussianLab 4DGS or Dynamic 2DGS model after training, including failed downstream jobs.
---

# GaussianLab · Render a saved model

Run `python -m gaussianlab result ID`. Confirm that the run has a verified `model` and the original dataset is available. The model remains usable if a later phase failed. Run `python -m gaussianlab render --run ID --gpu 0` on the selected GPU.

Save the new run ID and check rendering and evaluation results. 4DGS produces a test-view video. Dynamic 2DGS produces test images. The source run retains its original metrics.
