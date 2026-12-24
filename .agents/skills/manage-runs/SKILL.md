---
name: manage-runs
description: Find, monitor, cancel or export a GaussianLab job across conversations.
---

# GaussianLab · Monitor, cancel or export a run

Use the original workspace. Run `python -m gaussianlab runs` and then `python -m gaussianlab status ID`. Check `progress` and `log` while the run is active. Use `python -m gaussianlab result ID` for the final record. Parse JSON even when the exit status is nonzero.

When the user requests cancellation, run `python -m gaussianlab cancel ID` and verify the final state before reporting `cancelled`. Export with `python -m gaussianlab export --run ID --output NEW_DIR`. If `GPU_BUSY` returns an active run ID, check that run before resubmitting. Use foreground mode on hosts that terminate background processes.
