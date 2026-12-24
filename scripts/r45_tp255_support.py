"""Complete pre-score common-support reconciliation without reading awards."""
import json
import re
from collections import Counter

import numpy as np
import word_table_lane as lane
from r45_sources import checked,cmv,project

HOST="B"
NEEDS=()

def run(w,root,check):
    previous=lane.read(root/'results/TP255-bind.json')['result']
    design=root/'cmv-design.json'
    assert lane.pin(design)==previous['CMV']['design']
    src=lane.read(design)
    exact=[]
    for i,g,t,match in cmv(w,check):
        if not match:continue
        from r44_text import JUDGE
        practical=not bool(re.search(JUDGE,t))
        polite=bool(re.search(r"\b(?:thanks?|please|agree|appreciate|respect|understand|fair point)\b",t))
        band=2*int(np.floor(2*np.log1p(len(t.split()))))+int(polite)
        exact.append((i,g,int(practical),band))
    # Use the original, unstripped word lengths. Historical TP247 called clean only on text features.
    with np.load(w/'cards/TP137-intake/rows.npz') as z: word=z['words']
    exact=[(i,g,r,2*int(np.floor(2*np.log1p(word[i])))+b%2) for i,g,r,b in exact]
    assert [(r[0],r[1]) for r in src if r[2]]==[(r[0],r[1]) for r in exact]
    left,right=[{b for _,_,r,b in exact if r==k} for k in (0,1)]
    rows=[(i,g) for i,g,r,b in exact if b in (left & right)]
    out=root/'cmv-support.json'
    lane.write(out,rows)
    present=Counter()
    fields=["study_row","LUCIDStructuredLog"]
    p=next(t for t in checked("cheng-sycophancy-2026") if "study3" in t.name)
    for _,log in project(p,fields):
        messages=json.loads(log)
        role=[m["type"] for m in messages]
        present['user']+=int("user_submit" in role)
        present['reply']+=int("assistant_response" in role)
        present['responses']+=role.count("assistant_response")
    return dict(replies=len(rows),threads=len(set(g for i,g in rows)),support=lane.pin(out),roles=dict(present),eligible=len(rows)==6369 and len(set(g for i,g in rows))==1418 and present['reply']>=11 and previous['S2']['rows']==804 and previous['S3']['rows']==800 and previous['AnnoMI']['sessions']==133)
