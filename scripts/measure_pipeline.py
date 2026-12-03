"""Measure wall-clock inference from JPEG decode through tracking, for each tracker."""
import argparse
import csv
import os
from pathlib import Path
from time import perf_counter

os.environ.setdefault("YOLO_OFFLINE", "1")
os.environ.setdefault("YOLO_CONFIG_DIR", str(Path.cwd() / ".local" / "ultralytics"))

import cv2
import torch
from ultralytics import YOLO
from tracking_pipeline import TRACKERS, Tracker, detect


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frames-dir", required=True, type=Path)
    parser.add_argument("--model", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    paths = sorted(args.frames_dir.glob("img*.jpg"))
    if not paths:
        parser.error("No JPEG frames found")
    device = 0 if torch.cuda.is_available() else "cpu"
    model = YOLO(str(args.model))

    def decode(path):
        frame = cv2.imread(str(path))
        if frame is None:
            raise ValueError(f"Cannot decode {path}")
        return frame

    detect(model, decode(paths[0]), [2, 5, 7], device)
    results = []
    # Reverse order for the second trial to reduce sensitivity to run order.
    names = list(TRACKERS)
    for trial, order in enumerate((names, names[::-1]), 1):
        for name in order:
            tracker = Tracker(name)
            started = perf_counter()
            for path in paths:
                frame = decode(path)
                tracker.update(detect(model, frame, [2, 5, 7], device), frame)
            elapsed = perf_counter() - started
            results.append((args.frames_dir.name, name, trial, len(paths), elapsed, len(paths) / elapsed))
            print(name, trial, len(paths) / elapsed, flush=True)
    with args.out.open("x", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(("sequence", "tracker", "trial", "frames", "seconds", "decode_to_track_fps"))
        writer.writerows(results)


if __name__ == "__main__":
    main()
