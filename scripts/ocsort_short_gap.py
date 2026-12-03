"""Opt-in OC-SORT recovery for short localization gaps."""
import numpy as np
from ultralytics.trackers.basetrack import TrackState
from ultralytics.trackers.oc_sort import OCSORT


RECOVERY_DEFAULTS = dict(max_recovery_gap=4, max_center_distance=0.65, max_size_ratio=1.6)


def unique_close_pairs(previous, candidates, old_classes, new_classes, distance, size_ratio):
    """Match only pairs with no competing eligible detection or lost track."""
    old_sizes = previous[:, 2:] - previous[:, :2]
    new_sizes = candidates[:, 2:] - candidates[:, :2]
    separation = (previous[:, None, :2] + previous[:, None, 2:]
                  - candidates[None, :, :2] - candidates[None, :, 2:]) / 2
    normalized = np.linalg.norm(separation, axis=2) / np.maximum(np.linalg.norm(old_sizes, axis=1)[:, None], 1e-6)
    ratios = new_sizes[None, :, :] / np.maximum(old_sizes[:, None, :], 1e-6)
    eligible = ((old_classes[:, None] == new_classes[None, :]) &
                (normalized <= distance) &
                ((ratios >= 1 / size_ratio) & (ratios <= size_ratio)).all(axis=2))
    return np.argwhere(eligible & (eligible.sum(axis=1)[:, None] == 1) &
                       (eligible.sum(axis=0)[None, :] == 1))


class ShortGapOCSORT(OCSORT):
    def _post_first_association(self, pool, detections, unmatched_tracks, unmatched_detections, activated, refind):
        remaining_tracks, remaining_detections = super()._post_first_association(
            pool, detections, unmatched_tracks, unmatched_detections, activated, refind)
        short_lost = [i for i in remaining_tracks
                      if pool[i].state == TrackState.Lost
                      and 1 < self.frame_id - pool[i].end_frame <= self.args.max_recovery_gap]
        if not short_lost or len(remaining_detections) == 0:
            return remaining_tracks, remaining_detections

        old = [pool[i] for i in short_lost]
        new = [detections[i] for i in remaining_detections]
        pairs = unique_close_pairs(
            np.asarray([track.last_observation for track in old]),
            np.asarray([det.xyxy for det in new]),
            np.asarray([track.cls for track in old]),
            np.asarray([det.cls for det in new]), self.args.max_center_distance, self.args.max_size_ratio)
        matched_tracks, matched_detections = set(), set()
        for i, j in pairs:
            track, detection = old[i], new[j]
            track.apply_oru(detection.xyxy, self.frame_id)
            track.re_activate(detection, self.frame_id)
            refind.append(track)
            matched_tracks.add(short_lost[i])
            matched_detections.add(remaining_detections[j])
        return ([i for i in remaining_tracks if i not in matched_tracks],
                [i for i in remaining_detections if i not in matched_detections])

