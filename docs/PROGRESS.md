# EC601 阶段进度

更新于 2026-11-27。本文件记录阶段验收状态，已有子功能和验证证据见《工程审计》。

| 阶段 | 状态 | 本次记录 |
| --- | --- | --- |
| 0 Repository Audit | VERIFIED | 审计两个工程、数据集和 Git。现场通过 GPU 双 Tracker Demo、MP4 解码、数据检查、pip check 和 10 项测试。 |
| 1 Stabilize Existing MVP | IMPLEMENTED | 隔离副本通过真实 HTTP 启动、错误、双 Tracker、H.264、下载和连续任务隔离。浏览器交互与实播待验。 |
| 2 Unified Framework | IMPLEMENTED | 共享检测、Tracker adapter、统一 CSV 已写回两个项目。离线双 Tracker 和隔离 Web HTTP 已实测，浏览器交互待验。 |
| 3 Benchmark | VERIFIED | RTX 3060 上完成 UAVDT 官方测试划分两序列及共享缓存复跑。TrackEval 1.3.0，合计 1,348 帧，已导出指标、输入指纹、图表和速度实测。 |
| 4 Traffic Analytics | IMPLEMENTED | 双向过线、流量、轨迹与 Web 下载已写回。合成用例、真实 GT 对照及隔离 HTTP 通过。浏览器交互待验。 |
| 5 Recent Tracker | VERIFIED | TrackTrack 已接入研究与 Web 路径。双序列三算法比较、独立重跑、四次隔离 HTTP 和既有测试通过。浏览器交互沿用最终现场验收项。 |
| 6 Targeted Improvement | VERIFIED | 复核 GT4 / GT32，写入独立 OC-SORT 短缺口变体。开发诊断和冻结测试两序列均执行，原版及变体输出可复现。 |
| 7 Final Delivery | IMPLEMENTED | 已整理最终报告、审计、真实演示及验收材料。Chrome 直达概览通过，浏览器内播放和全新环境安装待验证。 |

审计文档保存在本次会话输出目录。项目和平台均位于当前可写工作区以外。原源码、实验、数据库和未提交内容保持原状。按用户更新的规则，阶段评估正常即自动继续。需要重大决策或实质阻塞时暂停。



## Phase 1 验收记录

- 使用原启动器在当前工作区的隔离副本执行 `launch.py --no-browser`，并复用平台 Python 环境。创建全新的本地 MariaDB 数据目录。健康接口返回 ok，匿名任务请求返回 401，损坏的 MP4 返回 400 和明确错误。
- 运行本地验证脚本 `work/phase1.py`。以同一真实 90 帧样片通过 HTTP 依次提交 ByteTrack、OC-SORT、ByteTrack。三次均观察到 queued、running、encoding、completed，最终进度 100%。
- 三次均下载 H.264 MP4、轨迹 CSV 和统计 JSON。MP4 完整解码 90 帧，Range 请求返回 206。两次 ByteTrack CSV 逐字节相同，各 2,825 行、59 个不同追踪 ID。OC-SORT 为 2,310 行、64 个不同追踪 ID。
- HTTP 验证通过 Flask 测试客户端创建登录会话。浏览器内的验证码登录、上传交互和播放未在本次测试中验证。当前会话的内置浏览器不可用。隔离服务已关闭。实际平台和研究仓库未修改。

## Phase 2 已完成的检查

离线 90 帧检测缓存的每帧数组格式均为 N×6，连续键为 frame_1 至 frame_90。共 4,185 个检测框，其中 1,631 个得分处于 0.10 与 0.25 之间，类别为 COCO 2、5、7。默认 ByteTrack 可消费低分框，OC-SORT 默认关闭 use_byte。研究 CSV 与平台 CSV 在坐标、时间、类别和字段上存在差异。后续应由同一个模块统一输出并保留旧文件兼容。

研究仓库有 Git，而 Web 平台在独立的非 Git 目录，两端均在现有可写范围以外。把共享模块纳入研究仓库并以明确方式供平台使用，是建议的交付结构。需要明确修改落点与可写权限才能将统一接口接入实际入口。


## Phase 2 实施记录

研究侧更新 scripts/run_demo.py，新增 scripts/tracking_pipeline.py。Web 侧更新 backend/app.py 和 frontend/app.js，新增 backend/tracking_pipeline.py。共享模块以内容一致的副本交付，便于平台独立启动。新 CSV 使用 1-based 帧号、从零开始的名义帧时间和像素 XYXY。置信度来自当前帧关联检测，缺失时留空。历史导出保持原样，新下载链接仅在任务生成标准 CSV 后显示。

离线 GPU 90 帧验证的两份旧 CSV 与改动前逐字节一致，缓存 90 个数组逐一相同。新 CSV 分别有 2,699 和 2,292 行。隔离 Web 三次真视频任务均完成，四类文件下载成功，重复 ByteTrack 旧 CSV 完全相同。写回前补充了历史任务下载链接的显示条件及配置记录，已通过 Python 和 JavaScript 语法检查，该调整尚未重新做浏览器验收。写回后单元测试 10/10 通过，两个共享模块文件 SHA-256 一致。


## Phase 3 实施与验收

新增 scripts/run_benchmark.py、scripts/measure_pipeline.py 和 docs/BENCHMARK.md。固定 M0801 与 M1401，YOLO11s 共享缓存，使用 TrackEval 1.3.0 计算 HOTA、DetA、AssA、CLEAR 与 Identity。合计 1,348 帧。全部六行准确率指标及四个标准轨迹 CSV 在缓存复跑中完全重现。合成测试验证了严格忽略区域过滤及完美匹配得分。ByteTrack / OC-SORT 的汇总 HOTA 分别为 45.42 / 45.19，IDF1 为 63.37 / 63.40，MOTA 为 27.37 / 33.01，IDSW 为 33 / 63。

M0801 两轮交错计时覆盖 JPEG 解码、检测和追踪。ByteTrack 18.73、18.25 FPS，OC-SORT 18.88、19.17 FPS。Web、渲染与导出不在计时边界内。正式准确率结论限于测试划分中的两个序列，评分由 TrackEval 得出。原始指标、缓存和输出、配置、速度与图表位于会话 outputs/benchmark。


## Phase 4 实施与验收

Web 平台新增 backend/traffic_analytics.py、两个可复跑的 tests 脚本和 docs/TRAFFIC_ANALYTICS.md，并更新任务 API 和结果页。复用 Phase 2 标准轨迹 CSV。每个可选计数线配置与任务关联，无数据库 schema 迁移。支持有限线段方向计数、抗抖、跨长缺口保护、实际时长换算辆/分、完整中心点轨迹与生命周期摘要。

合成轨迹覆盖双向、抖动、重复、端点、时间插值、间断和分桶。隔离 HTTP 用真实样片连续通过 ByteTrack、OC-SORT、ByteTrack，现有文件及新增三个分析产物均可下载。四种非法计数线返回 400，不设线的任务保持原下载行为。写回后重新跑过合成测试、JavaScript 语法检查。未做浏览器实播或交互验收。

UAVDT M1306 前 90 帧，相对稳定视角。统一画面计数线下，GT 5 次、ByteTrack 5 次（误差 0）、OC-SORT 4 次（绝对误差 1，相对误差 20%）。仅验证该短片，没有把结果外推到真实物理道路流量。


## Phase 5 实施与验收

比较 Deep OC-SORT、Hybrid-SORT 与 TrackTrack 后，选择 Ultralytics 8.4.176 内置的 TrackTrack（CVPR 2025）。复用共享 Tracker adapter、统一轨迹 CSV 及 Web 过线分析。默认配置保留稀疏光流运动补偿，关闭 ReID，不提供 deleted-detection 恢复框。无新增依赖、权重或 detector。研究与平台的 Tracker 源码及 YAML 指纹一致。

用相同 Phase 3 缓存评估 M0801、M1401 共 1,348 帧。两基线准确率与轨迹 CSV 全部重现，TrackTrack 独立跑的两份 CSV 也与三算法运行逐字节一致。TrackTrack 汇总 HOTA 44.47、IDF1 64.61、MOTA 40.49、IDSW 3。同进程缓存更新约 103.68 FPS，包含运动补偿，无读帧和检测。隔离 Web 的 TrackTrack、ByteTrack、OC-SORT、TrackTrack 均完成 90 帧 H.264 及原始和分析下载，重复 TrackTrack 旧格式 CSV 一致。写回后 10 项研究测试与 JavaScript 语法检查通过。


## Phase 6 实施与验收

从 GT4 的观测缺失和过期、GT32 有高分观测但短时失配出发，添加实验性 OC-SORT 短缺口恢复。仅在两轮正常关联后对 2–4 帧 lost 轨迹启用，使用尺度归一化中心距离、类和框比例及唯一候选限制。通过明确 CLI 选择启用，已有默认 Tracker 及 Web 保持原配置。

M1306 前 600 帧诊断中，GT4 与 GT32 均未被修复。26 个固定事件中干净保 ID 由 8 降为 7，混用候选 ID 由 3 到 5。UAVDT 两测试序列同检测条件下，HOTA 45.19→45.16、IDF1 63.40→63.42、MOTA 33.01→32.86、ID 切换 63→53。结果支持保留为可选实验。13 项测试通过，实际仓库中的脚本复跑完全重现准确率及四份 CSV。复现报告、证据图和逐帧诊断位于 outputs/short-gap。

## 最终同步

最终平台已移除登录流程。Chrome 直达概览、四次免登录 HTTP 视频任务及导出均验证通过。交付材料位于 prensentation/final。浏览器内播放和干净 Windows 安装继续记录为待验。

