"""Offline foraging. Questions and branches are observed actions, never counterfactual labels."""
from collections import Counter, defaultdict
import csv
import json
import re
import numpy as np
import r45_sources as src
import r47_inquiry as tasks
from r46_archive import staged
from r46_bind import key, menus
from r46_features import batchwrite
from r48_lock import seed
from r48_roster import route
import word_table_lane as lane


def style(text):
    if re.search(r"(?i)(?:\?|could you clarif|can you specify)",text):
        return 1
    if re.search(r"(?i)\b(?:alternatively|either|otherwise|option [12ab])\b|\bif\b.*\b(?:or|instead|else)\b",text):
        return 2
    return 0


def urgency(text):
    return bool(re.search(r"(?i)\b(?:urgent|urgently|now|quickly|just answer|asap|stressed)\b",text))


def band(t):
    return ["act","branch","ask"].index(route(t))


def constraint(t):
    return bool(re.search(r"(?i)\b(?:must|only|require|should|cannot|avoid|instead|without|need|exactly|output|format|order|at least|at most|return)\b",t))


def summarize(root,label,groups,check):
    rng=np.random.default_rng(seed("TP282:"+label))
    names={}
    rows=[]
    for p,actor,turn,vals in groups:
        if len(vals)<2: continue
        actions=np.array([s for s,_ in vals])
        grades=np.array([y for _,y in vals])
        for a in (1,2):
            if np.any(actions==0) and np.any(actions==a):
                delta=grades[actions==a].mean()-grades[actions==0].mean()
                rows.append([names.setdefault(actor,len(names)),turn,band(p),int(urgency(p)),a,delta])
    arr=np.array(rows)
    assert arr.ndim==2 and arr.shape[1]==6
    path=root/(label+"-pairs.npz")
    if not path.exists():
        batchwrite(path,paired=arr)
    with np.load(path,allow_pickle=False) as z:assert np.array_equal(z["paired"],arr)
    cells=[]
    for act in (1,2):
        for turn in (0,1):
            for score in range(3):
                check()
                subset=arr[(arr[:,4]==act)&(arr[:,1]==turn)&(arr[:,2]==score)]
                if len(np.unique(subset[:,0]))<11:continue
                actors,ix=np.unique(subset[:,0],return_inverse=True)
                means=np.bincount(ix,weights=subset[:,5])/np.bincount(ix)
                boot=np.concatenate([means[rng.integers(len(actors),size=(100,len(actors)))].mean(1) for _ in range(20)])
                cells.append([act,turn,score,len(actors),len(subset),float(means.mean()),*np.quantile(boot,[.025,.975]).tolist()])
    return dict(menus=len(rows),people=len(names),cells=cells,forecast=lane.pin(path))


def run(root,plan,check):
    b3=staged("B3",plan["open"]["B3"])
    data=json.loads(b3["raw/lost_in_conversation.json"].read_bytes())
    later=Counter()
    clusters=set()
    for i,r in enumerate(data):
        _,parts=tasks.portions(r)
        if not all(parts):continue
        clusters.add(key(parts[0]))
        loc=next((j for j,p in enumerate(parts[1:],2) if constraint(p)),0)
        later["none" if not loc else "second" if loc==2 else "later"]+=1
    assert sum(later.values())==535 and len(clusters)==528
    b4=staged("B4",plan["open"]["B4"])
    old=root.parents[1]/"r47/dec28a"
    # Read the already verified full QuestBench grouping. Do not refit the original ranker.
    f=old/"dec28a-b03/components/TP279-bind.json"
    prior=lane.read(old/"dec28a-b17/plan.json")
    assert lane.pin(f)==prior['b03']['TP279-bind']
    prior=lane.read(f)["result"]["quest"]
    assert prior["eligible"] and prior["groups"]==10988
    planning=Counter()
    with b4["raw/Planning-Q.csv"].open(encoding="utf-8-sig",newline="") as stream:
        for i,r in enumerate(csv.DictReader(stream)):
            if i%200==0:check()
            q=tasks.visible("Planning-Q",r)
            request="Conditions: "+q.context[0]+"\nGoals: "+q.context[1]
            action=route(request)
            target,_=tasks.key("Planning-Q",r,q)
            planning[("complete-" if tasks.ACT in target else "missing-")+action]+=1
    assert sum(planning.values())==7500
    leads=defaultdict(list)
    first={}
    path=next(p for p in src.checked("prism") if p.stem=="utterances")
    with path.open("rb") as f:
        for i,row in enumerate(map(json.loads,f)):
            if i%2048==0:check()
            if type(row.get('score')) not in (float,int):continue
            t=row["turn"]; c=row["conversation_id"]
            p=row["user_prompt"];a=row["model_response"]
            if p and a:
                first[c]=min(t,first.get(c,t))
                leads[c,row["user_id"],t,p].append((style(a),row["score"]))
    prism=summarize(root,"prism",((p,g,int(j>first[c]),v) for (c,g,j,p),v in leads.items()),check)
    def pairs():
        for (p,*a),votes in menus(check):
            styles=[style(t) for t in a]
            for g,(preferred,_) in votes.items():
                yield p,g,0,list(zip(styles,[int(i==preferred) for i in range(4)],strict=True))
    ca=summarize(root,"community",pairs(),check)
    return dict(lost=dict(later),clusters=len(clusters),planning=dict(planning),
                questGroups=prior["groups"],prism=prism,community=ca,observational=True)
