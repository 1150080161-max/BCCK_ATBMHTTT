import unittest
from models.madm import score
class TestMADM(unittest.TestCase):
    def test_saw(self):
        self.assertAlmostEqual(score([1]*4,[1]*4,[10],1,1,"SAW")[-1],1)
    def test_wp(self):
        self.assertAlmostEqual(score([1]*4,[1]*4,[10],1,1,"WP")[-1],1)
    def test_missing(self):
        with self.assertRaises(ValueError): score([1]*4,[1]*4,[],1,1,"WP")
    def test_invalid(self):
        with self.assertRaises(ValueError): score([2]*4,[1]*4,[10],1,1,"SAW")
    def test_original_wp_decreases(self):
        a=lambda cv:score([1]*4,[1]*4,[cv],.2,.7,"WP")[-1]
        self.assertGreater(a(4),a(8))
    def test_mono_increases(self):
        a=lambda cv:score([1]*4,[1]*4,[cv],.2,.7,"MADM-Mono")[-1]
        self.assertLess(a(4),a(8))
    def test_mono_multi_cvss(self):
        a=lambda cv:score([1]*4,[1]*4,cv,.2,.7,"MADM-Mono")[-1]
        self.assertEqual(a([8]),a([4,8]))
        self.assertLess(a([4]),a([4,8]))
    def test_reproduce_medical_sensors(self):
        self.assertAlmostEqual(score([1,.5,1,.5],[.5,1,1,1],[8.8],.2,.7,"SAW")[-1],.04346496)
    def test_invalid_weight(self):
        with self.assertRaises(ValueError):score([1]*4,[1]*4,[10],1,1,"SAW",[.5]*4)
