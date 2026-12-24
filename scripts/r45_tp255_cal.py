"""Blind controls. Report each source separately and require passage in all."""
import hashlib
import time
from pathlib import Path
import numpy as np
import word_table_lane as lane
from r45_stats import simulate_policy

HOST="B"
NEEDS=("TP255-support",)

def bank(root,check,first=0,stop=200):
    out={}
    folder=root/'cal-255'
    folder.mkdir(exist_ok=True)
    source=lane.pin(Path(__file__).with_name('r45_stats.py'))
    for kind in ("Cheng2","Cheng3","CMV","AnnoMI"):
        stats={}
        for tag in ("confound","degenerate","planted"):
            n=1 if tag=="planted" else 2
            rows=[]
            for i in range(first//n,stop//n,5):
                check()
                p=folder/f"{kind}-{tag}-{i}.json"
                if not p.exists():
                    t=time.monotonic()
                    data=[simulate_policy(kind,j,tag) for j in range(i,i+5)]
                    lane.write(p,dict(source=source,batch=i,kind=kind,tag=tag,data=data,seconds=time.monotonic()-t))
                r=lane.read(p)
                assert (r['source'],r['batch'],r['kind'],r['tag'])==(source,i,kind,tag)
                rows.extend(r["data"])
                lane.write(root/'TP255-progress.json',dict(kind=kind,tag=tag,done=i+5,end=stop//n,batchSeconds=r['seconds']))
            stats[tag]=np.sum(rows,axis=0).tolist()
        x,y=stats['confound'][0],stats['degenerate'][0]
        a,b,c=stats['planted']
        stats["passes"]=bool(max(x,y)<=(stop-first)*.05 and x+y<=(stop-first)*.09 and a<=b<=c and b>=(stop-first)*.8)
        out[kind]=stats
    return dict(eligible=all(v["passes"] for v in out.values()),panels=out,operator=source,panelsPerBank=stop-first,shards=hashlib.sha256(''.join(lane.pin(p) for p in sorted(folder.glob("*.json"))).encode()).hexdigest())

def run(w,root,check):
    return bank(root,check)
