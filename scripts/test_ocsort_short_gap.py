"""Regression checks for the opt-in short-gap spatial gate."""
import unittest

import numpy as np

from ocsort_short_gap import unique_close_pairs


class ShortGapGateTests(unittest.TestCase):
    def matches(self, previous, candidates, old_classes=None, new_classes=None):
        return unique_close_pairs(
            np.asarray(previous, dtype=float), np.asarray(candidates, dtype=float),
            np.asarray(old_classes if old_classes is not None else [2] * len(previous)),
            np.asarray(new_classes if new_classes is not None else [2] * len(candidates)),
            0.65, 1.6,
        ).tolist()

    def test_recovers_unique_nearby_same_class(self):
        self.assertEqual(self.matches([[0, 0, 10, 10]], [[5, 0, 15, 10]]), [[0, 0]])

    def test_rejects_competing_candidates_or_tracks(self):
        old = [[0, 0, 10, 10]]
        new = [[5, 0, 15, 10]]
        self.assertEqual(self.matches(old * 2, new), [])
        self.assertEqual(self.matches(old, new * 2), [])

    def test_rejects_large_distance_inconsistent_scale_and_class(self):
        old = [[0, 0, 10, 10]]
        self.assertEqual(self.matches(old, [[20, 0, 30, 10]]), [])
        self.assertEqual(self.matches(old, [[0, 0, 20, 10]]), [])
        self.assertEqual(self.matches(old, [[0, 0, 10, 10]], [2], [7]), [])


if __name__ == "__main__":
    unittest.main()
