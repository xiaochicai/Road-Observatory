"""Common per-frame detection and tracking operations for the CLI and Web app."""
from pathlib import Path
from types import SimpleNamespace

import ultralytics
from ultralytics.engine.results import Boxes
from ultralytics.trackers.byte_tracker import BYTETracker
from ultralytics.trackers.oc_sort import OCSORT
from ultralytics.trackers.track_tracker import TRACKTRACK
from ultralytics.utils import YAML


DETECTOR_DEFAULTS = {"imgsz": 960, "conf": 0.1, "iou": 0.7}
TRACKERS = {"bytetrack": BYTETracker, "ocsort": OCSORT, "tracktrack": TRACKTRACK}


def detect(model, source, class_ids, device, *, imgsz=DETECTOR_DEFAULTS["imgsz"]):
    settings = {**DETECTOR_DEFAULTS, "imgsz": imgsz}
    result = model.predict(source, **settings, classes=class_ids, device=device, verbose=False)[0]
    return result.boxes.data.cpu().numpy()


class Tracker:
    def __init__(self, name, overrides=None):
        config_path = Path(ultralytics.__file__).parent / "cfg" / "trackers" / f"{name}.yaml"
        implementation = TRACKERS[name]
        self.config = {**YAML.load(str(config_path)), **(overrides or {})}
        self.backend = implementation(SimpleNamespace(**self.config))

    def update(self, detections, frame):
        return self.backend.update(Boxes(detections, frame.shape[:2]), frame)

    def reset(self):
        self.backend.reset()

TRACK_FIELDS = (
    "frame_id", "timestamp_sec", "track_id", "class_id", "class_name",
    "bbox_x1", "bbox_y1", "bbox_x2", "bbox_y2", "confidence", "tracker_name",
)


def track_rows(tracker, tracks, detections, frame_id, fps, names, tracker_name):
    """Use one-based frames, zero-based nominal time, and pixel XYXY boxes."""
    backend = tracker.backend
    observed_ids = {
        track.track_id for track in backend.tracked_stracks
        if track.end_frame == backend.frame_id
    }
    for x1, y1, x2, y2, track_id, _, category, detection_index in tracks:
        track_id, category, detection_index = map(int, (track_id, category, detection_index))
        confidence = None
        if track_id in observed_ids and 0 <= detection_index < len(detections):
            confidence = float(detections[detection_index, 4])
        yield (frame_id, (frame_id - 1) / fps, track_id, category, names[category],
               float(x1), float(y1), float(x2), float(y2), confidence, tracker_name)
