import argparse
import csv
import sys
from pathlib import Path

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend.traffic_analytics import CountingLine, analyze_csv

parser = argparse.ArgumentParser(description="Validate M1306 line crossings against UAVDT GT")
parser.add_argument("--data-root", type=Path, required=True)
parser.add_argument("--tracks-dir", type=Path, required=True)
parser.add_argument("--out", type=Path, required=True)
args = parser.parse_args()
dataset = args.data_root
sequence, frames, fps = "M1306", 90, 30
out = args.out
out.mkdir(parents=True, exist_ok=False)
source_image = dataset / "UAV-benchmark-M" / sequence / "img000001.jpg"
frame = cv2.imread(str(source_image))
height, width = frame.shape[:2]
line = CountingLine(.49, .31, .49, .50)
gt = out / "ground_truth_tracks.csv"
fields = ["frame_id", "timestamp_sec", "track_id", "class_name", "bbox_x1", "bbox_y1", "bbox_x2", "bbox_y2"]
gt_file = dataset / "UAV-benchmark-MOTD_v1.0/GT" / f"{sequence}_gt.txt"
with gt_file.open() as handle:
    marked = [tuple(map(int, row)) for row in csv.reader(handle) if row]
with gt.open("w", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(fields)
    for number, ident, x, y, w, h, mark, *_ in sorted(marked):
        if 1 <= number <= frames and mark == 1:
            writer.writerow((number, (number - 1) / fps, ident, "vehicle", x, y, x + w, y + h))
reports = {}
for name, path in {
    "ground_truth": gt,
    "bytetrack": args.tracks_dir / "bytetrack_tracks_standard.csv",
    "ocsort": args.tracks_dir / "ocsort_tracks_standard.csv",
}.items():
    dest = out / name
    dest.mkdir(exist_ok=True)
    reports[name] = analyze_csv(path, dest, line, width, height, frames / fps)
truth = reports["ground_truth"]["crossing_count"]
assert truth > 0
with (out / "counting_validation.csv").open("w", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(("tracker", "scope", "gt_count", "predicted_count", "absolute_error", "relative_error"))
    for name in ("bytetrack", "ocsort"):
        predicted = reports[name]
        for scope, gt_count, pred_count in [
            ("total", truth, predicted["crossing_count"]),
            *((direction, count, predicted["by_direction"][direction])
              for direction, count in reports["ground_truth"]["by_direction"].items()),
        ]:
            error = abs(gt_count - pred_count)
            writer.writerow((name, scope, gt_count, pred_count, error, error / gt_count if gt_count else ""))
x1,y1,x2,y2 = map(round, line.pixels(width,height))
cv2.arrowedLine(frame,(x1,y1),(x2,y2),(0,220,255),3,tipLength=.1)
assert cv2.imwrite(str(out / "counting_line.jpg"), frame)
print((out / "counting_validation.csv").read_text())
