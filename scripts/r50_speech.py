"""Workstation source checks. Only receipt metadata and outcome-free keys."""
from pathlib import Path
import hashlib
import numpy as np

import word_table_lane as lane

ORDER=("C3b","C3","crema","speech","song","care","seamless","tess")


def receipt(old,name):
    f=old/"results"/(name+".json")
    row=lane.read(f)
    v=lane.read(old/(row["block"]+"-verified.json"))
    assert v["nativeExited"] and v["results"][name]==[row,lane.pin(f)]
    assert row["identity"]=="r49/dec30a" and row["unit"]==name
    return row["result"]


def bind(root,unit,check):
    old=root.parents[1]/"r49/dec30a"
    assert lane.pin(old/"continuation.json")==lane.read(root/"qualification.json")["previous"]
    check()
    if unit=="TP296-bind-W":
        from r49_units import cards
        original=receipt(old,"TP290-bind")
        m=receipt(old,"TP288-bind")
        slugs=["multipico-perspectivist","habermas-machine-2024","multipref"]
        sources=cards(slugs,check)
        assert sources=={k:{**original["manifests"],**m["cards"]}[k] for k in slugs}
        assert lane.pin(old.parents[1]/"r48/dec29a/results/TP285-transfer.json")==original["awry"]
        casino=lane.pin(old.parents[1]/"readers/data/casino/data/casino.json")
        assert casino=="4f2c4560a0070906ed018c3f0766e35f8f8f31b36274ebf35b608621915744ab"
        return dict(sources=sources,awry=original["awry"],casino=casino,
                    roomCandidates=m["priorCandidateRooms"],scope="source pins only",outcomes=False)
    match=receipt(old,"TP287-swap-cal")
    proof=match["waveProof"]
    if unit=="TP293-bind":
        assert lane.pin(old/"strangers/matched.npz")==match["matched"]
        assert lane.pin(Path("docs/exchange/r49/dec30a/CLOCK.md"))==match["clock"]
        with np.load(old/"strangers/matched.npz",allow_pickle=False) as f:
            g,fold=f["groups"],f["folds"]
            assert len(g)==match["counts"]["used"]==12444
            assert len(set(zip(g,fold)))==len(set(g))==match["components"]==27
            return dict(n=len(g),components=27,foldSizes=np.unique(fold,return_counts=True)[1].tolist(),
                        matched=match["matched"],clock=match["clock"],counts=match["counts"],
                        timingLabelCountPending=True,causalFeatures=False)
    assert unit=="TP292-bind"
    chain=hashlib.sha256()
    meta=receipt(old,"TP287-extract")
    assert proof["receipt"]==lane.pin(old/"results/TP287-extract.json")
    assert set(ORDER)==set(meta["panels"])
    ticks=files=0
    for tag in ORDER:
        check()
        channel=meta["panels"][tag]
        path=old/"wave125"/tag/"index.json"
        assert lane.pin(path)==channel["index"]
        table=lane.read(path)
        assert len(table)==channel["rows"]==sum(1 for _ in path.parent.glob("*.npz"))
        assert sum(n//4000 for _,_,n in table)==channel["ticks"]
        for _,pin,_ in table:
            chain.update(bytes.fromhex(pin))
        ticks+=channel["ticks"]
        files+=channel["rows"]
    assert chain.hexdigest()==proof["chain"] and ticks==2382706 and files==23197
    return dict(ticks=ticks,inputs=files,proof=proof,panels=meta["panels"],extractions=0,
                scope="index chain and file counts against verified extraction",causal=False)
