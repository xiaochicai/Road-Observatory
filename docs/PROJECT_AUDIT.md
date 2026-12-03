# EC601 工程审计

审计日期 2026-11-27。Phase 0 状态为 VERIFIED。下文的现场验证、历史记录和代码检查分别标明了证据范围。

## 工程边界与版本

- 研究仓库位于 `D:/BU/601/EC601-Project`。分支为 `demo/uavdt-tracking`，跟踪同名远端分支。README 有本地修改，另有未跟踪的研究脚本、实验结果、文档和 Sprint 2 演示材料。审计前后 Git 状态一致。
- Web 平台位于同级 `D:/BU/601/Platform`，当前目录没有 Git 仓库。使用 Flask、Waitress、PyMySQL、便携 MariaDB 11.4.5、原生 HTML/CSS/JS、OpenCV 和 FFmpeg。平台有独立环境、模型副本、vendor 源码及本地数据库。
- 数据集位于 `D:/BU/601/Datasets`。两个工程的依赖、检测入口和输出口径需要分别记录。平台源码后续需要明确版本化交付位置，本地凭据、数据库、视频和权重应排除在源码交付之外。

## 功能和证据

| 功能 | 代码或产物 | 状态和证据 |
| --- | --- | --- |
| YOLO 检测及真实离线 Demo | 研究仓库 `scripts/run_demo.py:24–112` | VERIFIED。Python 3.14.7、Torch 2.11.0+cu128、Ultralytics 8.4.176、RTX 3060 现场运行。 |
| 离线共享检测与双 Tracker | 同脚本 40–78 行 | VERIFIED。每帧推理一次，保存 `detections.npz`，同一数组序列送给两种 Tracker。新建实例。CLI 当前默认运行两个算法。 |
| Web 启动及页面 | 平台 `start.cmd`、`launch.py`、`frontend/index.html`、`frontend/app.js:22–26` | IMPLEMENTED。启动器启动本地数据库和服务并可打开浏览器。现场探测 8765 未监听，未启动原实例。 |
| 上传、进度和错误 | 平台 `backend/app.py:158–185,281–291` | IMPLEMENTED。上传校验包括扩展名与首帧解码。任务串行执行，状态及异常进入数据库。历史 `tests/network-verification.json` 记录 OC-SORT 任务状态和 HTTP 206。 |
| Web 推理、可视化和下载 | 平台 `backend/app.py:187–279`、`frontend/app.js:24` | IMPLEMENTED。每任务新建 YOLO、Tracker 和轨迹缓冲，绘制框、类别、ID 和最近 30 帧轨迹。FFmpeg 输出 H.264/yuv420p/faststart，无音频。历史 `tests/verification.json` 有两种算法各 90 帧记录。浏览器播放、连续任务状态隔离和全链路下载待现场验证。 |
| 原始数据导出 | 研究脚本逐 Tracker CSV；平台 `backend/app.py:231,253` | 两套 CSV 已实现。研究用 1-based 帧号、像素 LTWH、数值类别和 tracker score。平台用 1-based 帧号、`frame/fps` 秒、像素 XYXY、类别名和 tracker score。统一 schema、置信度来源和可变帧率口径待定义。 |
| 交通 Analytics | 平台 `backend/app.py:243–279` 及任务详情 | 已实现当前帧活跃数、累计不同 ID、按首次出现类别汇总、轨迹叠加和 JSON 下载。可配置过线、方向、时间分桶、完整轨迹导出及真实计数验证为 NOT STARTED。 |
| 研究实验与诊断 | `scripts/analyze_failures.py`、`run_ablation.py`、`run_detection_oracle.py`、`run_cached_scenario.py` 和对应 `docs/`、`results/` | IMPLEMENTED。已有缓存回放、ID 失败诊断、六组 OC-SORT 参数消融及 GT 辅助观测干预。现场运行了单元测试，未重跑完整实验。现有训练片段的自定义指标不能用作标准 MOT 排名。 |
| 正式 Benchmark / 新 Tracker | 研究仓库 | NOT STARTED。未发现可交付的多序列标准 HOTA、IDF1、MOTA、IDSW 或统一的两类 FPS 评估。原研究将 SORT 列为遮挡恢复基线，当前 demo 用 ByteTrack 与 OC-SORT。 |

## 模型和数据集

离线使用 `models/yolo11s.pt`，预训练权重，未使用 UAVDT 微调模型。实际参数为 960 输入尺寸、阈值 0.10、NMS IoU 0.70、COCO car/bus/truck（2/5/7）。平台使用同样三个检测参数，类别由模型名称表筛选，还包括 motorcycle、motorbike、vehicle、van 等模型中存在的标签。两端共用权重内容，但离线从 JPEG 输入，平台解码视频并逐任务推理。比较实验应使用同一缓存。

ByteTrack 和 OC-SORT 来自研究环境的 Ultralytics 实现，平台使用 vendored 副本。已比对权重、两份 Tracker 实现及两份默认 YAML 的 SHA-256，两端对应文件一致。定制 OC-SORT 的上游提交身份待补充，普通 pip 重装后的实现等价性尚未验证。平台训练 smoke 仅为可行性验证。

现场重新运行 `scripts/check_uavdt.py` 得到 UAVDT-Benchmark-M 共 50 序列、40,735 JPG 帧，18 个低空序列中 10 个为 train。数据含 `M_attr/train`、`M_attr/test`、`UAV-benchmark-M/<sequence>/img000001.jpg` 和 `UAV-benchmark-MOTD_v1.0/GT`。M1306 属于 train。MOT GT 包含跨帧 ID 与 LTWH 框，whole GT 有类别、遮挡和出视野字段。已有 ID 标注可用于标准评估，仍需在独立适配层落实评估资格、忽略区域和帧编号，并核对短片对应的 GT 帧范围。

## Phase 0 实测与复现

以 PowerShell 从研究仓库根目录运行，先将配置和产物写入当前可写工作目录。受限会话中直接导入 Ultralytics 曾因其尝试写 AppData 而失败，配置重定向后通过。

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:YOLO_OFFLINE = '1'
$auditRun = Join-Path $env:TEMP 'ec601-phase0'
$env:YOLO_CONFIG_DIR = Join-Path $auditRun 'yolo'
$env:MPLCONFIGDIR = Join-Path $auditRun 'mpl'
.venv/Scripts/python.exe -m pip check
.venv/Scripts/python.exe scripts/check_uavdt.py --data-root D:/BU/601/Datasets --out "$auditRun/data-check"
.venv/Scripts/python.exe scripts/run_demo.py --data-root D:/BU/601/Datasets --sequence M1306 --frames 90 --out "$auditRun/demo"
.venv/Scripts/python.exe -m unittest discover -s scripts -p 'test_*.py'
```

- `pip check` 通过。诊断及观测干预测试 10/10 通过。
- 现场 M1306 90 帧跑出 ByteTrack 2,699 轨迹行和 53 个不同 ID，OC-SORT 2,292 行和 54 个不同 ID。OpenCV 逐帧解码确认两个 MP4 均为 90 帧、30 fps。ID 总数仅描述输出，检测和渲染计时也不能用作正式速度对比。
- 原研究仓库保留 600 帧 Demo 和对照视频。平台历史报告来自视频输入和不同的任务执行路径，不能与此次 JPEG Demo 混算。
- 平台的实际启动入口为 `D:/BU/601/Platform/start.cmd`，地址为 `http://127.0.0.1:8765`。命令行启动可在平台根目录执行 `.venv/Scripts/python.exe launch.py --no-browser`。原平台启动会写数据库、配置和日志，本次保留其原有状态。独立环境安装和浏览器交互列为 Phase 1 或最终验收项。

