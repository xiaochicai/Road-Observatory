# Phase 6 — OC-SORT 短缺口恢复

## 失败证据和假设

- M1306 GT4 的旧 ID11 最后在第 32 帧匹配，旧轨迹在第 63 帧已移除。第 114 帧检测恢复，原版输出新 ID358。已有 90 帧 buffer 审计显示旧轨迹即使仍在，关联成本仍超出门槛。此例涉及长期检测缺失或不稳定以及重新出现时的空间失配。
- M1306 GT32 在第 332 帧已有与 GT 匹配的高分检测，输出未与 GT 匹配。第 333 帧仍有高分检测，旧轨迹处于 lost，输出从 ID712 变为 ID924。此例支持检查短时空间失配和关联门槛。
- 假设是为近期丢失的轨迹增加保守的空间恢复条件，可减少短缺口后的 ID 切换。该方法以两案例已有诊断为依据，固定规则后用测试序列评估。本轮只验证一种机制，未在测试序列调参。

截图见 `gt4.png` 与 `gt32.jpg`。逐帧匹配证据见 `case_evidence.csv`。检测与输出采用各自独立的 IoU≥0.5 逐帧一对一匹配。任何检测匹配都只说明该门槛下有 GT 对应检测。

## 改动

实验版本 `ocsort_short_gap` 是 OC-SORT 子类。保留高分首轮以及原有 OCR，使用两阶段后仍未分配的高分检测。只检查距上次观测 2–4 帧、仍在 lost 集合中的轨迹。候选必须同类、中心距离不超过末次观测框对角线的 0.65 倍、宽和高比在 [1/1.6, 1.6] 内。双方各只有一个符合条件的候选时，调用原 ORU 恢复同一 ID。默认 Tracker 与平台选择保持原配置。

## 同缓存对照

| 配置 | HOTA | IDF1 | MOTA | ID 切换 |
| --- | ---: | ---: | ---: | ---: |
| OC-SORT | 45.19% | 63.40% | 33.01% | 63 |
| OC-SORT 短缺口恢复 | 45.16% | 63.42% | 32.86% | 53 |

测试集是 UAVDT 官方测试划分中的 M0801 与 M1401，共 1,348 帧，同一 YOLO11s 缓存、硬件、评估规则与基础 Tracker 参数。原版轨迹和缓存与 Phase 5 逐字节一致。变体的 ID 切换减少 10 次，MOTA 下降 0.16 个百分点，HOTA 与 IDF1 变化不到 0.03 个百分点。一次缓存回放计时不足以判断速度变化。

开发片段 M1306 前 600 帧上，稳定 ID 变化由 55 降到 52，混用候选 ID 由 3 增到 5，固定 26 个观测事件中干净保 ID 从 8 减到 7。两种配置均未保住 GT4 或 GT32 的原 ID。减少整体 ID 切换的观察结果不足以支持替换默认 OC-SORT。变体保留在离线 Benchmark 中供复现。

## 复现

运行环境与 TrackEval 版本见 `docs/BENCHMARK.md`。命令从研究仓库根目录执行。

```powershell
.venv/Scripts/python.exe -m unittest discover -s scripts -p "test_*.py"
.venv/Scripts/python.exe scripts/analyze_short_gap.py --data-root D:/BU/601/Datasets --out results/short-gap/development
.venv/Scripts/python.exe scripts/run_benchmark.py --data-root D:/BU/601/Datasets --model models/yolo11s.pt --cache-dir results/benchmark/gpu-run --trackers ocsort ocsort_short_gap --out results/short-gap/test
```

开发复现依赖本机既有 M1306 Demo 缓存和 Phase 6 复用的 Sprint 2 消融事件清单。实验用保存的原始参数，无检测器变化、重训练或额外权重。
