import unittest
from experiments.run_all import load_paper
from models.comparison import compare, METHODS
class Comparison(unittest.TestCase):
    def test_count(self):
        self.assertEqual(len(compare(load_paper())),3*len(METHODS))
    def test_finite(self):
        import math
        self.assertTrue(all(math.isfinite(x['risk']) for x in compare(load_paper())))
    def test_all_methods(self):
        self.assertEqual({x['method'] for x in compare(load_paper())},set(METHODS))
