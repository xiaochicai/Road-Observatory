# EC601 Project — UAV Vehicle Tracking and Traffic Analytics

A Windows web app and research project for tracking vehicles in UAV video. The platform combines YOLO11s with ByteTrack, OC-SORT, or TrackTrack and exports annotated video, trajectories, and traffic summaries. The experiments compare trackers on shared detections and examine identity recovery after occlusion.

## Start the platform

1. Use Windows x64, Python 3.14, and an NVIDIA driver compatible with CUDA 12.8. From the repository root, install the pinned dependencies.

   ```powershell
   py -3.14 -m venv Platform/.venv
   .\Platform\.venv\Scripts\python.exe -m pip install --extra-index-url https://download.pytorch.org/whl/cu128 -r Platform/requirements.lock.txt
   ```

2. Download the [MariaDB 11.4.5 Windows x64 ZIP](https://archive.mariadb.org/mariadb-11.4.5/winx64-packages/mariadb-11.4.5-winx64.zip). Extract it into Platform/runtime so that Platform/runtime/mariadb-11.4.5-winx64/bin/mariadbd.exe exists.
3. Save the official [YOLO11s checkpoint](https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11s.pt) as Platform/models/yolo11s.pt. The checkpoint used here has SHA-256 85a76fe86dd8afe384648546b56a7a78580c7cb7b404fc595f97969322d502d5.
4. Run .\Platform\start.cmd and open http://127.0.0.1:8765/. The first launch initializes a local database. In **New task**, upload a video and choose a model and tracker. Completed exports are in **Results**.

## Add a model or tracker

Open **Models and trackers → Import a new resource**.

- **Model** — Choose YOLO model weights and upload a trusted YOLO detection checkpoint (.pt). Select it in **New task**. The first run validates model loading and supported vehicle classes.
- **Tracker** — Choose Tracker file and upload a .py or .zip. The upload is stored as **Pending integration**. To make a tracker selectable, integrate it into the backend and expose it in the task form. ByteTrack, OC-SORT, and TrackTrack are available out of the box.

## Reproduce the experiments

Download the images and DET/MOT annotations from the [official UAVDT site](https://sites.google.com/view/daweidu/projects/uavdt). Put the extracted UAV-benchmark-M and UAV-benchmark-MOTD_v1.0 directories under the same data root. From the repository root, use the platform environment and bundled Tracker implementations.

```powershell
$env:PYTHONPATH = (Resolve-Path .\Platform\vendor).Path
.\Platform\.venv\Scripts\python.exe scripts/run_demo.py --data-root "C:\path\to\UAVDT" --model Platform/models/yolo11s.pt --frames 600
```

See the [benchmark commands](docs/BENCHMARK.md), [experiment report](docs/EXPERIMENT_REPORT.md), and [final project report](prensentation/final/EC601_Final_Report.pdf). The [Sprint 1 plan](SPRINT1.md) records the original scope. Local datasets, weights, database files, and generated caches stay outside Git.
