# Phase 5 — TrackTrack

## 候选对照

| 方法 | 发表 | 机制与接入成本 |
| --- | --- | --- |
| Deep OC-SORT | ICIP 2023 | 通过自适应外观嵌入处理遮挡。作者实现为 MIT，完整设置使用 ReID 权重及额外依赖。 |
| Hybrid-SORT | AAAI 2024 | 把置信度、形状等弱线索用于关联。作者实现为 MIT，独立接入需适配其 YOLOX 生态和可选 ReID 路径。 |
| TrackTrack | CVPR 2025 | 基于轨迹的迭代多线索关联和初始化。本机 Ultralytics 8.4.176 已包含实现，可以直接复用检测缓存。 |

[Deep OC-SORT 作者代码](https://github.com/GerardMaggiolino/Deep-OC-SORT) · [Hybrid-SORT 作者代码](https://github.com/ymzis69/HybridSORT) · [TrackTrack 论文](https://openaccess.thecvf.com/content/CVPR2025/papers/Shim_Focusing_on_Tracks_for_Online_Multi-Object_Tracking_CVPR_2025_paper.pdf)

选择现有 Ultralytics 的 TrackTrack 实现。研究环境和平台的 AGPL-3.0 源码及 YAML 均通过 SHA-256 检查，其源文件哈希分别为 `6be47b128ee84eb8a7ea5bec292ee4008827e43f97f126b969f80e809c4f384f` 和 `33fcd0cf42023fabc1cff93e8769f949e3f92a39219a8b7de157fc612a1de37a`。沿用默认阈值 0.60 / 0.25 / 0.70，分别对应高分、低分和新轨迹。关闭 ReID，无额外权重。启用稀疏光流全局运动补偿，需读取源图像，追踪计时包含这项处理。共享缓存提供 NMS 后的框、不包含 deleted-detection 恢复输入。项目配置与论文报告配置存在这些差异。 [Ultralytics 实现](https://github.com/ultralytics/ultralytics/blob/main/ultralytics/trackers/track_tracker.py) · [配置](https://github.com/ultralytics/ultralytics/blob/main/ultralytics/cfg/trackers/tracktrack.yaml)

## 对照结果

同一份 Phase 3 检测缓存、相同 M0801 和 M1401 测试序列及 TrackEval 1.3.0 口径，共 1,348 帧。两种基线的准确率和轨迹 CSV 与 Phase 3 完全一致。两个检测缓存文件的内容也完全一致。

| Tracker | HOTA | IDF1 | MOTA | IDSW | 追踪 FPS |
| --- | ---: | ---: | ---: | ---: | ---: |
| ByteTrack | 45.42 | 63.37 | 27.37 | 33 | 404.54 |
| OC-SORT | 45.19 | 63.40 | 33.01 | 63 | 280.21 |
| TrackTrack | 44.47 | 64.61 | 40.49 | 3 | 103.68 |

TrackTrack 的 IDSW 较少，IDF1 和 MOTA 较高，HOTA 较低，追踪端速度也较低。不同检测阈值、确认条件、轨迹覆盖率和运动补偿均可能影响结果，需要单独消融才能估计各因素的作用。这组结果覆盖两个测试序列。追踪 FPS 为该次同进程缓存回放的 adapter 更新耗时，不含读帧、YOLO 或输出。

## 复现

从研究仓库根目录运行。TrackEval 安装及缓存首次生成方式见 `docs/BENCHMARK.md`。

```powershell
.venv/Scripts/python.exe scripts/run_benchmark.py --data-root D:/BU/601/Datasets --model models/yolo11s.pt --cache-dir results/benchmark/gpu-run --trackers bytetrack ocsort tracktrack --out results/benchmark/phase5
```

只评估 TrackTrack 时使用 `--trackers tracktrack`。平台创建任务时也可选择 TrackTrack，输出与现有追踪器使用相同标准 CSV，并可配置过线统计。
