# 交通分析与过线验收

## Web 使用方式

在创建任务时填写四个归一化坐标 `x1,y1,x2,y2`。坐标原点在画面左上角，取值 0–1。示例 `0.49,0.31,0.49,0.50`。结果视频的黄色箭头指向第二个端点。沿箭头看，坐标叉积由负变正表示左到右，由正变负表示右到左。

结果页显示按方向的过线次数及 10 秒分桶流量。每桶按实际覆盖时长换算辆/分。短片末尾桶的流量可能波动较大。下载项包括 `traffic.json`（统计及事件）、`trajectory_points.csv`（逐帧框中心）、`trajectory_summary.csv`（每条轨迹的起止时间、时长和观测数）。未设置计数线的任务仍可使用常规追踪功能和原有下载。

检测框中心须跨过有限线段并在两侧超过 4 像素。事件时间通过两侧观测线性插值，超过 0.5 秒的缺口不连接，每个追踪 ID 每个方向最多记一次。该口径可抑制计数线抖动，也限制同一 ID 多次真实往返的计数。轨迹断裂、漏检、ID 切换和镜头运动会影响结果。建议使用固定或相对稳定视角，报告值表示画面中与该线段相交的事件。

## 复现与结果

在平台根目录运行 `.venv/Scripts/python.exe tests/test_traffic_analytics.py`，覆盖双向穿越、抖动抑制、重复计数、线段端点范围、跨缺口、事件时间及流量分桶。

在研究仓库运行 `.venv/Scripts/python.exe scripts/run_demo.py --data-root D:/BU/601/Datasets --sequence M1306 --frames 90 --out results/traffic_validation_demo`，生成同一检测缓存下的两份标准 CSV。再从平台根目录运行下述 GT 对照命令，指定画面上的竖向线段。GT 使用 UAVDT MOT 标注中 mark=1 的车辆轨迹，帧号 1–90，30 fps。

```powershell
.venv/Scripts/python.exe tests/validate_traffic_counts.py --data-root D:/BU/601/Datasets --tracks-dir ../results/traffic_validation_demo --out results/traffic-validation
```

M1306 前后帧显示道路标记只有轻微位移，验证针对该画面线段。GT 5 次（一个方向 5 次、反方向 0 次），ByteTrack 5 次，绝对误差 0，OC-SORT 4 次，绝对误差 1、相对误差 20%。反方向 GT 为零，其相对误差留空。此案例采用同一统计规则处理预测轨迹和 GT 轨迹，衡量同一真实画面片段的过线计数误差。该短片未用于推断一般道路流量或算法总体排名。
