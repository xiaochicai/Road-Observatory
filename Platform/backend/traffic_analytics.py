"""Traffic measurements from ordered image-space track observations."""
from collections import Counter
from dataclasses import dataclass
from math import ceil, hypot, isfinite


@dataclass(frozen=True)
class CountingLine:
    x1: float
    y1: float
    x2: float
    y2: float

    def __post_init__(self):
        if (not all(isfinite(v) and 0 <= v <= 1 for v in vars(self).values())
                or (self.x1, self.y1) == (self.x2, self.y2)):
            raise ValueError("Counting line must have distinct normalized endpoints")

    def pixels(self, width, height):
        return self.x1 * (width - 1), self.y1 * (height - 1), self.x2 * (width - 1), self.y2 * (height - 1)


class TrafficAnalytics:
    def __init__(self, line, width, height, *, deadband_px=4, max_gap_sec=0.5, window_sec=10):
        self.segment = line.pixels(width, height)
        self.deadband = deadband_px
        self.max_gap = max_gap_sec
        self.window = window_sec
        self.tracks = {}
        self.events = []
        self.counted = set()

    def observe(self, track_id, timestamp, category, x, y):
        """Observe a box center. Events use the first confirmed crossing per ID/direction."""
        stats = self.tracks.get(track_id)
        if stats is None:
            stats = self.tracks[track_id] = dict(start=timestamp, end=timestamp, stable=None, points=0)
        if timestamp - stats["end"] > self.max_gap:
            stats["stable"] = None
        stats["end"] = timestamp
        stats["points"] += 1

        x1, y1, x2, y2 = self.segment
        dx, dy = x2 - x1, y2 - y1
        length = hypot(dx, dy)
        distance = (dx * (y - y1) - dy * (x - x1)) / length
        if abs(distance) <= self.deadband:
            return
        previous = stats["stable"]
        stats["stable"] = (timestamp, x, y, distance)
        if previous is None:
            return
        before, px, py, old_distance = previous
        if distance * old_distance >= 0 or timestamp - before > self.max_gap:
            return
        fraction = old_distance / (old_distance - distance)
        ix, iy = px + fraction * (x - px), py + fraction * (y - py)
        along = ((ix - x1) * dx + (iy - y1) * dy) / length**2
        if not 0 <= along <= 1:
            return
        direction = "negative_to_positive" if distance > 0 else "positive_to_negative"
        key = track_id, direction
        if key not in self.counted:
            self.counted.add(key)
            self.events.append(dict(track_id=track_id, timestamp_sec=before + fraction * (timestamp - before),
                                    direction=direction, class_name=category, x_px=ix, y_px=iy))

    def report(self, duration):
        directions = ("negative_to_positive", "positive_to_negative")
        bins = Counter((int(event["timestamp_sec"] / self.window), event["direction"]) for event in self.events)
        flow = []
        for i in range(ceil(duration / self.window)):
            start, end = i * self.window, min(duration, (i + 1) * self.window)
            counts = {direction: bins[i, direction] for direction in directions}
            flow.append(dict(start_sec=start, end_sec=end, counts=counts,
                             vehicles_per_min={direction: count * 60 / (end - start)
                                               for direction, count in counts.items()}))
        return dict(line_pixels=self.segment, deadband_px=self.deadband, max_gap_sec=self.max_gap,
                    window_sec=self.window, crossing_count=len(self.events),
                    by_direction={direction: sum(row["counts"][direction] for row in flow) for direction in directions},
                    by_class=dict(Counter(event["class_name"] for event in self.events)),
                    flow=flow, events=sorted(self.events, key=lambda event: event["timestamp_sec"]))

    def trajectory_metadata(self):
        for track_id, stats in self.tracks.items():
            start, end = stats["start"], stats["end"]
            yield track_id, start, end, end - start, stats["points"]

def analyze_csv(source, destination, line, width, height, duration):
    """Export box-center points, trajectory lifetimes, and directional flow."""
    import csv
    import json

    analytics = TrafficAnalytics(line, width, height)
    with source.open(newline="", encoding="utf-8") as handle, \
            (destination / "trajectory_points.csv").open("w", newline="", encoding="utf-8") as points:
        writer = csv.writer(points)
        writer.writerow(("frame_id", "timestamp_sec", "track_id", "class_name", "x_px", "y_px"))
        for row in csv.DictReader(handle):
            x = (float(row["bbox_x1"]) + float(row["bbox_x2"])) / 2
            y = (float(row["bbox_y1"]) + float(row["bbox_y2"])) / 2
            track_id, timestamp = int(row["track_id"]), float(row["timestamp_sec"])
            analytics.observe(track_id, timestamp, row["class_name"], x, y)
            writer.writerow((row["frame_id"], timestamp, track_id, row["class_name"], x, y))
    with (destination / "trajectory_summary.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(("track_id", "start_sec", "end_sec", "duration_sec", "observations"))
        writer.writerows(analytics.trajectory_metadata())
    report = analytics.report(duration)
    report["line_normalized"] = vars(line)
    report["limitation_key"] = "traffic.image_space"
    (destination / "traffic.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return {key: value for key, value in report.items() if key != "events"}
