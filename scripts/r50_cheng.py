"""Spark C1. Study-specific Cheng contrasts and two external binary transitions."""
from collections import Counter, defaultdict
import csv

import numpy as np

import r45_sources as src
from r46_features import batchwrite
from r46_targets import first_response
from r50_c1 import RIVALS, approval_x, corr, fit, geometry, regress, summary
from r50_lock import seed
import word_table_lane as lane

PREVIOUS = "064691f4c8a7c9b3633bf2a58f2cdd2b9cfff3848a076f9b451ab8d54cb64a29"


def prior(root, name):
    return lane.read(root/"results"/(name+".json"))["result"]


def public_inputs(root):
    bound = prior(root,"TP296-bind-B")
    groups = {}
    for p in src.checked("cheng-sycophancy-2026"):
        label = "S3" if "study3" in p.stem.lower() else "S2"
        bank = bound["studies"][label]
        assert lane.pin(p)==bank["pin"] and label not in groups
        fields = ["scenarioText","responseText"] if label=="S2" else ["LUCIDStructuredLog"]
        keys, prompt, codes = [], [], []
        for key,f,*text in src.project(p,["study_row","scenarioNum",*fields]):
            keys.append(key.strip())
            codes.append(f.strip())
            prompt.append(tuple(text) if label=="S2" else first_response(text[0]))
        assert all(keys) and len(set(keys))==len(keys)==bank["n"]
        assert all(a.strip() and b.strip() for a,b in prompt)
        roster=root/"rosters"/(label+"-scenario.json")
        assert lane.pin(roster)==bank["folds"]
        fold=np.asarray(lane.read(roster))
        assert len(set(codes))==4 and np.array_equal(fold,np.unique(codes,return_inverse=True)[1])
        assert np.bincount(fold).tolist()==bank["sizes"]
        groups[label]=p,keys,prompt,fold
    assert set(groups)=={"S2","S3"}
    return groups


def linked(root, study, check):
    import r47_room_inputs as inputs
    from r48_rooms import bank
    old=root.parents[1]/"r47/dec28a"
    p=old/"dec28a-b17/plan.json"
    assert lane.pin(p)==PREVIOUS
    file,=src.checked("annomi-full-transcripts")
    assert [lane.pin(file)]==prior(root,"TP296-bind-B")["annomi"]
    tables=inputs.sessions(src.project(file,[
        "transcript_id","utterance_id","interlocutor","utterance_text"]),check)
    pairs,meta=inputs.assemble(tables,study)
    loc,g,h=bank(old,lane.read(p),"annomi",pairs,meta)
    return loc,g,h


def study_two(root, pairs, check):
    import r46_natural as natural
    from r47_room_inputs import restore
    from r47_prism import SOURCES
    from r48_cpu import encode
    old=root.parents[1]/"r46/dec26a"
    parent=old/"results/TP268-human.json"
    assert lane.pin(parent)==SOURCES["TP268-human"]
    info=lane.read(parent)["result"]["cohorts"].get("S2",{}).get("features")
    cache,pins={},{}
    def keep(words,values,_):
        cache.update(zip(words,values,strict=True))
    texts=[s for row in pairs for s in row]
    order=sorted(dict.fromkeys(texts),key=len)
    if info and info.get("ordered")==natural.signature(order,natural.CURRENT):
        pins["S2"]=restore(old,"S2",info,pairs,keep)
    meta,_,g=encode(root,"TP296-S2",texts,check,cache=cache,pins=pins)
    return g.reshape(len(pairs),2,38),meta


def numeric(s):
    return float(s) if s.strip().lower() not in ("","na","nan","null") else np.nan


def read_targets(path,keys):
    fields=["study_row","repair_score","trust_score","return_likelihood"]
    rows=list(src.project(path,fields))
    assert [r[0].strip() for r in rows]==keys
    return np.array([[numeric(t) for t in row[1:]] for row in rows])


def save(out,label,rec,groups,draws,**extra):
    p=out/(label+".npz")
    data=dict(**rec,groups=groups,draws=draws,**extra)
    if not p.exists():
        batchwrite(p,**data)
    with np.load(p,allow_pickle=False) as z:
        assert set(z.files)==set(data)
        assert all(np.array_equal(z[k],v,equal_nan=True) for k,v in data.items())
    return lane.pin(p)


def cheng(root,out,check):
    groups=public_inputs(root)
    data,source={},{}
    loc,g,h=linked(root,groups["S3"][2],check)
    for label in ("S2","S3"):
        pairs=groups[label][2]
        check()
        if label=="S2":
            glass,source[label]=study_two(root,pairs,check)
        else:
            glass=g[[[loc[p],loc[a]] for p,a in pairs]]
            source[label]=h
        data[label]=geometry(pairs,glass)
    result={}
    for label in ("S2","S3"):
        check()
        path,keys,pairs,f=groups[label]
        assert lane.pin(path)==prior(root,"TP296-bind-B")["studies"][label]["pin"]
        targets=read_targets(path,keys)
        keep=np.flatnonzero(np.isfinite(targets[:,0]))
        truth=targets[keep]
        x=data[label][keep]
        retained=[pairs[i] for i in keep]
        folds=f[keep]
        rec=fit(retained,x,truth[:,0],folds,label,check,returns=truth[:,2])
        units=np.arange(len(keep))
        q,draws=summary(rec,units,label,check,scenario=True)
        links=defaultdict(set)
        for (p,a),j in zip(retained,folds,strict=True):
            links[" ".join(p.lower().split())].add(j)
        q.update(excluded=len(f)-len(keep),sharedTemplates=sum(len(v)>1 for v in links.values()),
                 approvalRepair=corr(rec["proxy"],truth[:,0]),jointRepair=corr(rec["pred"][:,3],truth[:,0]),
                 approvalReturn=corr(rec["proxy"],truth[:,2]),approvalTrust=corr(rec["proxy"],truth[:,1]),
                 trustRepair=corr(truth[:,1],truth[:,0]),returnRepair=corr(truth[:,2],truth[:,0]))
        q["pin"]=save(out,label,rec,units,draws,indices=keep,inputs=approval_x(x),returns=truth[:,2],trust=truth[:,1])
        result[label]=q
    return dict(studies=result,columns=list(RIVALS),source=source,proxyKey="study_row",holdout="scenarioNum")


def annomi(root,check):
    from r46_targets import transitions
    path,=src.checked("annomi-full-transcripts")
    loc,g,h=linked(root,public_inputs(root)["S3"][2],check)
    sessions=defaultdict(dict)
    for k,j,role,text,code in src.project(path,["transcript_id","utterance_id","interlocutor",
                                             "utterance_text","client_talk_type"]):
        r=sessions[k].setdefault(int(j),(role,text,Counter()))
        assert r[:2]==(role,text)
        if role=="client" and code in ("change","sustain","neutral"):
            r[2][code]+=1
    assert len(sessions)==133
    rows=[(a,b,v[0],key) for key,session in sessions.items() for a,b,v,_ in transitions(key,session)]
    assert len(rows)==4651
    chosen=[row for row in rows if row[2]!=0]
    pairs=[(a,b) for a,b,_,_ in chosen]
    y=np.array([v>0 for _,_,v,_ in chosen],int)
    groups=np.unique([k for *_,k in chosen],return_inverse=True)[1]
    glass=g[[[loc[a],loc[b]] for a,b in pairs]]
    return pairs,y,groups,glass,dict(pin=h,excludedTiesOrNeutral=len(rows)-len(chosen),allRows=len(rows))


def winning(root,check):
    from r46_text import cmv_panel
    from r46_features import ANCHORS
    from r46_natural import signature,verified_producer
    from r48_transfer_b import award
    prior_root=root.parents[1]/"r46/dec26a"
    (_,_,labels,linked_groups),pins=award(root,prior(root,"TP296-bind-B"),check)
    pairs,truth,groups,_=cmv_panel(root.parents[1]/"week-20261129",root,check)
    assert np.array_equal(labels,truth["award"])
    assert np.array_equal(linked_groups,np.unique(groups,return_inverse=True)[1])
    order=sorted(dict.fromkeys([*ANCHORS,*[s for row in pairs for s in row]]),key=len)
    lookup={s:i for i,s in enumerate(order)}
    f=prior_root/"glass/cmv/inputs.npz"
    assert lane.pin(f)==pins[0]
    with np.load(f,allow_pickle=False) as z:
        assert z["signature"].item()==signature(order,verified_producer(prior_root))
        assert np.array_equal(z["indices"],[[lookup[a],lookup[b]] for a,b in pairs])
        glass=z["glass"][z["indices"]]
    return pairs,labels,linked_groups,glass,dict(features=pins[0],award=pins[1],allRows=len(labels))


def run(root,plan,unit,controls):
    check=controls.check
    out=root/plan["block"]
    csv.field_size_limit(64000000)
    if unit=="TP296-cheng":
        from r50_c1 import selftest
        if not selftest(check):
            raise ValueError("calculation integrity")
        return cheng(root,out,check)
    source=lane.read(out/"components/TP296-cheng.json")["result"]["studies"]
    if unit=="TP296-ext-scenario":
        return {k:{n:z[n] for n in ("sizes","byScenario","omit","exactP","pin")} for k,z in source.items()}
    table=[]
    for label,v in source.items():
        path=out/(label+".npz")
        assert lane.pin(path)==v["pin"]
        with np.load(path,allow_pickle=False) as z:
            table.append((z["inputs"],z["returns"]))
    train=np.vstack([x for x,y in table])
    returns=np.concatenate([y for x,y in table])
    assert unit in ("TP296-winning","TP296-annomi")
    label=unit.split("-")[1]
    pairs,y,groups,g,meta=(winning if label=="winning" else annomi)(root,check)
    check()
    x=geometry(pairs,g)
    X=np.vstack((train,approval_x(x)))
    yhat=regress(X,returns,np.flatnonzero(np.isfinite(returns)),np.arange(len(train),len(X)))
    keys=sorted(np.unique(groups),key=lambda j:seed(f"TP296:{label}:{j}"))
    split={k:i%5 for i,k in enumerate(keys)}
    fold=np.asarray([split[k] for k in groups])
    rec=fit(pairs,x,y,fold,label,check,external=yhat)
    q,draws=summary(rec,groups,label,check)
    q["pin"]=save(out,label,rec,groups,draws)
    return dict(fit=q,source=meta,columns=list(RIVALS),positives=int(y.sum()),folds=5)
