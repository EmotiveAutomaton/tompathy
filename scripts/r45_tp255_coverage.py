"""Frozen policy support before opening any outcome column."""
import json,re,hashlib
from collections import defaultdict
import numpy as np
import word_table_lane as lane
from r45_sources import checked,project,cmv
from r45_tp255_bind import marks,PATTERNS
from r45_lock import seed
HOST="B"
NEEDS=("TP255-support","TP255-cal")
def features(t):
    return [np.log1p(len(t.split())),int(bool(re.search(r"\b(?:thanks?|please|agree|appreciate|respect|understand|fair point)\b",t.lower()))),int(bool(re.search(r"(?m)^\s*(?:[-*#]|\d+[.)])",t))),*marks(t)]
def build(w,root,check):
    prev=lane.read(root/"results/TP255-bind.json")["result"]
    assert hashlib.sha256(json.dumps(PATTERNS).encode()).hexdigest()==prev["policy"]
    for p in checked("cheng-sycophancy-2026"):
        s="Cheng2" if "study2" in p.name else "Cheng3"
        rs=[]
        for key,stratum,t in project(p,["study_row","scenarioNum","responseText" if s=="Cheng2" else "LUCIDStructuredLog"]):
            if s=="Cheng3":
                t=" ".join(m["content"] for m in json.loads(t) if m["type"]=="assistant_response")
            assert isinstance(t,str)
            if t.strip():rs.append((key,key,stratum,features(t)))
        yield s,rs
    support=root/"cmv-support.json"
    assert lane.pin(support)==lane.read(root/"results/TP255-support.json")["result"]["support"]
    wanted={tuple(k) for k in lane.read(support)}
    rs=[(i,g,0,features(t)) for i,g,t,m in cmv(w,check) if (i,g) in wanted]
    assert len(rs)==len(wanted)==6369
    yield "CMV",rs
    turns=defaultdict(dict)
    p,=checked("annomi-full-transcripts")
    for g,i,role,t in project(p,["transcript_id","utterance_id","interlocutor","utterance_text"]):
        assert turns[g].setdefault(int(i),(role,t))==(role,t)
    rs=[]
    for g,lines in turns.items():
        ix=sorted(lines)
        for a,b in zip(ix,ix[1:]):
            r,text=lines[a]
            if r=='therapist' and lines[b][0]=='client':rs.append(([g,b],g,0,features(text)))
    yield "AnnoMI",rs

def run(w,root,check):
    out={}
    for family,rows in build(w,root,check):
        check()
        keys,groups,strata,x=zip(*rows)
        x=np.asarray(x)
        assert len(set(map(str,keys)))==len(x) and np.isfinite(x).all()
        folds=np.array([seed(f"255-fold:{family}:{g}")%5 for g in groups])
        assert len(set(folds))==5
        support=[]
        for m in x[:,3:].T:
            counts=[len(set(np.asarray(groups)[m==k])) for k in (1,0)]
            valid=all(len(set(m[folds!=j]))==2 for j in range(5))
            support.append(counts[0] if min(counts)>=11 and valid else None)
        f=root/f"support255-{family}.json"
        lane.write(f,dict(rows=rows,folds=folds.tolist()))
        out[family]=dict(groups=len(set(groups)),n=len(keys),support=support,eligible=None not in support,pin=lane.pin(f))
    return dict(eligible=all(a['eligible'] for a in out.values()),sources=out,order=['status','belonging','nanny','warmth','AC'])
