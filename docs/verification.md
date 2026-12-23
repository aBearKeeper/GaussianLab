# 验收记录

## P0
- Windows 端确认 Python 3.11、CUDA Toolkit 12.1、RTX 3050 Ti Laptop 4 GiB、独立 4DGS 运行环境及 bouncingballs 样例可用。
- Linux x86_64 使用 RTX 3090 24 GiB，CUDA Toolkit 12.1 / 12.4。
- GPU 可用性按实际运行重新检查。测试中有其他进程时，整卡基线、峰值含其占用。
## P1
- 三个固定提交均已取回。两项安装清单单测通过。Windows 绑定现有解释器，4DGS 与 media 的 doctor 均通过。Linux 以已有依赖为只读基础新建独立 venv，额外编译了带深度输出的光栅化器。未测试全新 Conda 下载安装。
