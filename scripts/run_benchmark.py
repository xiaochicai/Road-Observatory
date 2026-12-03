"""Compare both UAVDT trackers using identical detections and TrackEval metrics."""
import argparse
from collections import defaultdict
import csv
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
from types import SimpleNamespace
import platform
from time import perf_counter

os.environ.setdefault("YOLO_OFFLINE", "1")
os.environ.setdefault("YOLO_CONFIG_DIR", str(Path.cwd() / ".local" / "ultralytics"))

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
from ultralytics import YOLO
from trackeval.metrics import CLEAR, HOTA, Identity
from tracking_pipeline import DETECTOR_DEFAULTS, TRACKERS, TRACK_FIELDS, Tracker, detect, track_rows


from ocsort_short_gap import RECOVERY_DEFAULTS, ShortGapOCSORT


EXPERIMENTAL_TRACKER = "ocsort_short_gap"


def build_tracker(name):
    if name != EXPERIMENTAL_TRACKER:
        return Tracker(name)
    tracker = Tracker("ocsort")
    tracker.config.update(RECOVERY_DEFAULTS)
    tracker.config["tracker_type"] = name
    tracker.backend = ShortGapOCSORT(SimpleNamespace(**tracker.config))
    return tracker


IGNORE_SEQUENCES = set("M0203 M0205 M0208 M0403 M0601 M0602 M0606 M0701 M0802 M1001 M1004 M1007 M1009 M1101 M1301 M1302 M1303 M1401".split())
CLASSES = [2, 5, 7]


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def annotation_rows(path):
    frames = defaultdict(list)
    with path.open() as handle:
        for row in csv.reader(handle):
            if row:
                frame, ident, x, y, width, height, mark, *_ = map(int, row)
                if frame >= 1 and mark:
                    frames[frame].append((ident, x, y, x + width, y + height))
    return frames


def track_inputs(gt, predictions, ignores, frames):
    def encode(items):
        ids = sorted({row[0] for frame in range(1, frames + 1) for row in items.get(frame, ())})
        lookup = {ident: index for index, ident in enumerate(ids)}
        frame_ids, boxes = [], []
        for frame in range(1, frames + 1):
            rows = items.get(frame, ())
            values = [lookup[row[0]] for row in rows]
            if len(values) != len(set(values)):
                raise ValueError(f"Duplicate identity in frame {frame}")
            frame_ids.append(np.asarray(values, dtype=int))
            boxes.append(np.asarray([row[1:] for row in rows], dtype=float).reshape(-1, 4))
        return frame_ids, boxes, len(ids)

    filtered = {
        frame: [row for row in rows if not any(
            row[1] > x1 and row[2] > y1 and row[3] < x2 and row[4] < y2
            for _, x1, y1, x2, y2 in ignores.get(frame, ()))]
        for frame, rows in predictions.items()
    }
    gt_ids, gt_boxes, gt_count = encode(gt)
    pred_ids, pred_boxes, pred_count = encode(filtered)
    similarities = []
    for a, b in zip(gt_boxes, pred_boxes):
        intersection = np.maximum(np.minimum(a[:, None, 2:], b[:, 2:]) -
                                  np.maximum(a[:, None, :2], b[:, :2]), 0).prod(axis=-1)
        union = (a[:, 2:] - a[:, :2]).prod(axis=-1)[:, None] + (b[:, 2:] - b[:, :2]).prod(axis=-1) - intersection
        similarities.append(np.divide(intersection, union, out=np.zeros_like(intersection), where=union > 0))
    return dict(num_timesteps=frames, gt_ids=gt_ids, tracker_ids=pred_ids,
                num_gt_ids=gt_count, num_tracker_ids=pred_count,
                num_gt_dets=sum(map(len, gt_ids)), num_tracker_dets=sum(map(len, pred_ids)),
                similarity_scores=similarities)


def compare(args):
    args.out.mkdir(parents=True, exist_ok=False)
    device = 0 if torch.cuda.is_available() else "cpu"
    model = YOLO(str(args.model))
    metrics = [HOTA(), CLEAR({"PRINT_CONFIG": False}), Identity({"PRINT_CONFIG": False})]
    raw = {name: [dict() for _ in metrics] for name in args.trackers}
    timings = {}
    manifest = dict(data_root=str(args.data_root.resolve()), model=str(args.model.resolve()), model_sha256=digest(args.model), trackeval=version("trackeval"),
                    ultralytics=version("ultralytics"), torch=torch.__version__, python=platform.python_version(),
                    system=platform.platform(), gpu=torch.cuda.get_device_name(0) if device == 0 else None,
                    detector={**DETECTOR_DEFAULTS, "classes": CLASSES}, sequences={},
                    tracker_configs={name: build_tracker(name).config for name in args.trackers})
    source_manifest = None
    if args.cache_dir:
        source_manifest = json.loads((args.cache_dir / "manifest.json").read_text(encoding="utf-8"))
        for key in ("model_sha256", "ultralytics", "detector"):
            if source_manifest[key] != manifest[key]:
                raise ValueError(f"Cache provenance differs for {key}")
    gt_root = args.data_root / "UAV-benchmark-MOTD_v1.0" / "GT"
    for seq in args.sequences:
        print(f"Running {seq}", flush=True)
        gt_file = gt_root / f"{seq}_gt.txt"
        ignore_file = gt_root / f"{seq}_gt_ignore.txt"
        gt = annotation_rows(gt_file)
        ignores = annotation_rows(ignore_file) if seq in IGNORE_SEQUENCES else {}
        frames = max(gt)
        paths = [args.data_root / "UAV-benchmark-M" / seq / f"img{i:06}.jpg" for i in range(1, frames + 1)]
        cache_file = args.out / f"{seq}_detections.npz"
        if args.cache_dir:
            source_file = args.cache_dir / cache_file.name
            source_sequence = source_manifest["sequences"][seq]
            if source_sequence["frames"] != frames or source_sequence["cache_sha256"] != digest(source_file):
                raise ValueError(f"Cache provenance differs for {seq}")
            with np.load(source_file, allow_pickle=False) as source:
                cached = [source[f"frame_{i}"] for i in range(1, frames + 1)]
            detection_seconds = None
        else:
            started = perf_counter()
            cached = [detect(model, str(path), CLASSES, device) for path in paths]
            detection_seconds = perf_counter() - started
        np.savez_compressed(cache_file, **{f"frame_{i}": boxes for i, boxes in enumerate(cached, 1)})
        manifest["sequences"][seq] = dict(frames=frames, detection_seconds=detection_seconds,
            gt_sha256=digest(gt_file), ignore_sha256=digest(ignore_file) if seq in IGNORE_SEQUENCES else None,
            cache_sha256=digest(cache_file))
        trackers = {name: build_tracker(name) for name in args.trackers}
        rows = {name: [] for name in trackers}
        predictions = {name: defaultdict(list) for name in trackers}
        seconds = dict.fromkeys(trackers, 0.0)
        for frame_id, (path, boxes) in enumerate(zip(paths, cached), 1):
            frame = cv2.imread(str(path))
            if frame is None:
                raise ValueError(f"Cannot decode {path}")
            for name, tracker in trackers.items():
                started = perf_counter()
                tracks = tracker.update(boxes, frame)
                seconds[name] += perf_counter() - started
                standard = list(track_rows(tracker, tracks, boxes, frame_id, 30, model.names, name))
                rows[name].extend(standard)
                predictions[name][frame_id].extend((row[2], *row[5:9]) for row in standard)
        for name in trackers:
            with (args.out / f"{seq}_{name}.csv").open("w", newline="", encoding="utf-8") as handle:
                csv.writer(handle).writerows([TRACK_FIELDS, *rows[name]])
            data = track_inputs(gt, predictions[name], ignores, frames)
            for metric, results in zip(metrics, raw[name]):
                results[seq] = metric.eval_sequence(data)
            timings[name, seq] = (frames, seconds[name], detection_seconds)
    report = []
    for name, series in raw.items():
        for seq in [*args.sequences, "COMBINED"]:
            hota, clear, identity = [
                metric.combine_sequences(results) if seq == "COMBINED" else results[seq]
                for metric, results in zip(metrics, series)]
            selected = args.sequences if seq == "COMBINED" else [seq]
            frames, tracker_time, detector_times = zip(*(timings[name, item] for item in selected))
            frame_count = sum(frames)
            report.append(dict(tracker=name, sequence=seq, frames=frame_count,
                HOTA=100 * float(hota["HOTA"].mean()), DetA=100 * float(hota["DetA"].mean()),
                AssA=100 * float(hota["AssA"].mean()), MOTA=100 * float(clear["MOTA"]),
                IDF1=100 * float(identity["IDF1"]), IDSW=int(clear["IDSW"]),
                tracker_seconds=sum(tracker_time), tracker_fps=frame_count / sum(tracker_time),
                compute_pipeline_fps=(frame_count / (sum(detector_times) + sum(tracker_time))
                                      if all(t is not None for t in detector_times) else None)))
    with (args.out / "metrics.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(report[0]))
        writer.writeheader()
        writer.writerows(report)
    combined = [row for row in report if row["sequence"] == "COMBINED"]
    figure, axes = plt.subplots(1, 3, figsize=(9, 3.5), layout="constrained")
    for ax, key in zip(axes, ("HOTA", "IDF1", "MOTA")):
        bars = ax.bar([row["tracker"] for row in combined], [row[key] for row in combined],
                      color=["#4c78a8", "#f58518", "#54a24b", "#b279a2"][:len(combined)])
        ax.set_title(key)
        ax.set_ylabel("%")
        ax.axhline(0, color="black", linewidth=0.7)
        ax.bar_label(bars, fmt="%.1f", padding=3)
        ax.margins(y=0.2)
    figure.suptitle("UAVDT benchmark | " + ", ".join(args.sequences))
    figure.savefig(args.out / "comparison.png", dpi=220)
    plt.close(figure)
    manifest["cache_source"] = str(args.cache_dir) if args.cache_dir else None
    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", required=True, type=Path)
    parser.add_argument("--model", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--sequences", nargs="+", default=["M0801", "M1401"])
    parser.add_argument("--trackers", nargs="+", choices=[*TRACKERS, EXPERIMENTAL_TRACKER], default=list(TRACKERS))
    parser.add_argument("--cache-dir", type=Path)
    args = parser.parse_args()
    if len(set(args.sequences)) != len(args.sequences) or len(set(args.trackers)) != len(args.trackers):
        parser.error("Sequence and tracker lists must not contain duplicates")
    compare(args)


