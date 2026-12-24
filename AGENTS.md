# GaussianLab for agents

Run `python -m gaussianlab` from the repository root. Work with the user's local media paths. GaussianLab requires no API key. Identify the desired output first, then read the relevant skill below. Clients without native skill support can open each Markdown file directly.

## Setup and inputs

- [Get started](.agents/skills/get-started/SKILL.md)
- [Install or bind an interpreter](.agents/skills/install/SKILL.md)
- [Diagnose the environment](.agents/skills/doctor/SKILL.md)
- [Choose a method](.agents/skills/select-method/SKILL.md)
- [Prepare input media](.agents/skills/prepare-data/SKILL.md)
- [Check camera registration](.agents/skills/estimate-cameras/SKILL.md)

## Reconstruction and outputs

- [Reconstruct dynamic views with 4DGS](.agents/skills/run-4dgs/SKILL.md)
- [Train a dynamic surface model](.agents/skills/run-dynamic-2dgs/SKILL.md)
- [Run LonGaussian inference](.agents/skills/run-longaussian/SKILL.md)
- [Render a saved model](.agents/skills/render/SKILL.md)
- [Extract surface meshes](.agents/skills/extract-mesh/SKILL.md)
- [Evaluate test views](.agents/skills/evaluate/SKILL.md)

## Job management

- [Monitor, cancel or export a run](.agents/skills/manage-runs/SKILL.md)
- [Troubleshoot a failed run](.agents/skills/troubleshoot/SKILL.md)

## Execution rules

- Check `GAUSSIANLAB_HOME` and the selected GPU first. A checkout defaults to `.lab/`. Download only the dependencies, samples and weights needed for the selected engine. Preserve the user's media and existing environments.
- Use the [CLI or Python API](docs/interface.md). Pass paths as arguments and never interpolate them into shell commands. Inspect `--help` for options. Rely on the JSON `state` and verified `artifacts`.
- Use `--background` only on hosts that support long-lived processes. Save the 32-character `run_id` and poll until the run reaches a final state. For unfinished work, report the current phase. Use `error` and the log to explain missing inputs or failures.
- Report the effective settings, metrics and how they were computed, timings, device-wide GPU memory baseline and peak, and links to artifacts. Label missing samples as unavailable. Keep machine configuration, data, weights and generated artifacts out of Git.

## Documentation

Keep user guides in matching English (`NAME.md`) and Simplified Chinese (`NAME_zh.md`) editions. Link the two editions in both directions and link to the same language when navigating between guides. Write all other documentation, including this file and the skills, in English.
