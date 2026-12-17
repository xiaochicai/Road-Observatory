# UAVDT benchmark

Run from the repository root using the platform environment, with `$env:PYTHONPATH` pointing to `Platform\vendor` as in the main README. Install the fixed evaluation package into that environment.

```powershell
.\Platform\.venv\Scripts\python.exe -m pip install --no-deps trackeval==1.3.0
.\Platform\.venv\Scripts\python.exe scripts/run_benchmark.py --data-root C:/path/to/UAVDT --model Platform/models/yolo11s.pt --sequences M0801 M1401 --out results/benchmark/gpu-run
.\Platform\.venv\Scripts\python.exe scripts/run_benchmark.py --data-root C:/path/to/UAVDT --model Platform/models/yolo11s.pt --sequences M0801 M1401 --cache-dir results/benchmark/gpu-run --out results/benchmark/replay
```

Use a new output directory for each run. An optional `--trackers` list selects a subset of `bytetrack`, `ocsort` and `tracktrack`, or adds the experimental `ocsort_short_gap`. TrackEval may report an optional BURST dependency warning. UAVDT box-based metrics do not use that dependency.

## Evaluation protocol

- M0801 and M1401 are two held-out sequences in the official UAVDT test split. Defaults were frozen before inference. The same pretrained YOLO11s, settings and per-frame detection arrays feed both trackers. Evaluation uses a single vehicle class.
- The input adapter retains marked GT from frame 1 through the last eligible GT frame. For the sequences listed by the official toolkit, it removes predictions whose boxes are strictly contained within a same-frame ignore region. The two selected sequences use in-view value 1 throughout and have no MOTChallenge distractor categories. The metrics use TrackEval's HOTA, CLEAR and Identity implementations and aggregate with the metric-specific combine functions.
- The result covers a two-sequence subset and is calculated in TrackEval. It is not a reproduction of the official MATLAB leaderboard.
- Tracker FPS times the per-frame adapter update with precomputed detections, excluding frame reads and output. The staged compute FPS divides the evaluated frame count by detector wall time plus each tracker’s update time. It includes detector JPEG loading and first-run warm-up and excludes the separate replay decode, rendering, CSV export, evaluation and Web overhead. The replay does not report a detector-based speed.
- This is an accuracy comparison of the shipped default configurations. ByteTrack uses low-confidence association and OC-SORT leaves it disabled. The result does not isolate the association mechanisms.

## Outputs

`metrics.csv` contains per-sequence and combined results. `manifest.json` records detector/tracker settings, software, hardware, GT and cache hashes. The per-sequence tracker CSVs use the primary standardized schema. `comparison.png` visualizes the combined results. Cached detections are in per-sequence NPZ files for exact shared replay.

For an actual wall-clock pipeline measurement, run the separate timing entry point on M0801:

```powershell
.\Platform\.venv\Scripts\python.exe scripts/measure_pipeline.py --frames-dir C:/path/to/UAVDT/UAV-benchmark-M/M0801 --model Platform/models/yolo11s.pt --out results/benchmark/gpu-run/pipeline_speed.csv
```

The timing loop includes JPEG decode, detector inference and tracker update. It excludes initial warm-up, Web processing, visualization and export. Each tracker runs twice, with reversed order in the second trial.
