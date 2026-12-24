---
name: estimate-cameras
description: Run and interpret GaussianLab PyCOLMAP registration for a moving camera in a dynamic sequence.
---

# GaussianLab · Check camera registration

Run `python -m gaussianlab prepare --method 4dgs --input VIDEO --edge 640`. This uses PyCOLMAP on the CPU. Inspect `matching.json`, `poses.json` and `frames.json` in the run directory when available. Report the number of registered frames, missing frames and reprojection error.

For `POSE_QUALITY`, check overlap, static background features and camera translation. Suggest recapturing footage if the viewpoint is fixed or the subject fills the frame. Never fabricate transforms. LonGaussian estimates poses with its model and the supplied intrinsics.
