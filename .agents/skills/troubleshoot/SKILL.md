---
name: troubleshoot
description: Resolve GaussianLab installation, GPU, registration, missing model and output failures.
---

# GaussianLab · Troubleshoot a failed run

Run `python -m gaussianlab result ID` and inspect `phase`, `error`, `log` and `completed`. Read the end of the relevant log. For a failed environment check, run `python -m gaussianlab doctor --method METHOD`.

For `GPU_OOM`, check other processes on the device and explain the tradeoffs of changing the configuration. Request missing order information, intrinsics, masks or better footage for failed registration. Prefer re-rendering if a verified model is available. Never report a failed run as successful.
