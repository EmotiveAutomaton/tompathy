"""Small constructed checks. No study text, labels or model calls."""
import unittest

import numpy as np
from w39_week42_r44_builds import balance
from w39_week42_r44_chronology import difference, halves
from w39_week42_r44_gate import evaluate
from w39_week42_r44_gpu import event, clarity, first_request
from w39_week42_r44_inputs import eligible_pairs, quartiles, shares
from w39_week42_r44_inventory import kappa


class DecemberChecks(unittest.TestCase):
    def test_protocol(self):
        self.assertEqual(event("OTHER YES NO")["cause"], "OTHER")
        self.assertIsNone(event("OTHER YES NO because"))
        self.assertIsNone(clarity("UNCLEAR."))
        q = "First\n\nsecond"
        text = "ASKER:\n"+q+"\nANSWER:\nreply"
        self.assertEqual(first_request(dict(a=text,b=text,prompt=q)),q)

    def test_missing_and_threshold(self):
        positive = event("OTHER UNCLEAR YES")
        negative = event("SELF NO NO")
        rows = [positive]*30+[negative]*30+[None,event("UNCLEAR YES UNCLEAR")]
        y = np.array([[4,1,5]]*30 + [[3,5,1]]*32)
        a = evaluate(rows, y)
        self.assertTrue(a["passed"])
        self.assertEqual(a["tables"]["OTHER"]["4"]["missing"], 2)
        self.assertEqual(a["tables"]["OTHER"]["4"]["kappa"], 1.)
        self.assertFalse(evaluate(rows[1:],y[1:])["passed"])
        self.assertFalse(evaluate(rows,6-y)["passed"])

    def test_constant_label(self):
        self.assertIsNone(kappa(["NOT"]*4,["NOT"]*4)["kappa"])

    def test_reliability(self):
        r=.4
        reliability=lambda n: n*r/(1+(n-1)*r)
        got=shares(np.sqrt(reliability(2)*reliability(3)), np.sqrt(.6*reliability(5)))
        np.testing.assert_allclose(got,[r,.6],atol=1e-9)

    def test_chronology(self):
        people=np.repeat([1,3],[5,4])
        dated=halves(people,np.array([0,1,0,1,0,0,1,0,1]))
        self.assertEqual(dated.tolist(), [0,0,1,1,1,0,0,1,1])
        gains=np.arange(20,dtype=float)
        d=difference((gains,gains),(gains,gains+.5),0)
        np.testing.assert_allclose(d["interval"],[.5,.5])

    def test_opposite_sides(self):
        finish=np.array([[0,1],[1,0],[0,1],[1,1]])
        include,won=eligible_pairs(finish,1-finish,np.array([1.,0.,np.nan,1.]),np.zeros((4,2,3)))
        self.assertEqual(include.tolist(),[True,True,False,False])
        self.assertEqual(won[include].sum(),2)

    def test_quarters(self):
        n=48
        a=quartiles(np.arange(n),np.ones(n),np.zeros((n,2,3)),np.ones((n,2)),np.tile([1,0],(n,1)),0)
        self.assertEqual([r["pairs"] for r in a["quarters"]],[12]*4)
        self.assertEqual(a["interval"],[0.,0.])

    def test_cell_drop(self):
        x=np.repeat([1,2],[4,2])
        weight,_,kept=balance(x,x,np.array([0,1,2,2,0,1]))
        np.testing.assert_allclose(weight,[1,1,.5,.5,0,0])
        np.testing.assert_allclose(kept,[.5,.5,1])
