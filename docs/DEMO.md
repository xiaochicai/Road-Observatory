# Initial Tracking Demo

This is a pipeline demonstration on a training sequence, not a held-out benchmark. It uses official pretrained YOLO11s weights without UAVDT fine-tuning. ByteTrack is a convenient preliminary tracker; it does not replace the planned SORT baseline. OC-SORT uses the same cached detections.

## Run

Verified run: **600 frames / 20 seconds** of M1306 on RTX 3060. Detection took **18.11 seconds** including per-frame loading and initial model warm-up (33.12 frames/s for this run). ByteTrack rendering/association took 8.56 seconds and OC-SORT 9.00 seconds. These phases are sequential, so detector-only throughput is not end-to-end throughput.

ByteTrack produced 208 distinct predicted IDs and OC-SORT 226. These totals do not determine which method is better and are not true vehicle counts. Visual inspection shows distant/background detections and potential track fragmentation; formal ground-truth matching has not been performed.

Both output videos were checked to contain 600 frames; the comparison video also decodes correctly. The five-frame initial smoke run and full 600-frame run completed for both trackers. `pip check` passed in the project environment.

From the repository root, use the project virtual environment:

```powershell
.venv\Scripts\python.exe scripts\run_demo.py --data-root "D:/BU/601/Datasets" --sequence M1306 --frames 600 --imgsz 960
```

The script filters COCO car, bus, and truck classes, detects each frame once, then feeds the resulting boxes, scores, and classes to each tracker. Tracker defaults are from the installed Ultralytics package. Differences in association settings mean this is not an isolated ablation.

## Outputs

- `results/demo/bytetrack.mp4` and `ocsort.mp4`: tracking videos.
- `results/demo/*_tracks.csv`: frame-indexed predicted IDs and boxes.
- `results/demo/detections.npz`: shared detector outputs.
- `results/demo/*_frame_*.jpg`: presentation snapshots.
- `results/demo/summary.json`: runtime, settings, and software versions.
- `results/demo/comparison.mp4`: two tracker outputs side by side.

Videos, weights, the virtual environment, and bulk arrays are excluded from Git. Share a short video separately or selectively include an appropriately sized presentation asset. Unique predicted ID totals are not true vehicle counts: fragmented tracks and incorrect detections can inflate them. Runtime measures include processing overhead and are not a controlled real-time speed benchmark.

## Remaining Research

Manually inspect natural occlusion events, run the SORT baseline, and evaluate identity recovery against ground truth. A successful demo does not establish improved IDF1/HOTA or generalization. Train/validation/test splits and parameter selection must be fixed before formal evaluation.
