"""Constructed controls only. No real recordings or participant metadata."""
import json
import unittest

import numpy as np
from r49_partner import cues, draw, score, spans, split, strangers
from r49_waveproof import check_shapes


class Controls(unittest.TestCase):
    def test_bank(self):
        n = 128331
        s = np.zeros(65, dtype="i2")
        s[:64] = np.diff(np.r_[0, np.bincount((np.arange(399)*320+200)//2000, minlength=64).cumsum()])
        record=dict(signature=np.array("sig"),samples=np.array(n),tail=np.array(331),
                    support=s,states=np.zeros((65,13,768)),acoustic=np.zeros((32,26)))
        self.assertEqual(check_shapes(record,n,"sig"),32)
        s[0] -= 1
        s[1] += 1
        with self.assertRaises(AssertionError):
            check_shapes(record,n,"sig")
        s[0] += 1
        s[1] -= 1
        s[-1] = 1
        with self.assertRaises(AssertionError):
            check_shapes(record,n,"sig")

    def test_timing(self):
        raw = b"\n".join(json.dumps({"start":0.03,"end":end,"transcript":"okay"}).encode()
                          for end in (.18,.51,1.02,1.6,4.8))
        levels = np.repeat(np.arange(24.)[:, None], 26, axis=1)
        other = [(1.,1.2),(3.,4.)]
        got = list(spans(raw,other,levels))
        self.assertEqual([a for a,_ in got], ["short","used","overlap","used","censored"])
        self.assertEqual(got[1][1][1:3], (1,2))
        self.assertEqual(got[1][1][-1], 1)
        self.assertEqual(got[3][1][-1], 0)
        levels[2:] += 500
        changed = list(spans(raw,other,levels))
        np.testing.assert_array_equal(got[1][1][-2], changed[1][1][-2])

    def test_yokes(self):
        rng = np.random.default_rng(49)
        groups = np.repeat(np.arange(27),np.arange(1,28))
        folds = split(groups)
        seconds = rng.integers(1,5,len(groups))
        for i in range(20):
            donor = strangers(groups,folds,seconds,rng)
            self.assertTrue(np.all(groups[donor] != groups))
            np.testing.assert_array_equal(folds[donor],folds)
            self.assertEqual(len(set(zip(groups,groups[donor]))),27)
        with self.assertRaises(ValueError):
            split(np.arange(9))

    def test_reproducibility(self):
        rng = np.random.default_rng(2)
        groups = np.repeat(np.arange(27),12)
        folds = split(groups)
        seconds = rng.random(len(groups))
        x = np.stack([cues(d,"word?") for d in seconds])
        y = rng.integers(0,2,size=len(groups))
        v = rng.standard_normal((len(groups),44))
        def check():
            pass
        baseline = score(x,y,groups,folds,check)
        args = (1,x,v,y,groups,folds,seconds,baseline,check)
        a,b = draw(*args),draw(*args)
        for key in a:
            np.testing.assert_array_equal(a[key],b[key])
        self.assertTrue(np.isfinite(a["gain"]).all())
        self.assertEqual(a["gain"].shape, (27,))
        alt = y.copy()
        alt[folds==0] = 1-alt[folds==0]
        scores = score(x,alt,groups,folds,check)
        np.testing.assert_allclose(np.exp(baseline[folds==0])+np.exp(scores[folds==0]),1.,rtol=1e-12)


if __name__ == "__main__":
    unittest.main()
