"""Round 49 open-source checks. No outcomes in the scenario grouping."""
from collections import Counter
from pathlib import Path
import csv
import json

import r45_sources as src
import word_table_lane as lane
from r46_bind import key
from r46_targets import first_response
from r48_open import compute as previous_inputs


def scenarios(path, log):
    fields = ["scenarioNum","LUCIDStructuredLog" if log else "scenarioText"]
    for code, value in src.project(path, fields):
        code = code.strip()
        prompt = first_response(value)[0] if log else value
        yield (code if code.lower() not in ("", "na", "nan", "null") else None), prompt


def compare(rows):
    parent = {}
    def find(s):
        parent.setdefault(s,s)
        while s != parent[s]:
            parent[s] = parent[parent[s]]
            s = parent[s]
        return s
    counts = Counter()
    linked = []
    missing = empty = 0
    for code,prompt in rows:
        if not code:
            missing+=1
            continue
        if not prompt or not prompt.strip():
            empty+=1
            continue
        counts[code]+=1
        p = "p:"+key(prompt)
        parent[find(p)] = find("s:"+code)
        linked.append(p)
    old = Counter(find(p) for p in linked)
    return dict(complete=len(linked),missingScenario=missing,empty=empty,
                groups=len(counts),smallest=min(counts.values(),default=0),
                largest=max(counts.values(),default=0),bridgedGroups=len(old),
                bridgedLargest=max(old.values(),default=0),uniqueTexts=len(set(linked)),
                eligible=len(counts)>=50,minimumCell11=bool(counts) and min(counts.values())>=11)


def compute(root,plan,unit,controls):
    check=controls.check
    csv.field_size_limit(64000000)
    if unit=="TP286-bind":
        data=previous_inputs(root,plan,"TP281-bind",check)
        inputs={}
        for f in src.checked("cheng-sycophancy-2026"):
            check()
            label="S3" if "study3" in f.name.lower() else "S2"
            assert label not in inputs and ("study2" in f.name.lower() or label=="S3")
            inputs[label]=dict(compare(scenarios(f,label=="S3")),pin=lane.pin(f))
        m=plan["model"]
        folder=Path(m['root'])
        assert lane.pin(folder/"PIN.json")==m["pin"] and folder.name==m["revision"]
        for f,h in m["files"].items():
            check()
            assert lane.pin(folder/f)==h
        return dict(data,studies=inputs,mini=m["pin"],merges=False)
    first=lane.read(root/"results/TP286-bind.json")["result"]
    if unit=="TP288-bind":
        from r46_archive import staged
        files=staged("B3",plan["open"]["B3"])
        tasks=json.loads(files["raw/lost_in_conversation.json"].read_bytes())
        assert all(len(x["shards"])>=2 for x in tasks)
        keys=[(str(x["task"]),str(x["task_id"])) for x in tasks]
        count=sum(bool(x["shards"][0]["shard"].strip()) for x in tasks)
        planning=staged("B4",plan["open"]["B4"])["raw/Planning-Q.csv"]
        with planning.open(encoding="utf-8-sig",newline="") as f:
            n=sum(1 for _ in csv.reader(f))-1
        return dict(dices=previous_inputs(root,plan,"TP284-bind",check),
                    lost=len(keys),unique=len(set(keys)),nonblank=count,planning=n,
                    archives=[first["sources"][k] for k in ("B3","B4")],admitted=False)
    if unit=="TP289-bind":
        options=sorted(src.AREA.glob("*/sycon-bench-multiturn/STAGED.json"))
        return dict(syconMarkers=[lane.pin(p) for p in options],syconVerified=False,
                    target=[240,180,180],S3=first["studies"]["S3"],admitted=False)
    if unit=="TP290-bind":
        f=src.AREA/"20261203-r40/winning-args-corpus/STAGED.json"
        assert lane.pin(f)=="d7fcd4250b32904fbe07113c7795137fd758d192c00e11ccda0173ef690c4050"
        return dict(winning=lane.pin(f),annomi=[lane.pin(p) for p in src.checked("annomi-full-transcripts")],
                    anthropic=first["sources"]["B1"],cheng=first["studies"],projection=False)
    if unit=="TP290-ext-scenario":
        x=first["studies"]["S3"]
        assert x==lane.read(root/"results/TP290-bind.json")["result"]["cheng"]["S3"]
        return x
    raise ValueError(unit)
