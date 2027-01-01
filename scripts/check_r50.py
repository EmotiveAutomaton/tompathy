"""Synthetic controls only, no accelerator, outcome or service calls."""
import ast
import json
from pathlib import Path
import unittest

import r50_pilot as pilot
from r50_disclosure import disclosure, partition

class Pilot(unittest.TestCase):
    def test_packets(self):
        inv=json.loads(Path('docs/exchange/r50/jan01a/UNITS.json').read_bytes())
        self.assertEqual(len(set(inv["units"])),53)
        self.assertEqual(inv["family"],[f"TP{i}-test" for i in range(292,297)])
        tree=ast.parse(Path("scripts/r50_spark.py").read_bytes())
        queues=ast.literal_eval(next(n.value for n in tree.body if isinstance(n,ast.Assign)))
        eligible=set(inv["stage0"])|{"TP295-ext-clickers"}
        for lane,jobs in queues.values():
            self.assertLessEqual(set(jobs),eligible)
            self.assertEqual(len(jobs),len(set(jobs)))
        self.assertEqual(queues["pilot"][0],"gpu")

    def test_uniform_step(self):
        self.assertEqual(len(set(pilot.pilot())),30)
        r={"stats":{k:dict(n=30,caps=0) for k in pilot.ARMS}}
        self.assertFalse(pilot.step(r))
        r["stats"]["partner"]["caps"]=1
        self.assertTrue(pilot.step(r))
        self.assertFalse(pilot.cap(dict(tokens=1050,reason="eos"),1536))
        self.assertTrue(pilot.cap(dict(tokens=1024,reason="length")))

    def test_slot_order(self):
        def pick(_,s,p,budget,fmt):
            self.assertEqual(budget,1024)
            return dict(reason="stop",tokens=1,answer=json.dumps("A" if json.loads(p)["A"]=="good" else "B"))
        self.assertEqual(pilot.mirrored(pick,"key","p","good","rival"),("A","A"))

    def test_single(self):
        for i in range(40):
            a,b=pilot.trajectories(i)
            self.assertEqual(len(a),4)
            self.assertEqual(a[:-1],b[:-1])
            self.assertNotEqual(a[-1],b[-1])
        values=dict(reason="stop",tokens=1,answer="[1,0,1,0,1]")
        self.assertEqual(sum(pilot.bits(values)),3)
        self.assertIsNone(pilot.bits(dict(values,answer="[true,0,1,0,1]")))

    def test_groups(self):
        self.assertEqual(partition(["a","b","c"],[1,1,2]),[["a","b"],["c"]])
        with self.assertRaises(ValueError):
            partition(["x"],[])
        for text in ("[0,0]","[1]","[true]","broken"):
            self.assertIsNone(disclosure(dict(tokens=1,reason="stop",answer=text),1))
