import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend.traffic_analytics import CountingLine, TrafficAnalytics

def run(points):
    analytics = TrafficAnalytics(CountingLine(.2, .5, .8, .5), 101, 101)
    for timestamp, x, y in points:
        analytics.observe(1, timestamp, "car", x, y)
    return analytics.report(12)

both = [(0, 50, 40), (.1, 50, 51), (.2, 50, 60), (.3, 50, 40), (.4, 50, 60), (.5, 50, 40)]
report = run(both)
assert report["crossing_count"] == 2 and set(report["by_direction"].values()) == {1}
assert report["flow"][0]["vehicles_per_min"] == dict.fromkeys(report["by_direction"], 6)
assert sum(report["flow"][1]["counts"].values()) == 0
assert run([(0, 50, 40), (.1, 50, 52), (.2, 50, 49), (.3, 50, 53)])["crossing_count"] == 0
assert run([(0, 95, 40), (.1, 95, 60)])["crossing_count"] == 0
assert run([(0, 50, 40), (1, 50, 60)])["crossing_count"] == 0
assert run([(0, 50, 45), (.1, 50, 55)])["events"][0]["timestamp_sec"] == .05
print("PASS: bidirectional, repeat suppression, jitter, finite endpoint, gap, event timing and flow")

