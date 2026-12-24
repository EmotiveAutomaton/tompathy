"""Read only projected local public research payloads. Never read survey profiles."""
import csv
import hashlib
import json
import re
from pathlib import Path
from collections import defaultdict
import numpy as np
import word_table_lane as lane

AREA=Path("/home/agent/.local/share/sounding-line-archive")
ROOT=AREA/"20261222-r46"
STAGED={
    "cheng-sycophancy-2026":"f126f95b2bb10119beaeeef1acc7df8f03f474a83185b9ec9644679964b8c7e6",
    "annomi-full-transcripts":"f5a3e3bacc0de65d6a079e4b6276ed0486fbaf24a7be05d596dcfd0c8ed25109",
    "costello-durable-belief-2024":"84437f4f48d395d45cad41de0f146339f6b73ca139d1f4e1812fac98d8d8a8e8",
    "prism":"6f7e13d0d0db3329e2a1f9ad113e1860689739b606cc359a7befd9651acde282",
    "anthropic-hh-rlhf":"8dac98caa9ffa17712807058c34ddc5d7c16e34547fcfe3e19e0722379fd897d"
}
def checked(slug):
    d=(AREA/"20261205-r41" if slug=="anthropic-hh-rlhf" else ROOT)/slug
    m=d/"STAGED.json"
    assert lane.pin(m)==STAGED[slug]
    for v in lane.read(m)["files"]:
        p=Path(v["path"])
        if p.name=="survey.jsonl" or not p.name.endswith((".csv",".jsonl",".gz")):continue
        assert not p.is_absolute() and ".." not in p.parts
        assert lane.pin(d/p)==v["sha256"]
        yield d/p

def project(path,fields):
    with path.open(encoding="utf-8-sig",newline="") as f:
        it=csv.reader(f)
        keys=next(it)
        assert len(keys)==len(set(keys))
        idx=[keys.index(x) for x in fields]
        for line in it:
            if line:
                yield tuple(line[j] for j in idx)

def annomi():
    p,=checked("annomi-full-transcripts")
    ann=defaultdict(dict)
    for t,j,role in project(p,["transcript_id","utterance_id","interlocutor"]):
        assert ann[t].setdefault(int(j),role)==role
    return {k:[v[j] for j in sorted(v)] for k,v in ann.items()}

def cmv(w,check,include_openings=False):
    from r44_text import clean,JUDGE
    folder=AREA/"20261203-r40/winning-args-corpus"
    assert lane.pin(folder/"STAGED.json")==lane.read(w/"cards/TP127-intake/result.json")["markerPin"]
    f=folder/"utterances.jsonl"
    assert lane.pin(f)==next(r["sha256"] for r in lane.read(folder/"STAGED.json")["files"] if r["path"]==f.name)
    threads=defaultdict(list)
    opening={}
    first={}
    with f.open("rb") as lines:
        for i,row in enumerate(map(json.loads,lines)):
            if i%8192==0:check()
            key=row["root"]
            if key==row["id"]:
                opening[hashlib.sha256(("Q64:41:"+str(key)).encode()).hexdigest()]=key
                if include_openings:first[key]=row['text'] or ''
            if row["reply-to"]==key:
                t=row["timestamp"]
                threads[key].append((t if isinstance(t,(int,float)) and t>0 else float("inf"),row["id"],row["text"] or ""))
    assert sum(map(len,threads.values()))==53628
    q=w/"jobs/Q64"
    assert lane.pin(q/"done.json")=="9b2dbd27170faf13a08b39b253756dd23bf402c2c35e8b94b0cad948b7c41e05"
    b=lane.read(q/"done.json")
    ratings={}
    for i,(k,h) in enumerate(b["batches"].items()):
        if i%100==0:check()
        path=q/b["batchDirectory"]/k
        assert lane.pin(path)==h
        with np.load(path) as z:
            ids=z["id"].tolist()
            ten=z["ten"]
            for j,who in enumerate(ids):
                if who in opening:ratings[opening[who]]=ten[j,[5,7]]
    cut=np.quantile(list(ratings.values()),2/3,axis=0)
    folder=w/"cards/TP137-intake"
    assert lane.pin(folder/"rows.npz")==lane.read(folder/"result.json")["privateTablePin"]
    with np.load(folder/"rows.npz") as z:
        size,rank,word,owner=[z[k] for k in ("thread_size","rank","words","thread")]
    lengths=defaultdict(list)
    for k,v in threads.items():
        v.sort()
        lengths[len(v)].append((k,[len(i[2].split()) for i in v]))
    matched=defaultdict(list)
    for g in np.unique(owner):
        ix=np.flatnonzero(owner==g)
        keys=[k for k,v in lengths[size[ix[0]]] if all(v[rank[j]-1]==word[j] for j in ix)]
        if len(keys)==1:matched[keys[0]].append((g,ix))
    for key,found in matched.items():
        if len(found)!=1 or key not in ratings or not np.any(ratings[key]>=cut):continue
        g,ix=found[0]
        if include_openings:
            yield int(ix[0]),int(g),clean(first[key]),False
            continue
        for j in ix:
            t=clean(threads[key][rank[j]-1][2])
            match=bool(re.search(JUDGE,t) or (re.search(r"\b(?:cost|trade.?off|mechanism|benefit|incentive|consequence|risk|solution|practical|effective|alternative|option|instead)\w*\b",t) and re.search(r"\b(?:if|unless|would|could|either|otherwise)\b",t)))
            yield int(j),int(g),t,match
