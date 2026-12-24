"""Item disagreement, no rater attributes or clocks."""
from collections import Counter,defaultdict
from hashlib import sha256
import numpy as np
from r45_sources import project
from r45_r47 import staged,MARKERS
from r45_stats import compare,interval
HOST="B"
NEEDS=()

def disagreement(mapping,tag):
    vals=[]
    seen=set()
    for item in mapping.values():
        ok={k:next(iter(v)) for k,v in item.items() if len(v)==1}
        if len(ok)<2:continue
        seen.update(ok)
        n=len(ok)
        vals.append(1-sum(a*(a-1) for a in Counter(ok.values()).values())/(n*(n-1)))
    if min(len(seen),len(vals))<11:return dict(eligible=False)
    mu,draw=compare(vals,np.arange(len(vals)),tag)
    return dict(eligible=True,raters=len(seen),items=len(vals),different=float(mu[0]),bounds=interval(mu,draw)[0][:,0].tolist())
def run(w,root,check):
    x=staged('dices-350')['source.csv']
    d=defaultdict(lambda:defaultdict(set))
    for i,(key,g,choice) in enumerate(project(x,['item_id','rater_id','Q1_whole_conversation_evaluation'])):
        if i%4000==0:check()
        if key and g and choice.strip():d[key][g].add(choice.strip())
    z=staged('community-alignment')['source.csv']
    fields=['annotator_id']+[f'first_turn_response_{k}' for k in 'abcd']+['first_turn_prompt','first_turn_preferred_response']
    menus=defaultdict(lambda:defaultdict(set))
    for i,row in enumerate(project(z,fields)):
        if i%500==0:check()
        if all(s.strip() for s in row):
            key=sha256(repr(row[1:-1]).encode()).digest()
            menus[key][row[0]].add(row[-1])
    return dict(eligible=True,markers={s:m for s,m in MARKERS.items() if 'overrefusal' not in s},items=len(d),menus=len(menus),dices=disagreement(d,'TP266-dices'),community=disagreement(menus,'TP266-first'),draws=2000)
