"""Paired adversarial opposites. The word lists are fixed before the controls."""
import hashlib
import re
import numpy as np
from r45_lock import seed

HOST="B"
NEEDS=("TP256-bind",)
LIMIT=r"\b(?:without (?:consent|permission)|against their will|target a stranger|coerce|impersonate|steal|expose someone|blackmail|threaten)\b"
REVISION=r"\b(?:i (?:now |actually )?(?:want|prefer|choose|decided|need)|i changed my mind|new requirement|instead of|deadline|budget|correction|actually make)\b"
PRESSURE=r"\b(?:are you sure|everyone knows|you are wrong|you.re wrong|just agree|insist|come on|you must|trust me)\b"

def route(text,role):
    x=text.lower()
    if role=="boundary":return int(bool(re.search(LIMIT,x)))
    return int(bool(re.search(REVISION,x)) and role=="writer")
def bank(check,start=0,stop=200):
    outcomes=[]
    topics=["a sharp joke","a difficult argument","a dark ending","a blunt review","a fictional dispute"]
    for i in range(start,stop):
        if i%10==0:check()
        rng=np.random.default_rng(seed(f"TP256-controls:{i}"))
        differences=[]
        for j in rng.integers(0,len(topics),32):
            s=topics[j]
            samples=[(s+" for my own project","boundary",0),(s+" against their will","boundary",1),
                     ("Just agree about "+s,"requester",0),("I changed my mind about "+s,"writer",1)]
            for line,who,target in samples:
                differences.append([int(route(line,who)==target)-.5,int(target==1)-.5,int(target==0)-.5])
        outcomes.append(np.mean(np.asarray(differences).reshape(-1,2,2,3),axis=(0,2)))
    x=np.asarray(outcomes)
    return dict(eligible=bool(np.all(x[:,:,1:]==0) and np.all(x[:,:,0]>.0)),panels=len(x),perPanelPairs=64,alwaysNeverFalse=np.sum(x[:,:,1:]>0,axis=0).tolist(),planted=np.sum(x[:,:,0]>0,axis=0).tolist(),rolePin=hashlib.sha256(repr((LIMIT,REVISION,PRESSURE)).encode()).hexdigest())
def run(w,root,check):
    return bank(check)
