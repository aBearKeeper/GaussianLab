---
name: select-method
description: Choose a GaussianLab method for dynamic playback, a surface sequence, or a long scene scan.
---

# GaussianLab · Choose a method

Run `python -m gaussianlab inspect --input PATH` to identify the input. Match the method to the requested output.

- Use `4dgs` for dynamic novel views.
- Use `dynamic-2dgs` for surfaces and time-specific triangle meshes. Check that reliable foreground masks or alpha are available.
- Use `longaussian` for a merged scene from a long scan of a static environment. It requires ordered frames and camera intrinsics.

Video can serve all three goals. If the goal is unclear, ask whether the user wants dynamic playback, surface geometry or a merged scene. Do not promise true dynamic geometry from one image.
