# 输入规范

**原生数据。** D-NeRF 目录包含 transforms_train.json、transforms_test.json 和对应 PNG。每个清单含 camera_angle_x，每帧含不带扩展名的相对 file_path、归一化 time 和 4×4 相机到世界矩阵 transform_matrix。动态表面需要有效 Alpha。LonGaussian 的 transforms.json 包含 w、h、fl_x、fl_y、cx、cy 和有序 frames。路径按 images/ 映射到 images_8/，仅推理时可省略外参。至少准备 24 帧。

**普通素材。** 先安装 media。在以下示例中将路径、内参和 GPU 替换为实测值。prepare 只做预处理，返回的 dataset_path 可以交给 reconstruct。直接 reconstruct 也会自动准备原始素材。

```sh
python -m gaussianlab inspect --input movie.mp4
python -m gaussianlab prepare --method 4dgs --input movie.mp4 --fps 4 --frames 36 --edge 640
python -m gaussianlab reconstruct --method dynamic-2dgs --input photos --order filename --masks masks
python -m gaussianlab reconstruct --method longaussian --input photos --order filename --intrinsics 1200 1200 960 540 --frames 24
```

- 照片默认按 EXIF DateTimeOriginal 排序。时间缺失或相同请确认顺序再用 --order filename，自然数字排序。视频按真实 PTS 抽取，默认 5 fps。--frames 对视频取前 N 个选中帧，对照片按序等距取样。无隐式 150 帧上限。
- --crop X Y W H 在 EXIF 转正后应用，--edge 限制长边。统一镜头时，LonGaussian 使用转正后、裁剪前像素坐标系的 FX FY CX CY，裁剪缩放同步调整内参。需提供已校准的针孔输入，未提供内参时暂停。
- Dynamic 2DGS 可读 RGBA 或同名 PNG 掩码。掩码与转正图像同尺寸，白色为前景。视频掩码从 00000001.png 起，按抽帧后顺序命名。首版不做自动分割。
- 动态方法对普通素材采用单相机 SIMPLE_RADIAL 估计。至少 10 张等尺寸图像。顺序匹配失败且不超过 200 帧时尝试穷举。至少配准 10 帧且比例 ≥70%，平均误差 ≤2 像素，需要相机平移和有效稀疏点。配准失败可读 matching.json 检查。保留通过的帧，按原始时间归一化。测试视角约 10%。转换为居中的方形针孔相机并将 OpenCV 位姿转换到 Blender 约定。
- 拍摄时尽量保留静态背景和明显视差。重建质量取决于素材。短训练用于验证端到端可执行性。
