---
name: select-method
description: Choose a GaussianLab method for dynamic playback, a surface sequence, or a long scene scan.
---

# GaussianLab · 选择算法

用 `python -m gaussianlab inspect --input PATH` 识别输入，再按期望结果选择。动态新视角选 4dgs。表面和逐时刻三角网格选 dynamic-2dgs，需要可靠前景。静态长序列扫描选 longaussian，需要内参和有序帧。

视频可对应三种目标。用户没说清时，先确认要动态回放、几何表面还是融合场景。不要承诺单图能产生真实动态几何。
