import unittest
import numpy as np
from run_detection_oracle import make_inputs


class InputTests(unittest.TestCase):
    def setUp(self):
        self.det=np.array([[1,0,9,10,.15,7],[40,40,50,50,.8,2]],dtype=np.float32)
        self.gt=np.array([[0,0,10,10],[20,20,30,30]],dtype=np.float32)

    def test_geometry_preserves_missing_and_unbound(self):
        x,p=make_inputs(self.det,self.gt,'geometry')
        self.assertEqual(p,{0:0})
        np.testing.assert_array_equal(x[0,:4],self.gt[0])
        np.testing.assert_array_equal(x[:,4:],self.det[:,4:])
        np.testing.assert_array_equal(x[1],self.det[1])
        self.assertEqual(len(x),2)
        np.testing.assert_array_equal(self.det[0,:4],[1,0,9,10])

    def test_confidence_control_does_not_add_boxes(self):
        x,_=make_inputs(self.det,self.gt,'geometry_confidence')
        self.assertEqual(len(x),2)
        self.assertAlmostEqual(float(x[0,4]),.99,places=5)
        np.testing.assert_array_equal(x[1],self.det[1])

    def test_completeness_preserves_original_scores_and_extras(self):
        x,_=make_inputs(self.det,self.gt,'geometry_complete')
        self.assertEqual(len(x),3)
        np.testing.assert_array_equal(x[:2,4:],self.det[:,4:])
        np.testing.assert_array_equal(x[2,:4],self.gt[1])

    def test_ideal_has_no_identity_column(self):
        x,_=make_inputs(self.det,self.gt,'ideal_gt')
        self.assertEqual(x.shape,(2,6))
        np.testing.assert_array_equal(x[:,:4],self.gt)

    def test_no_gt_not_interpolated(self):
        x,_=make_inputs(self.det,[],'ideal_gt')
        self.assertEqual(x.shape,(0,6))
        x,_=make_inputs(self.det,[],'geometry')
        np.testing.assert_array_equal(x,self.det)


if __name__=='__main__': unittest.main()
