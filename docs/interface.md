# CLI and Python API

**English** · [简体中文](interface_zh.md) · [Home](../README.md)

Use the same workspace across commands. No server or API key is required. Output defaults to JSON. You may also pass `--json` explicitly. The argument parser reports invalid options. For run failures, inspect `error.code`, `error.message` and `log`.

## Commands

Prefix each command with `python -m gaussianlab`. Replace `ID` with the `run_id` returned by the job.

| Command | Purpose |
|---|---|
| `methods` | List available methods |
| `doctor --method METHOD` | Check the environment |
| `install METHOD --dry-run` | Preview the installation plan |
| `weights` | Verify LonGaussian weights |
| `sample --archive data.zip` | Import the D-NeRF bouncingballs sample |
| `inspect --input PATH` | Identify the input format |
| `prepare --input PATH --method METHOD` | Preprocess photos or video |
| `reconstruct --method METHOD --input PATH --profile smoke --gpu 0` | Train and test a scene or run feed-forward inference |
| `runs` | List runs in the workspace |
| `status ID` | Check the current phase and progress |
| `result ID` | Read the full run record |
| `cancel ID` | Request cancellation and check status until the run stops |
| `render --run ID` | Start a new render from the same model iteration |
| `evaluate --run ID` | Recompute metrics for an existing render |
| `extract-mesh --run ID --time 0.5` | Extract a Dynamic 2DGS mesh. Replace `--time 0.5` with `--frames N` for a sequence. |
| `export --run ID --output NEW_DIR` | Export registered files and the run record. Keep the original workspace for future renders. |

## Python API

```python
from gaussianlab.api import reconstruct, execute, result

job = reconstruct("4dgs", "./data/bouncingballs", profile="smoke", background=True)
print(result(job["run_id"]))
```

This example starts a background job, so the first result may still show `running`. Once the model is ready, use `execute("render", run=job["run_id"])` to start another render.

## Run lifecycle

Commands run in the foreground by default. For long jobs, pass `--background` and save the `run_id`. Use this option only if the host lets processes outlive the terminal.

A run can be `running`, `succeeded`, `failed`, `needs_input`, `cancelled` or `interrupted`. If you receive `GPU_BUSY`, check the returned ID of the job holding the lock. Locks are scoped to the workspace and physical GPU index. Check other applications’ GPU use separately.

Linux manages child processes in process groups. Windows uses a Job Object. Querying a run again detects a worker that exited before recording a final state.

## Profiles

| Method | `smoke` | `standard` |
|---|---|---|
| 4DGS | 200 × 200, 300 coarse + 700 fine steps | 800 × 800, 3000 coarse + 20000 fine steps |
| Dynamic 2DGS | 200 pixels wide, 100 node + 600 main steps | Original resolution, 80000 steps in total |
| LonGaussian | Half resolution | Full resolution |

The input and `--frames` determine the LonGaussian frame count.

## Results and measurements

Each `runs/ID` directory stores `run.json`, `progress.json`, phase logs, configuration, resource statistics and available artifacts.

- Timings include subprocess startup and validation.
- GPU memory is sampled every 100 ms across the entire device, including other processes. Missing readings are `null`.
- PSNR is the arithmetic mean of per-frame PSNR values for paired RGB test images. Scenes without ground truth report scene statistics. Compare scores only across compatible datasets and background settings.
