import unittest
import numpy as np
import pandas as pd
from experiments.transfer import datasets, score, rank, pair_stats, METHODS

class TransferTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.cases=list(datasets())

    def test_three_sources(self):
        self.assertEqual([len(x[1]) for x in self.cases],[3,17,11])
        self.assertEqual(len({x[2]['doi'] for x in self.cases}),3)

    def test_normalization_finite(self):
        for _,frame,_ in self.cases:
            x=frame[['impact','likelihood','vulnerability']].to_numpy()
            self.assertTrue(np.isfinite(x).all())
            self.assertTrue(((x>=0)&(x<=1)).all())

    def test_all_methods(self):
        for _,frame,_ in self.cases:
            for m in METHODS:
                v=score(frame,m)
                self.assertEqual(len(v),len(frame))
                self.assertTrue(np.isfinite(v).all())

    def test_reduced_saw_equals_mono(self):
        for _,frame,_ in self.cases:
            np.testing.assert_allclose(score(frame,'SAW_reduced'),score(frame,'MADM-Mono_reduced'))

    def test_reference_formulas(self):
        _,nadifi,_=self.cases[1]
        np.testing.assert_array_equal(rank(score(nadifi,'Traditional')),rank(nadifi.reference_risk))
        _,huda,_=self.cases[2]
        np.testing.assert_array_equal(rank(score(huda,'MADM-Mono_reduced')),rank(huda.reference_risk))

    def test_monotonicity(self):
        x=pd.DataFrame({'impact':[.8]*21,'likelihood':[.6]*21,'vulnerability':np.linspace(0,1,21)})
        self.assertTrue((np.diff(score(x,'MADM-Mono_reduced'))>=0).all())
        self.assertTrue((np.diff(score(x,'WP_reduced'))<0).all())

    def test_ties(self):
        stats=pair_stats([1,1,2],[2,2,1])
        self.assertEqual(stats['tied_reference'],1)
        self.assertEqual(stats['discordant'],2)

    def test_bad_inputs(self):
        with self.assertRaises(ValueError):
            score(pd.DataFrame({'impact':[1.2],'likelihood':[.6],'vulnerability':[.5]}),'Traditional')
        with self.assertRaises(ValueError):
            score(self.cases[0][1],'WP_reduced',1)
