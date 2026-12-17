# Road Observatory

**Vehicle tracking and traffic analytics for drone video.** A local web app that turns UAV footage into tracked vehicles, trajectories and line-crossing counts, plus a controlled study of how the choice of tracker changes identity continuity and the counts built on it.

[![tests](https://github.com/xiaochicai/Road-Observatory/actions/workflows/tests.yml/badge.svg)](https://github.com/xiaochicai/Road-Observatory/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.14-3776AB)
![YOLO11s](https://img.shields.io/badge/detector-YOLO11s-00A3E0)
![Trackers](https://img.shields.io/badge/trackers-ByteTrack%20%7C%20OC--SORT%20%7C%20TrackTrack-377c6c)
[![License: AGPL-3.0](https://img.shields.io/badge/license-AGPL--3.0-blue)](LICENSE)

<p align="center">
  <img src="docs/images/demo.webp" width="860" alt="ByteTrack tracking vehicles at a UAVDT intersection, with IDs, recent trails and a yellow counting line">
  <br>
  <sub>Platform output on UAVDT M1306: YOLO11s + ByteTrack, track IDs, 30-frame trails and a counting line (yellow arrow).</sub>
</p>

## Highlights

- **End-to-end local platform.** Upload a video, pick a detector and tracker, and get an annotated H.264 video, per-frame tracks, directional line-crossing events and flow in vehicles per minute. Built with Flask, Waitress, MariaDB and a dependency-free HTML/JS frontend with English and Chinese UI.
- **Controlled tracker comparison.** ByteTrack, OC-SORT and TrackTrack receive the *same cached detections*, so differences come from association alone. Scored with TrackEval (HOTA, IDF1, MOTA, ID switches) on 1,348 frames from two held-out UAVDT test sequences.
- **Failure-driven research.** Frame-level analysis of identity losses under occlusion led to a short-gap re-association variant for OC-SORT. It reduced ID switches but did not recover the target cases, so it stays opt-in. The negative result is reported in full.
- **Validated downstream metric.** Line-crossing counts were checked against UAVDT ground truth, showing that two trackers fed identical detections can report different counts.

## Results

Pretrained YOLO11s (image size 960, confidence 0.10, NMS IoU 0.70, COCO car/bus/truck), identical post-NMS boxes for every tracker, UAVDT test sequences M0801 and M1401.

![HOTA, IDF1 and MOTA for ByteTrack, OC-SORT and TrackTrack](reports/figures/tracker-comparison.png)

| Tracker | HOTA | IDF1 | MOTA | ID switches | Tracker update FPS* |
| --- | ---: | ---: | ---: | ---: | ---: |
| ByteTrack | **45.42%** | 63.37% | 27.37% | 33 | **404.5** |
| OC-SORT | 45.19% | 63.40% | 33.01% | 63 | 280.2 |
| TrackTrack | 44.47% | **64.61%** | **40.49%** | **3** | 103.7 |

<sub>*Tracker update only, replaying cached detections. Excludes decoding, detection, rendering and export. End-to-end JPEG-decode-to-track throughput on M0801 was 18.3–19.2 FPS for ByteTrack and OC-SORT on an RTX 3060.</sub>

**What the numbers say**

- **No single winner.** TrackTrack cut ID switches from 33–63 to 3 and had the highest MOTA, while ByteTrack kept the best HOTA and was about 4× faster per update. Each tracker ran its shipped default configuration (thresholds, low-score association and camera-motion compensation differ), so this compares configurations, not isolated mechanisms.
- **Tracker choice changes downstream counts.** On M1306 frames 1–90, five ground-truth vehicles crossed the counting line. ByteTrack counted 5 and OC-SORT counted 4 from the same detections.
- **A plausible fix that didn't work.** Short-gap recovery reduced OC-SORT ID switches from 63 to 53, but HOTA moved from 45.19% to 45.16%, neither illustrated failure case kept its original ID, and cross-identity mixing candidates rose from 3 to 5.

Details: [experiment report](docs/EXPERIMENT_REPORT.md) · [benchmark protocol](docs/BENCHMARK.md) · [final report (PDF)](reports/EC601_Final_Report.pdf) · [raw metrics](reports/evidence/)

## The platform

<p align="center">
  <img src="docs/images/ui-task-details.jpg" width="860" alt="Task details page with the result video, download buttons and line-crossing statistics">
</p>

| New task | Models and trackers |
| --- | --- |
| <img src="docs/images/ui-new-task.jpg" alt="New task form with model, tracker and optional counting line"> | <img src="docs/images/ui-models.jpg" alt="Model library with YOLO11s and the three built-in trackers, plus a resource import form"> |

- Background job queue with upload, tracking and encoding progress, and failure messages
- Each task keeps its own result video, `tracks.csv`, a standardized track CSV, `summary.json` and, with a counting line, `traffic.json` and trajectory exports
- Import custom YOLO `.pt` weights from the UI. Uploaded tracker code is stored but never executed automatically.
- Everything runs on the local machine; videos never leave it

## How it works

![Architecture: web uploads and UAVDT frames feed YOLO11s; detections are cached and replayed through a shared tracker adapter; outputs go to playback/export and TrackEval](reports/figures/architecture.png)

One detection interface serves both workflows. The web app runs detection and tracking frame by frame. The research scripts run detection once, cache the boxes, and replay the identical arrays through each tracker so the comparison is fair and reproducible.

## Quick start (Windows)

Requires Windows x64, Python 3.14 and an NVIDIA driver compatible with CUDA 12.8.

1. Create the environment from the repository root:

   ```powershell
   py -3.14 -m venv Platform/.venv
   .\Platform\.venv\Scripts\python.exe -m pip install --extra-index-url https://download.pytorch.org/whl/cu128 -r Platform/requirements.lock.txt
   ```

2. Download the [MariaDB 11.4.5 Windows x64 ZIP](https://archive.mariadb.org/mariadb-11.4.5/winx64-packages/mariadb-11.4.5-winx64.zip) and extract it so that `Platform/runtime/mariadb-11.4.5-winx64/bin/mariadbd.exe` exists.
3. Save the [YOLO11s checkpoint](https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11s.pt) as `Platform/models/yolo11s.pt` (SHA-256 `85a76fe86dd8afe384648546b56a7a78580c7cb7b404fc595f97969322d502d5`).
4. Run `.\Platform\start.cmd` and open <http://127.0.0.1:8765/>. The first launch initializes the local database.
5. In **New task**, upload a video and choose a model and tracker. Optionally enter a counting line as `x1,y1,x2,y2` in 0–1 frame coordinates, for example `0.49,0.31,0.49,0.50`. Results appear under **Results**.

To add a detector, open **Models and trackers → Import a resource** and upload a trusted YOLO detection checkpoint (`.pt`). It is validated on its first run. See [traffic analytics](Platform/docs/TRAFFIC_ANALYTICS.md) for the counting rules and export formats.

## Reproduce the experiments

Download the images and DET/MOT annotations from the [official UAVDT site](https://sites.google.com/view/daweidu/projects/uavdt) and put `UAV-benchmark-M` and `UAV-benchmark-MOTD_v1.0` under one data root. From the repository root, using the platform environment and the bundled tracker implementations:

```powershell
$env:PYTHONPATH = (Resolve-Path .\Platform\vendor).Path
.\Platform\.venv\Scripts\python.exe -m pip install --no-deps trackeval==1.3.0
.\Platform\.venv\Scripts\python.exe scripts/run_benchmark.py --data-root "C:\path\to\UAVDT" --model Platform/models/yolo11s.pt --sequences M0801 M1401 --out results/benchmark/run
```

[BENCHMARK.md](docs/BENCHMARK.md) covers cached replay, the timing script and the evaluation protocol. The lightweight unit tests run without a GPU:

```powershell
python Platform/tests/test_traffic_analytics.py
cd scripts; python -m unittest test_ablation test_detection_oracle
```

## Repository layout

| Path | Contents |
| --- | --- |
| [`Platform/`](Platform/) | Web app: backend, frontend, launcher, tests and vendored Ultralytics |
| [`scripts/`](scripts/) | Benchmark, cached replay, failure analysis, ablation, detection-oracle and short-gap experiments (outputs go to `results/`, which is created on demand) |
| [`reports/`](reports/) | Final report PDF, figures, metric CSVs and manifests, and the exported demo task |
| [`docs/`](docs/) | [Experiment report](docs/EXPERIMENT_REPORT.md), [benchmark protocol](docs/BENCHMARK.md) and earlier [milestones](docs/milestones/) |

## Limitations

- Benchmark results cover two UAVDT test sequences (1,348 frames), computed with TrackEval rather than the official MATLAB toolkit.
- The detector is pretrained on COCO and not fine-tuned on UAVDT.
- Counts are image-space crossings of a drawn segment. Camera motion, missed detections and ID switches can shift them, and the GT validation covers one 3-second clip.
- Unique track IDs overcount vehicles when tracks fragment.

## Acknowledgements

Individual project by **Xiaochi Cai** for EC601 at Boston University, Fall 2026. Detection and tracker implementations come from [Ultralytics](https://github.com/ultralytics/ultralytics) (AGPL-3.0), metrics from [TrackEval](https://github.com/JonathonLuiten/TrackEval), and data from the [UAVDT benchmark](https://sites.google.com/view/daweidu/projects/uavdt). See [third-party components](Platform/docs/THIRD_PARTY.md).

## License

[AGPL-3.0](LICENSE), matching the vendored [Ultralytics](https://github.com/ultralytics/ultralytics) code that the platform and experiments build on. UAVDT frames shown in figures and the demo remain subject to the dataset's own terms.
