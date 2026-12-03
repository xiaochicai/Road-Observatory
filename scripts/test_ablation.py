"""Small synthetic checks for the diagnostic definitions, not algorithm accuracy."""
import unittest
import numpy as np
from run_ablation import metrics, score_cohort


class DiagnosticTests(unittest.TestCase):
    def test_same_id_gap_is_not_id_change(self):
        g=np.array([[f,1] for f in range(1,8)])
        m=metrics(g,np.array([9,9,9,0,9,9,9]),np.ones(7,dtype=bool))
        self.assertEqual(m['bounded_output_gaps'],1)
        self.assertEqual(m['same_id_bounded_gaps'],1)
        self.assertEqual(m['stable_id_changes'],0)
        self.assertEqual(m['failed_adjacent_links'],2)

    def test_stable_change(self):
        g=np.array([[f,1] for f in range(1,8)])
        m=metrics(g,np.array([9,9,9,0,10,10,10]),np.ones(7,dtype=bool))
        self.assertEqual(m['stable_id_changes'],1)
        self.assertEqual(m['same_id_bounded_gaps'],0)

    def test_missing_output_not_success(self):
        g=np.array([[f,1] for f in range(1,8)])
        m=metrics(g,np.zeros(7,dtype=int),np.ones(7,dtype=bool))
        self.assertEqual(m['coverage'],0)
        self.assertEqual(m['unmatched_gt_boxes'],7)
        e=[{'event':1,'gt_id':1,'before':3,'after':5,'gap_frames':1}]
        r=score_cohort(g,np.zeros(7,dtype=int),e,'x')[0]
        self.assertNotEqual(r['status'],'retained_clean')

    def test_gt_gap_not_a_tracking_gap(self):
        g=np.array([[1,1],[2,1],[5,1],[6,1]])
        m=metrics(g,np.array([9,9,10,10]),np.ones(4,dtype=bool))
        self.assertEqual(m['bounded_output_gaps'],0)
        self.assertEqual(m['id_changes_all_runs'],0)

    def test_mixed_identity_guardrail(self):
        g=np.array([[f,1] for f in range(1,4)]+[[f,2] for f in range(4,7)])
        m=metrics(g,np.ones(6,dtype=int)*9,np.ones(6,dtype=bool))
        self.assertEqual(m['mixed_predicted_ids'],1)
        self.assertEqual(m['gt_frames_on_mixed_ids'],6)


if __name__=='__main__': unittest.main()
