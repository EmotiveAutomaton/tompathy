"""W source checks and gated phases. Keep all row-level evidence on W."""
import os
from pathlib import Path
from collections import Counter

import word_table_lane as lane

PLAN = "e5d2006c8abfc7b5311c55a51692af77bceda47faab529fe26df218720439e89"


def source():
    return Path(os.environ["SOUNDING_LINE_DATA_ROOT"]) / "open"


def cards(slugs, check):
    out = {}
    for name in slugs:
        check()
        p = source() / name
        out[name] = {f: lane.pin(p / f) for f in
                     ["CARD.md","SOURCE.json","MANIFEST.json","READY.json","SCHEMA.json"]
                     if (p/f).is_file()}
    return out


def prior(root, key):
    p = root/"results"/(key+".json")
    rec = lane.read(p)
    assert rec["identity"] == "r49/dec30a" and rec["unit"] == key
    assert rec["plan"] == lane.pin(root/rec["block"]/"plan.json")
    return rec["result"]


def bank(root):
    old = root.parents[1]/"r46/dec26a"
    assert lane.pin(old/"tp273-plan.json")==PLAN
    return old, lane.read(old/"tp273-plan.json")["inputs"]


def speech(w, root, check):
    from r45_tp251 import REV, WEIGHT
    from r46_bind import first
    from r46_vocal import manifest, separate
    from r46_vocal_source import projected
    old, inputs = bank(root)
    folder = w.parent/"models/wavlm-base-plus"
    model = lane.read(folder/"SOURCE.json")
    assert model["revision"] == REV and model["files"]["pytorch_model.bin"] == WEIGHT
    assert all(lane.pin(folder/f)==h for f,h in model["files"].items())
    data = {}
    for k in ("C3b","C3"):
        check()
        info=inputs[k]
        member=manifest(source().parent,info["proof"])
        rows=projected(member("wav_manifest.csv"))
        archive=member("waveforms.zip")
        index=old/"tp273-wave13"/(k+".json")
        history=lane.read(index)
        assert len(rows)==info["intake"]["records"]
        assert [r["sha256"] for r in rows]==[r[0] for r in history]
        use=separate([r[1] for r in history],info["intake"]["schemaRepeatCount"])
        data[k]=dict(records=len(rows),kept=int(sum(use)),speakers=len({r["speaker_token"] for r,u in zip(rows,use) if u}),
                     file=archive.name,index=lane.pin(index),archive=info["intake"]["archivePin"])
    info=cards(["crema-d-wav-multimodal","ravdess-audio-validation","hilton-moser-vocalizations",
                "emogator-wav-projection","seamless-interaction-audio","seamless-interaction-tables",
                "seamless-interaction-transcript-vad-annotations","ami-close-talk","cmu-mosei","tess-e8h2mf"],check)
    channels={}
    for tag in ("ami-close-talk","cmu-mosei"):
        check()
        path=source()/tag/"raw"
        # Count formats only. No audio, transcript or identity fields in the receipt.
        channels[tag]=dict(Counter(p.suffix.lower() for p in path.rglob("*") if p.is_file()))
    verified=first(w,root)
    assert verified["components"]==27 and verified["sides"]==1652
    return dict(core=data,inventory=info,formats=channels,model=WEIGHT,sourcePlan=PLAN,
                seamless={k:verified[k] for k in ("sides","components","firstSegments","index")},decoded=0)


def compute(w, root, name, check):
    if name=="TP287-bind":
        return speech(w,root,check)
    if name=="TP288-bind":
        old, _=bank(root)
        p=old/"results/TP267-bind.json"
        record=lane.read(p)
        assert record["unit"]=="TP267-bind" and record["result"]["eligible"]
        return dict(prior=lane.pin(p),cards=cards(["multipref","habermas-machine-2024"],check),
                    requiredRooms=446,priorCandidateRooms=record["result"]["habermas"]["rooms"],
                    multiprefSets=record["result"]["multi"],textTransfer=False,admitted=False)
    if name=="TP290-bind":
        check()
        public=cards(["multipico-perspectivist","berlamont-couples-conflict",
                      "sened-couples-daily","couples-daily-hassles"],check)
        old=root.parents[1]/"r48/dec29a/results"
        return dict(manifests=public,awry=lane.pin(old/"TP285-transfer.json"),
                    speech=lane.pin(root/"results/TP287-bind.json"),pairedDiaryVerified=False)
    if name=="TP287-cal":
        assert prior(root,"TP287-bind")["sourcePlan"]==PLAN
        from r49_voice import calibrate
        return calibrate(root,check)
    if name=="TP287-supportgate-cal":
        from r49_support import calibrate
        return calibrate(root, check)
    if name=="TP287-extract":
        from r49_extract import extract
        return extract(w,root,check)
    if name=="TP287-swap-cal":
        from r49_partner import run
        from r49_waveproof import verify
        verified = verify(root,check)
        return dict(run(root,check),waveProof=verified)
    if name in {"TP287-infoloss-audit", "TP287-ext-formants"}:
        from r49_scrub import run
        return run(root,check,companion=name=="TP287-ext-formants")
    if name=="TP287-cones-and-words":
        from r49_temporal import run
        return run(root,check)
    raise ValueError("Not an eligible W unit")
