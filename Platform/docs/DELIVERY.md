# 交付与验证说明

## 已实现

- 本机直达工作空间：在回环地址打开概览、创建任务与历史结果。
- 概览、创建任务、任务详情、独立结果中心、模型与追踪器资源管理。
- YOLO11s + ByteTrack / OC-SORT 实际 GPU 推理，目标框、类别、追踪 ID、近期轨迹。
- 后台串行任务、上传进度、分析进度、转码状态、失败原因。
- 结果 MP4、轨迹 CSV、统计 JSON，每个任务独立目录。
- 本机 MariaDB 数据库，统一启动与停止，历史任务在重启后保留。
- YOLO `.pt` 导入和运行时检查；Tracker 文件上传保存、标记待适配。

## 实测

RTX 3060 12GB，CUDA PyTorch 2.11.0，Python 3.14.7。

同一 UAVDT M1306 的前 90 帧 / 3 秒视频：ByteTrack 首次测试产生 59 个追踪 ID，OC-SORT 产生 64 个追踪 ID。已检查结果帧中车辆框、类别、ID 与轨迹，输出视频可解码，帧数保持 90。结果不是车辆真实数量，也未计算正式检测/追踪基准精度。

真实 HTTP 测试经历 queued → running → encoding → completed，结果视频 Range 请求返回 206。独立 API 测试覆盖本机直接访问、跨站请求拦截、不可解码视频、Tracker 文件上传与结果下载。JavaScript 语法检查和 Python 依赖检查通过。

统一停止和再次启动已验证。具体报告见 `tests/verification.json` 和 `tests/network-verification.json`。

## 训练可行性

从原 UAVDT 官方训练集的 M0101 和 M0201 抽样，分别 16 帧训练、8 帧验证，统一 vehicle 类别，640 输入、batch 2、1 epoch、RTX 3060。成功产出 `data/training_smoke/trial/weights/best.pt` 与 `last.pt`。训练记录见 `data/logs/training-smoke.log` 和 `data/training_smoke/trial/results.csv`。

这不是完整训练，不能据此宣称泛化能力或精度提升，也不将该权重注册为默认模型。默认仍为原项目 YOLO11s。

## 尚需人工检查的事项

桌面浏览器访问确认未完成，因此未完成真实浏览器中的页面视觉检查、点击上传及连续播放的人工验收。后台真实 HTTP、结果视频解码和分段读取已检查，但不能替代浏览器兼容性检查。用户醒来后可从 start.cmd 打开网页进行最终展示验收。

新上传 Tracker 自动适配不在本期范围；任意版本 YOLO 的兼容性也不作保证。模型训练没有完整数据规模的评估。当前页面不支持账号管理、任务取消恢复或精确的过线车流统计。

## 初次使用

启动：项目根目录 `start.cmd`。地址：http://127.0.0.1:8765 。打开页面即可直接使用工作空间。结果中心已保留真实处理完成的样例任务，可直接用于初步展示。完整操作说明见 `README.md`。

