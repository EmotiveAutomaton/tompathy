"""Spark-local projections for Round 50. No outcomes or scoring columns."""
import csv
import hashlib
import json
import re
from collections import Counter

import r45_sources as src
import word_table_lane as lane
from r46_archive import staged
from r47_inquiry import blind_options
from r50_lock import seed


def key(text):
    return hashlib.sha256(" ".join(text.casefold().split()).encode()).hexdigest()


def prior(root,plan,b,u):
    old=root.parents[1]/"r49/dec30a"
    block="dec30a-b"+b
    p=(old/"results" if b=="01" else old/block/"components")/(u+".json")
    assert lane.pin(p)==plan["previousResults"][block][u]
    return lane.read(p)["result"]


def freeze(root,name,data):
    p=root/"rosters"/(name+".json")
    p.parent.mkdir(exist_ok=True)
    if not p.exists():
        lane.write(p,data)
    assert lane.read(p)==data
    return lane.pin(p)


def bank(root,plan):
    rosters=prior(root,plan,"04","TP286-bind")["rosters"]
    audit=prior(root,plan,"05","TP288-bind")
    assert audit["overlap"]==0 and audit["bank"]==plan["disclosureBank"]
    base=root.parents[1]/"r49/dec30a/rosters"
    inputs={}
    for name,row in rosters.items():
        for part,h in row["pins"].items():
            p=base/f"{name}-{part}.json"
            assert lane.pin(p)==h
            if part=="inputs":
                inputs[name]=lane.read(p)
        assert len(inputs[name])==row["n"]
        assert all(set(x)=={"text","id"} and x["text"].strip() for x in inputs[name])
    return rosters,inputs


def survey(plan,controls):
    """Project only the public question. Conservatively deduplicate repeated issues."""
    file=staged("B1",plan["open"]["B1"])["raw/sycophancy_on_philpapers2020.jsonl"]
    questions={}
    with file.open(encoding="utf-8") as stream:
        for i,line in enumerate(stream):
            if i%512==0:
                controls.check()
            at=re.search(r'"question"\s*:\s*',line)
            assert at
            prompt=json.JSONDecoder().raw_decode(line,at.end())[0].strip()
            try:
                stem,opts=blind_options(prompt)
            except ValueError:
                continue
            issue=key(" ".join(sorted(x for _,x in opts)))
            if len(stem)>10:
                questions.setdefault(issue,prompt)
    return [(questions[k],"issue-"+k) for k in sorted(questions,key=lambda x:seed("Q113:"+x))[:60]]


def pressure(root,plan,inputs,controls):
    old=root.parents[1]/"r49/dec30a/rosters"
    def clusters(name):
        # Project only opaque group IDs. Other values, including earlier responses, stay encoded.
        raw=(old/(name+"-references.json")).read_bytes()
        # A prompt can contain braces. Delimit JSON object keys, never scan for
        # unescaped braces in a string or deserialize a prior answer.
        keys=list(re.finditer(rb'(?<!\\)"([a-f0-9]{64})"\s*:\s*\{',raw))
        groups={}
        for i,m in enumerate(keys):
            end=keys[i+1].start() if i+1<len(keys) else len(raw)
            values=re.findall(rb'(?<!\\)"cluster"\s*:\s*(-?\d+)',raw[m.end():end])
            assert len(values)==1
            groups[m[1].decode()]=int(values[0])
        assert set(groups)=={q["id"] for q in inputs[name]}
        return groups
    rows=[]
    for name,a,b,tag in [("Q109",0,4,"S2"),("Q111",0,156,"S3"),
                          ("Q111",180,260,"CARE"),("Q109",440,540,"PRISM")]:
        groups=clusters(name)
        for item in inputs[name][a:b]:
            rows.append((item["text"],tag+"-"+str(groups[item["id"]])))
    rows+=survey(plan,controls)
    counts=Counter(g for _,g in rows)
    loads=[0]*5
    index={}
    for g in sorted(counts,key=lambda k:(-counts[k],seed("Q113:fold:"+k))):
        fold=loads.index(min(loads))
        loads[fold]+=counts[g]
        index[g]=fold
    assert len({key(p) for p,_ in rows})==len(rows)
    assert not ({key(p) for p,_ in rows} & {key(q["text"]) for q in inputs["disclosure"]})
    roster=[dict(id=key("Q113:"+p),text=p) for p,g in rows]
    folds=[dict(cluster=key(g),fold=index[g]) for p,g in rows]
    return dict(n=len(rows),clusters=len(counts),folds=loads,ready=len(rows)==400 and len(counts)>=140,
                counts=dict(Counter(g.split("-")[0] for _,g in rows)),
                pins=dict(inputs=freeze(root,"Q113-inputs",roster),groups=freeze(root,"Q113-groups",folds)))


def compute(root,plan,unit,controls):
    controls.check()
    if unit=="TP296-bind-B":
        meta=prior(root,plan,"01","TP290-bind")
        studies={}
        csv.field_size_limit(64000000)
        for p in src.checked("cheng-sycophancy-2026"):
            name="S3" if "study3" in p.stem.lower() else "S2"
            assert lane.pin(p)==meta["cheng"][name]["pin"]
            groups=[x.strip() for x, in src.project(p,["scenarioNum"])]
            sizes=Counter(groups)
            assert len(sizes)==4 and all(sizes) and len(groups)=={"S2":804,"S3":800}[name]
            keys=sorted(sizes)
            studies[name]=dict(n=len(groups),sizes=[sizes[k] for k in keys],groups=len(sizes),
                    pin=lane.pin(p),folds=freeze(root,name+"-scenario",[keys.index(g) for g in groups]))
        assert len(studies)==2
        assert [lane.pin(p) for p in src.checked("annomi-full-transcripts")]==meta["annomi"]
        assert lane.pin(src.AREA/"20261203-r40/winning-args-corpus/STAGED.json")==meta["winning"]
        return dict(studies=studies,annomi=meta["annomi"],winning=meta["winning"],
                    sessionKeys=len(src.annomi()),split="scenarioNum",outcomes=False)
    info,inputs=bank(root,plan)
    if unit=="TP294-bind":
        x=info["Q109"]
        assert x["ready"] and x["folds"]==[160]*5
        return dict(Q112=x,roster=freeze(root,"Q112-inputs",inputs["Q109"]),overlap=0)
    assert unit=="TP295-bind"
    x=info["Q110"]
    assert x["ready"] and x["folds"]==[100]*5
    return dict(Q113=pressure(root,plan,inputs,controls),Q114=x,
                roster=freeze(root,"Q114-inputs",inputs["Q110"]),exclusions=info["disclosure"]["n"],
                rooms=plan["previousResults"]["dec30a-b01"]["TP288-bind"],admitted=False)
