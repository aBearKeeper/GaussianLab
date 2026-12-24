# 输入规范

[English](data.md) · **简体中文** · [返回首页](../README_zh.md)

## 已准备的数据集

**D-NeRF** 目录包含 `transforms_train.json`、`transforms_test.json` 和对应 PNG。每个清单含 `camera_angle_x`，每帧含不带扩展名的相对 `file_path`、归一化 `time` 和 4×4 相机到世界矩阵 `transform_matrix`。动态表面需要有效的前景 Alpha 通道。

**LonGaussian** 的 `transforms.json` 包含 `w`、`h`、`fl_x`、`fl_y`、`cx`、`cy` 和有序 `frames`。路径按 `images/` 映射到 `images_8/`，仅推理时可省略外参。至少准备 24 帧。

## 照片与视频

先按[安装说明](install_zh.md)配置 `media` 环境。在以下示例中将路径、内参和 GPU 替换为实测值。`prepare` 只做预处理，返回的 `dataset_path` 可以交给 `reconstruct`。直接 `reconstruct` 也会自动准备原始素材。

```sh
python -m gaussianlab inspect --input movie.mp4
python -m gaussianlab prepare --method 4dgs --input movie.mp4 --fps 4 --frames 36 --edge 640
python -m gaussianlab reconstruct --method dynamic-2dgs --input photos --order filename --masks masks
python -m gaussianlab reconstruct --method longaussian --input photos --order filename --intrinsics 1200 1200 960 540 --frames 24
```

## 排序、裁剪与掩码

- 照片默认按 EXIF `DateTimeOriginal` 排序。如果时间戳缺失或重复，请先确认拍摄顺序，再用 `--order filename` 按文件名的自然数字顺序排列。视频按显示时间戳（PTS）抽帧，默认每秒 5 帧。`--frames N` 对视频取抽帧后的前 N 帧，对照片按序等距抽取 N 张。系统没有隐含的 150 帧上限。
- `--crop X Y W H` 在 EXIF 转正后应用，`--edge` 限制长边。使用同一台相机时，LonGaussian 使用转正后、裁剪前像素坐标系的 `FX FY CX CY`，裁剪缩放同步调整内参。需提供已校准的针孔输入，未提供内参时暂停。
- Dynamic 2DGS 可读 RGBA 或同名 PNG 掩码。掩码与转正图像同尺寸，白色为前景。视频掩码从 `00000001.png` 起，按抽帧后顺序命名。首版不做自动分割。

## 相机配准

4DGS 和 Dynamic 2DGS 对普通素材使用单相机 `SIMPLE_RADIAL` 模型。请提供至少 10 张尺寸相同的图像。顺序匹配失败且不超过 200 帧时尝试穷举匹配。

至少配准 10 帧，配准率 ≥70%，平均重投影误差 ≤2 像素，归一化后的相机平移跨度须大于 0.01，过滤后至少保留 30 个稀疏点。配准失败可读 `matching.json` 检查。

保留通过的帧，按原始时间归一化。测试视角约 10%。转换为居中的方形针孔相机并将 OpenCV 位姿转换到 Blender 约定。

拍摄时尽量保留静态背景和明显视差。重建质量取决于素材。短训练用于验证端到端可执行性。
