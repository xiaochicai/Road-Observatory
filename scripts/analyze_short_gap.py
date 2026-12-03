"""Replay the M1306 development clip and compare the frozen diagnostic event cohort."""
import argparse
from collections import defaultdict
import csv
import json
import os
from pathlib import Path

os.environ.setdefault("YOLO_CONFIG_DIR", str(Path.cwd() / ".local" / "ultralytics"))
os.environ.setdefault("YOLO_OFFLINE", "1")

import cv2
import numpy as np
from analyze_failures import assign, xyxy
from run_ablation import metrics, score_cohort
from run_benchmark import build_tracker, digest


def write_rows(path, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--data-root", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    seq = "M1306"
    source = args.project_root / "results"
    cache_path = source / "demo/detections.npz"
    gt_path = args.data_root / "UAV-benchmark-MOTD_v1.0/GT" / f"{seq}_gt.txt"
    cohort_path = source / "ablation/fixed_detector_events.csv"
    with cohort_path.open(newline="") as handle:
        cohort = [{key: int(value) for key, value in row.items()} for row in csv.DictReader(handle)]
    with np.load(cache_path, allow_pickle=False) as cache:
        frame_count = len(cache.files)
        detections = [cache[f"frame_{i}"] for i in range(1, frame_count + 1)]
    gt = np.loadtxt(gt_path, delimiter=",", dtype=int)
    gt = gt[(gt[:, 0] >= 1) & (gt[:, 0] <= frame_count) & (gt[:, 6] == 1)]
    frame_dir = args.data_root / "UAV-benchmark-M" / seq
    size = cv2.imread(str(frame_dir / "img000001.jpg")).shape
    frame = np.empty(size, dtype=np.uint8)  # These two trackers use boxes and shape only.
    configs = {name: build_tracker(name) for name in ("ocsort", "ocsort_short_gap")}
    matched = {name: np.zeros(len(gt), dtype=int) for name in configs}
    high = np.zeros(len(gt), dtype=bool)
    evidence = []
    for frame_id, dets in enumerate(detections, 1):
        indices = np.flatnonzero(gt[:, 0] == frame_id)
        gt_boxes = xyxy(gt[indices, 2:6])
        all_pairs = assign(gt_boxes, dets[:, :4], .5)
        high_pairs = assign(gt_boxes, dets[dets[:, 4] >= .25, :4], .5)
        for index in high_pairs:
            high[indices[index]] = True
        for name, tracker in configs.items():
            tracks = tracker.update(dets, frame)
            boxes = tracks[:, :4] if len(tracks) else np.empty((0, 4))
            for gi, pi in assign(gt_boxes, boxes, .5).items():
                matched[name][indices[gi]] = int(tracks[pi][4])
        for local, index in enumerate(indices):
            identity = int(gt[index, 1])
            if ((identity == 4 and 30 <= frame_id <= 117) or (identity == 32 and 328 <= frame_id <= 337)):
                evidence.append(dict(frame=frame_id, gt_id=identity,
                    matched_detection=local in all_pairs, matched_high_detection=local in high_pairs,
                    ocsort=int(matched["ocsort"][index]),
                    ocsort_short_gap=int(matched["ocsort_short_gap"][index])))
    write_rows(args.out / "case_evidence.csv", evidence)
    write_rows(args.out / "fixed_events.csv", [
        event for name, ids in matched.items() for event in score_cohort(gt, ids, cohort, name)])
    summary = {name: metrics(gt, ids, high) for name, ids in matched.items()}
    (args.out / "development.json").write_text(json.dumps(dict(sequence=seq, frames=frame_count,
        hashes={str(p.name): digest(p) for p in (cache_path, gt_path, cohort_path)}, metrics=summary),
        indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
