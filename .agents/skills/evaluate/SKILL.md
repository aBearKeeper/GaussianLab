---
name: evaluate
description: Compute or interpret paired held-out PSNR for a GaussianLab run.
---

# GaussianLab · Evaluate test views

Reconstruction and re-rendering for 4DGS and Dynamic 2DGS include evaluation. Start with `python -m gaussianlab result ID` and inspect `metrics.psnr_db`, `metrics.per_frame_psnr_db` and `config.model.white_background`.

To recompute metrics, run `python -m gaussianlab evaluate --run ID` on a 4DGS or Dynamic 2DGS run with a render directory. A separate evaluation creates a new run ID.

Check `metrics.frames`, `metrics.psnr_db` and `metrics.per_frame_psnr_db`. Report the arithmetic mean across frames, resolution, split and background handling. Image PSNR does not measure mesh accuracy. Do not report held-out scores for full-context inference.
