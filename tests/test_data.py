import unittest,json
from pathlib import Path
from experiments.prepare_oscal import prepare
from experiments.validate_external import validate
from experiments.run_all import ROOT
class Data(unittest.TestCase):
    def test_oscal(self):
        m=prepare()
        self.assertEqual(m['controls'],1196)
        self.assertEqual(m['duplicates'],0)
    def test_empty_external_blocked(self):
        for p in (ROOT/'data/external').glob('*.csv'):
            self.assertTrue(validate(p))
