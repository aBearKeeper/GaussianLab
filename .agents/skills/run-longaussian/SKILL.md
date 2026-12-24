---
name: run-longaussian
description: Run full pretrained LonGaussian long-sequence inference and verify the merged Gaussian scene.
---

# GaussianLab · Run LonGaussian inference

Run `python -m gaussianlab weights` to verify all four weight files. For a DL3DV scene, run `python -m gaussianlab reconstruct --method longaussian --input PATH --frames 24 --profile smoke`. Raw media requires `media` and calibrated intrinsics in pixels.

The `smoke` profile uses half resolution. Omitting `--frames` processes the full sequence, so check resources first. Verify `inference.context_count`, `inference.num_gaussians`, neural merging, depth filtering, sky handling and `artifacts.ply`. Full-context inference has no held-out PSNR.
