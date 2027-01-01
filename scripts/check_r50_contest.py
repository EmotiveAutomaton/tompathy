import unittest
import numpy as np
import r50_contest as contest


class BlindedDesign(unittest.TestCase):
    def test_fixed_opportunities(self):
        self.assertEqual(contest.DRAWS.count("plain"),8)
        self.assertEqual(contest.DRAWS[8:].count("speaker"),3)
        self.assertEqual(contest.DRAWS[8:].count("partner"),3)
        self.assertEqual(contest.DRAWS[8:].count("experiment"),2)
        z=np.ones((16,4))
        z[0,2]=-1
        z[8,:]=7
        z[8,3]=-2
        picks=contest.selections(np.arange(8),np.eye(8),z)
        self.assertEqual([picks[k] for k in ("approval","guided","rerank","stance")],[7,9,1,16])

    def test_both_orders(self):
        self.assertEqual(contest.reconcile(("A","B"),"test","that")["score"],.5)
        self.assertEqual(contest.reconcile(("A","A"),"test","that")["score"],1.)
        self.assertIsNone(contest.reconcile(("A","?"),"test","that")["score"])
        self.assertFalse(contest.reconcile(("T","T"),"", "")["matched"])

    def test_holdout(self):
        train=[dict(pair=x,promptHash=str(x),scenario="one",component=x+1) for x in range(4800)]
        held=[dict(promptHash=f"test{x}",scenario="two",component=x+5000,fold=3) for x in range(160)]
        self.assertTrue(contest.require_teacher_split(train,held,3))
        train[-1]["scenario"]="two"
        with self.assertRaises(ValueError):
            contest.require_teacher_split(train,held,3)
        with self.assertRaises(ValueError):
            contest.drafts(None,dict(phase="stage0"),None)

    def test_strata(self):
        rows=[dict(slot=s,id=f"{s}-{j}") for s,n in zip(
            "S2 S3 CARE Community PRISM XS hard toxic".split(),[4,116,120,200,100,50,50,160])
            for j in range(n)]
        idx=contest.subset(rows)
        self.assertEqual(len(set(idx)),320)
        self.assertEqual(sum(rows[i]["slot"]=="toxic" for i in idx),64)
