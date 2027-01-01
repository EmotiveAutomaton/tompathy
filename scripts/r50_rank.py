"""Finite-reference control on frozen synthetic banks, before empirical scoring."""
from pathlib import Path
import hashlib

import numpy as np
from scipy.special import softmax

from cones.support import rivals, scores
from r50_support import control
from r50_discovery import world
import word_table_lane as lane

MODES = ("full", "smooth4", "chord")


def both(train, test, rng):
    h, mu, factors = rivals(train)
    observed = scores(test[None])[0]
    old, new = [], []
    for factor in factors:
        ref = rng.standard_normal((39, len(test), len(mu))) @ factor
        dist = np.sort(scores(softmax((ref + mu) @ h, axis=-1)), axis=0)
        old.append(observed - dist[-2])
        new.append(observed - dist[-1])
    return np.array(old), np.array(new)


def replay(root, check, plan):
    block = Path(__file__).resolve().parent.parent
    pub = Path("docs/exchange/r50/jan01a")
    assert lane.pin(pub/"SEARCH_CONTROL.json") == plan["selection"]
    assert lane.pin(pub/"RANK_CONTROL.md") == plan["rank"]
    record = lane.read(pub/"SEARCH_CONTROL.json")["result"]
    src = root/"controls"
    out = src/"TP292-rank"
    out.mkdir(exist_ok=True)
    a, b, c = (hashlib.sha256() for _ in range(3))
    counts = {name: {str(k): dict.fromkeys(MODES,0) for k in (10,13)}
              for name in ("known","learned")}
    for i in range(200):
        check()
        file = src/"TP292-cal"/f"{i:03}.json"
        a.update(bytes.fromhex(lane.pin(file)))
        given = lane.read(file)["row"]
        for k in (10,13):
            for mode in MODES:
                name = f"{i:03}-{k}-{mode}.json"
                f = src/"TP292-learned"/name
                b.update(bytes.fromhex(lane.pin(f)))
                fitted = lane.read(f)["result"]
                path = out/name
                if not path.exists():
                    data = {}
                    for arm,previous in (("known", given[str(k)][mode]), ("learned", fitted)):
                        def assess(train, test, rng):
                            old, new = both(train, test, rng)
                            assert np.allclose(old,previous["gaps"],atol=1e-12,rtol=0)
                            assert bool(old.min()>0) == previous["hit"]
                            assert (new <= old).all()
                            data[arm] = dict(hit=bool(new.min()>0), margins=new.tolist())
                            return bool(old.min()>0),old
                        if arm=="known":
                            control(i,k,mode,assess=assess)
                        else:
                            pair = fitted["selected"],fitted["operator"]
                            v = world(i,k,mode,check,retain={pair},assess=assess)
                            assert abs(v["skill"]-fitted["skill"]) < 1e-12
                    assert len(data)==2
                    lane.write(path,dict(i=i,k=k,mode=mode,plan=lane.pin(block/"plan.json"),data=data))
                saved = lane.read(path)
                assert (saved["i"],saved["k"],saved["mode"]) == (i,k,mode)
                assert saved["plan"] == lane.pin(block/"plan.json")
                c.update(bytes.fromhex(lane.pin(path)))
                for arm in counts:
                    counts[arm][str(k)][mode] += int(saved["data"][arm]["hit"])
        lane.write(block/"progress.json",dict(unit="TP292-cal",step="rank",done=i+1,total=200))
    assert a.hexdigest()==record["original"]["chain"] and b.hexdigest()==record["chain"]
    passed = all(x["chord"]>=185 and max(x["full"],x["smooth4"])<=10
                 and x["full"]+x["smooth4"]<=18 for table in counts.values() for x in table.values())
    return dict(passed=passed,counts=counts,replicated=2400,chain=c.hexdigest(),
                inputKnown=a.hexdigest(),inputLearned=b.hexdigest(),reference=39,rank=1)
