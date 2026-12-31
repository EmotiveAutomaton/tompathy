"""Targeted deterministic tests. No inference, corpus reads or state changes."""
import importlib
import itertools
import sys
import unittest
from unittest.mock import patch
import types

import r49_tree as tree


def evidence():
    rows={u:dict(unit=u,status="withheld",p=None,reason="fixture",receipt=str(j)*64)
          for j,u in enumerate(tree.MEMBERS)}
    a,s,c,p,t=rows.values()
    a.update(track1=True,stage0=False,pairBank=False,miniWin=False,frozenWin=False,eligibleDisputes=300)
    s.update(supportCalibration=True,sparseCalibration=True,temporalBank=True,supportWin=False,speechQualified=True)
    c.update(mixture=False,roomInputs=True,roomWin=False,clarification=True,clarifyWin=False,eligibleDisputes=300)
    p.update(pressure=False,eligibleDisputes=600)
    t.update(projectionSafe=True,transferWin=False,diaries=False)
    return rows


class Gates(unittest.TestCase):
    def test_fixed_holm(self):
        result=tree.holm(dict(zip(tree.MEMBERS,[.01,None,.0125,.02,.019])))
        self.assertIsNone(result[tree.MEMBERS[1]])
        for actual,expected in zip(list(result.values())[:4],[.05,.05,.057,.057],strict=True):
            self.assertAlmostEqual(actual,expected,places=14)
        with self.assertRaises(ValueError):
            tree.holm({"a":.05})

    def test_non_short_circuit(self):
        for mini,room,clarify,pressure,positive in itertools.product([True,False],repeat=5):
            rows=evidence()
            a,s,c,p,t=rows.values()
            a.update(stage0=mini,pairBank=mini,frozenWin=positive)
            c.update(mixture=room,clarification=clarify)
            p.update(pressure=pressure)
            result=tree.decisions(rows,tree.seal(rows))
            self.assertEqual(len(result),7)
            def arm(k,name):
                return result["TP291-limb-"+k]["arms"][name]
            self.assertEqual(arm("G1A","writer"),"scale" if positive else "diagnose")
            self.assertEqual(arm("G1B","adapters")!="hold",mini)
            self.assertEqual(arm("G2A","rooms")!="hold",room)
            self.assertEqual(arm("G2A","blindspot")!="hold",clarify)
            self.assertEqual(arm("G2B","orders")!="hold",pressure or clarify)
            self.assertEqual(arm("W1","spans"),"smooth-rival")
            self.assertEqual(arm("W2","portability"),"domain-boundaries")
            self.assertEqual(arm("B1","replay"),"sealed-results")

    def test_partial_or_changed_seal(self):
        a=evidence()
        sealed=tree.seal(a)
        a[tree.MEMBERS[0]]["receipt"]="7"*64
        with self.assertRaises(ValueError):
            tree.decisions(a,sealed)
        with self.assertRaises(ValueError):
            tree.seal(dict(list(a.items())[:-1]))

    def test_simulator(self):
        with patch.dict(sys.modules,{k:types.ModuleType(k) for k in ("word_table_lane","r49_integrity")}):
            sys.modules["r49_integrity"].readpair=None
            q=importlib.import_module("r49_ask")
            def decode(s):
                return q.selected(dict(answer=s,tokens=4,reason="stop"),["capacity"," ","hours"])
            self.assertEqual(decode("[2,0]"),[0,2])
            self.assertEqual(decode("[]"),[])
            for bad in ("[1]","[0,0]","[3]","[-1]","[true]","0","[2.0]","error"):
                self.assertIsNone(decode(bad))
            stat=dict(incomplete=40,correct=34,leaks=0,complete=20,interruptions=0,invalidSimulator=0,negative=60)
            self.assertTrue(q.admissible(stat))
            for change in (dict(invalidSimulator=1),dict(correct=33),dict(interruptions=1),dict(leaks=1)):
                self.assertFalse(q.admissible({**stat,**change}))


if __name__=="__main__":
    unittest.main()
