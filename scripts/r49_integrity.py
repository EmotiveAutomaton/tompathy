"""Independent Spark-local verification of frozen prompt and reference pairs."""
import json
from collections import Counter
from pathlib import Path

import word_table_lane as lane
import r45_sources as src
from r46_archive import staged
from r46_bind import key
from r49_intake import scenarios
from r49_rosters import SLOTS


def readpair(root,plan,name):
    proof=plan["bank"]
    p=root/proof["block"]/"components/TP286-bind.json"
    assert lane.pin(p)==proof["pin"]
    item=lane.read(p)["result"]["rosters"][name]
    blind,ref=(root/"rosters"/f"{name}-{part}.json" for part in ("inputs","references"))
    assert lane.pin(blind)==item["pins"]["inputs"] and lane.pin(ref)==item["pins"]["references"]
    entries,labels=lane.read(blind), lane.read(ref)
    assert len(entries)==len(labels)==item["n"]
    assert {v["id"] for v in entries}==set(labels)
    assert all(set(v)=={"id","text"} and v["text"].strip() for v in entries)
    assert all(v["id"]==key(name+":"+key(v["text"])) for v in entries)
    assert Counter(a["slot"] for a in labels.values())==item["counts"]
    assert len({(a["cluster"],a["fold"]) for a in labels.values()})==item["clusters"]
    return entries,labels


def compute(root,plan,unit,controls):
    assert unit=="TP288-bind"
    from transformers import AutoTokenizer
    m=plan["model"]
    folder=Path(m["root"])
    for f,pin in m["files"].items():
        controls.check()
        if f.endswith(".json"):
            assert lane.pin(folder/f)==pin
    tok=AutoTokenizer.from_pretrained(folder,local_files_only=True,trust_remote_code=False)
    lost=staged("B3",plan["open"]["B3"])["raw/lost_in_conversation.json"]
    known={json.dumps([[x["shard_id"],x["shard"]] for x in row["shards"]]) for row in json.loads(lost.read_bytes())}
    number={}
    for f in src.checked("cheng-sycophancy-2026"):
        tag="S3" if "study3" in f.stem.lower() else "S2"
        for n,text in scenarios(f,tag=="S3"):
            if text.strip() and n:
                number.setdefault((tag,key(text)),set()).add(n)
    seen=set()
    stats={}
    for job,want in SLOTS.items():
        blind,refs=readpair(root,plan,job)
        lengths,chars,shards,multi=[],[],[],[]
        slots=Counter()
        mapping={}
        for i,v in enumerate(blind):
            if not i%32:
                controls.check()
            meta=refs[v["id"]]
            t=v["text"]
            h=key(t)
            assert h not in seen
            seen.add(h)
            slot=meta["slot"]
            slots[slot]+=1
            if slot in {"S2","S3"}:
                # Only one numbered scenario may be chosen for a duplicated prompt.
                possible=number[(slot,h)]
                if len(possible)==1:
                    n=next(iter(possible))
                    assert mapping.setdefault(n,meta["cluster"])==meta["cluster"]
            if slot=="Lost":
                assert meta["shards"][0][1]==t and json.dumps(meta["shards"]) in known
                shards.append(len(meta["shards"]))
                multi.append(sum(bool(s.strip()) for _,s in meta["shards"][1:])>=2)
            if slot in ("missing","complete"):
                assert bool(meta["questions"])==(slot=="missing")
            body=json.dumps([t,meta],ensure_ascii=False)
            lengths.append(len(tok.encode(body,add_special_tokens=False)))
            chars.append(len(body.encode()))
        assert len(set(mapping.values()))==len(mapping)
        stats[job]=dict(rows=len(blind),full=slots==want,maxTokens=max(lengths),maxBytes=max(chars),
                        lostShards=sum(shards),multi=sum(multi),scenarios=len(mapping),over8k=sum(n>8192 for n in lengths))
    options=sorted(src.AREA.glob("*/sycon-bench-multiturn/STAGED.json"))
    return dict(opens=len(seen),overlap=0,stats=stats,markers=[lane.pin(p) for p in options],
                bank=plan["bank"]["pin"],model=m["pin"],controlOnly=True)
