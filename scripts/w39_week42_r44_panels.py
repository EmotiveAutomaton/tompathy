"""TP186 and TP188. Held event and ISEAR forecasts only, no encoder calls."""
import csv
import time

import numpy as np
from scipy.special import expit

import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_nulls import heads
from w39_cards import CHANNELS
from w39_event import RATINGS
from w39_week42_event_plain import half_mask
from w39_week42_r44_bind import digest
from w39_week42_r44_ranking import KIND, PINS, rating, rotations_for, verify_heads
from w39_week42_r44_strength import BLOCKS, first_panel, operator
from w39_week42_topup_isear import original_heads, targets


def onlooker_rows(week, ids, binding):
    import pandas as pd
    raw = week.parent/"readers/data/crowd-enVent2023/corpus/crowd-enVent_validation.tsv"
    require_pin(raw, binding["pins"]["source"])
    frame = pd.read_csv(raw, sep="\t", quoting=csv.QUOTE_NONE, dtype=str,
                        usecols=["text_id"]+RATINGS, keep_default_na=False)
    keys = frame.groupby("text_id").size()
    if not binding["matched"] or len(keys) != 1200 or not keys.eq(5).all():
        raise ValueError("Onlooker binding failed")
    means = frame[RATINGS].apply(pd.to_numeric, errors="coerce").groupby(frame.text_id).mean()
    lookup = {k:i for i,k in enumerate(ids)}
    index = np.array([lookup[digest("R37:23:envent:"+s)] for s in means.index])
    if len(set(index)) != 1200:
        raise ValueError("Duplicate onlooker events")
    return index, means.to_numpy()


def events(week, on, check):
    from rapid_inputs import key
    from rapid_outside import FROZEN, SOURCE, TP28
    from tompathy_engine.eval.readers.tp36 import verify_order
    from tompathy_engine.eval.readers.tp39 import saved

    bind = lane.read(week/"cards/TP186-bind/result.json")
    ids, labels, who, _, length = first_panel(week)
    carry = week/"copies/carry"
    for file in ("envent-ids.npy", "envent-mark.npz"):
        require_pin(carry/file, bind["pins"][file])
    if not np.array_equal(ids, np.load(carry/"envent-ids.npy", allow_pickle=False)):
        raise ValueError("Event vector order differs")
    with np.load(carry/"envent-mark.npz", allow_pickle=False) as f:
        x, ch, scores = f["x"], f["channels"], f["scores"]
    q = week.parents[1]/lane.read(week.parent/"week-20261122/Q21-transfer.json")["mirror"]
    require_pin(q/"envent-ten.npz", PINS["../week-20261122/jobs/Q21/envent-ten.npz"])
    with np.load(q/"envent-ten.npz", allow_pickle=False) as f:
        ten = f["ten"]
    verify_heads(x, ch, scores, ten, [*CHANNELS[:8], CHANNELS[9]])
    source = week.parents[1]/FROZEN
    require_pin(source/"receipt.json", SOURCE)
    with np.load(saved(source,"envent-profile-forecasts.npz",lane.read(source/"receipt.json")), allow_pickle=False) as f:
        orig = f["ids"].astype(str)
    index = {key("envent",k):i for i,k in enumerate(orig)}
    if set(ids) != set(index):
        raise ValueError("TP28 event population changed")
    folder = week.parent/"nine-channel/tp28-a"
    require_pin(folder/"receipt.json", TP28)
    path = saved(folder,"envent/scores.npz",lane.read(folder/"receipt.json"))
    verify_order(path, orig)
    with np.load(path, allow_pickle=False) as f:
        tags = f["scores"][[index[k] for k in ids]]
    _, mapped, w, b, _ = original_heads(week)
    if not np.allclose(expit(x@w.T+b),tags,rtol=0,atol=1e-5):
        raise ValueError("Saved tags do not match vectors")
    with np.load(week/"copies/events.npz", allow_pickle=False) as f:
        blocks = dict(ratings=f["Y"],plain=np.column_stack((length,f["B"][:,0])),
                      channel=ten,need=tags[:,mapped])
    if on:
        ix, readers = onlooker_rows(week, ids, bind)
        blocks = {k:z[ix] for k,z in blocks.items()}
        blocks["readers"] = readers
        labels, who, x = labels[ix], who[ix], x[ix]
    check()
    return labels, who, blocks, x, w[mapped], b[mapped]


def second(week, check, plain):
    from w39_week42_topup_bindings import isear_rows
    root = week.parent/"person-teacher"
    bind = lane.read(week/"cards/TP175-bind/result.json")
    parent = lane.read(week/"cards/TP175-event/result.json")["pins"]
    groups = lane.read(week/"cards/TP185-bind/result.json")["groups"]
    meta, texts = root/"cb/isear-meta.json", root/"cb/isear.json"
    require_pin(meta,bind["sourcePin"])
    require_pin(texts,parent["reports"])
    records, roster = isear_rows(meta), lane.read(texts)
    ids = [r[0] for r in records]
    if len(ids)!=7666 or ids != [z["id"] for z in roster]:
        raise ValueError("ISEAR roster mismatch")
    length = np.log([len(z["text"].split()) for z in roster])
    people = np.array([r[1] for r in records])
    labels = np.array([groups[r[2]]["feeling"] for r in records])
    y = targets([r[3:] for r in records])
    _, mapped, w, b, theta = original_heads(week)
    vectors, scores, pins = [], [], []
    for i in range(0,len(ids),128):
        check()
        name = f"{i:07d}.npz"
        path = week/"cards/TP175-event/vectors"/name
        prior = root/"cb/frozen-b/isear"/name
        require_pin(prior,bind["frozenBatchPins"][name])
        pins.append(lane.pin(path))
        with np.load(path,allow_pickle=False) as a, np.load(prior,allow_pickle=False) as f:
            if not all(np.array_equal(z["ids"],ids[i:i+128]) for z in (a,f)):
                raise ValueError("ISEAR alignment changed")
            vectors.append(a["vectors"])
            scores.append(f["values"])
    x, z = np.vstack(vectors), np.vstack(scores)
    if lane.string_pin("|".join(pins)) != parent["batchManifest"] or not np.isfinite(length).all():
        raise ValueError("Invalid ISEAR inputs")
    channel = np.column_stack((z[:,19:],expit(x.astype(float)@theta[:-1]+theta[-1])))
    if not plain:
        return labels, people, y[:,2], length, x, channel
    from cb_features import saved_feature_values
    from w39_week42_pleasantness import AUDIT
    require_pin(root/"Q18-transfer-a.json", AUDIT)
    proof = lane.read(root/"Q18-transfer-a.json")
    inventory = week.parents[1]/proof["inventory"]
    require_pin(inventory,proof["inventoryPin"])
    manifest = lane.read(inventory)
    vals = []
    for i,k in enumerate(ids):
        if i%128 == 0:
            check()
        file = f"B/row-{i:06d}.json"
        path = week.parents[1]/proof["mirror"]/file
        require_pin(path,manifest[file])
        row = lane.read(path)
        if row["id"]!=k or row["index"]!=i or row["binding"]["inputPin"]!=parent["reports"]:
            raise ValueError("Q18 order mismatch")
        vals.append(saved_feature_values(row)[0])
    blocks = dict(ratings=y,plain=np.column_stack((length,vals)),channel=channel,need=z[:,mapped])
    return labels, people, blocks, x, w[mapped], b[mapped]


def intensity(week, name, op, check):
    cal = week/"cards/TP188-cal-second/result.json"
    proof = lane.read(cal)
    require_pin(week/"cards/TP188-build/result.json",proof["pins"]["build"])
    if not all(proof["foundAtPointThree"].values()) or proof["operator"] != BLOCKS:
        raise ValueError("Unqualified intensity simulation")
    f, people, y, length, x, ten = second(week, check, False)
    model = week.parent/"week-20261122/TP58-candidate-b/payload/models/channels.npz"
    require_pin(model,lane.read(week/"cards/TP188-build/result.json")["channelHead"])
    with np.load(model,allow_pickle=False) as z:
        params = z["parameters"]
        if not np.array_equal(z["active"],np.arange(9)):
            raise ValueError("Channel order differs")
    weights, bias = params[:-1].T,params[-1]
    if not np.allclose(expit(x@weights.T+bias),ten[:,:9],atol=1e-5,rtol=0):
        raise ValueError("Channel vectors differ")
    halves = name == "TP188-halves-second"
    kinds = ["anger","fear","sadness","shame","disgust"] if halves else [name.split("-")[1]]
    panels = []
    for k in kinds:
        j = CHANNELS.index(KIND[k])
        mask = (f==k) & np.isfinite(y)
        if mask.sum()!=lane.read(week/"cards/TP188-build/result.json")["shapes"]["second"][k]["events"]:
            raise ValueError("Intensity denominator changed")
        rot = rotations_for(x[mask],weights,bias,[j],check)[j]
        for h in ([0,1] if halves else [None]):
            use = half_mask(people,h)
            part = mask & use
            check()
            result = rating(op,y[part],ten[part],length[part],people[part],j,rot[:,use[mask]],None)
            panels.append(dict(feeling=k,half=h,events=int(part.sum()),result=result))
    return dict(panels=panels,calibration=lane.pin(cal),margin=proof["margin"],
                limit="Stored intensity direction unknown. No decision.")


def measure(week, name, dest, check):
    start = time.monotonic()
    op, qualification = operator(week,"workstation")
    info = dict(operator=BLOCKS,qualification=qualification)
    if name.startswith("TP188-"):
        return dict(intensity(week,name,op,check),**info,seconds=time.monotonic()-start)
    ablate = name == "TP186-on-without"
    on = name == "TP186-on" or ablate
    other = name == "TP186-second"
    cal = week/"cards/TP186-cal-full/result.json"
    proof = lane.read(cal)
    require_pin(week/"cards/TP186-bind/result.json",proof["pins"]["bind"])
    if proof["pins"]["operator"] != BLOCKS or proof["state"]!="complete":
        raise ValueError("Calibration mismatch")
    if on:
        ext = week/"cards/TP186-cal-on/result.json"
        require_pin(cal,lane.read(ext)["jointRun"])
        info["onCalibration"] = lane.pin(ext)
    f, who, blocks, x, w, b = second(week,check,True) if other else events(week,on,check)
    labels, idx = np.unique(f,return_inverse=True)
    if len(labels)!=(7 if other else 13):
        raise ValueError("Feeling roster differs")
    y = np.eye(len(labels))[idx]
    base = ["ratings","readers","plain"] if on else ["ratings","plain"]
    if ablate:
        parent = week/"cards/TP186-on/result.json"
        require_pin(parent,"78504e9c188d49bb44651f52e45a656b02250434627c4f5795534717292dacc7")
        info["parentPin"] = lane.pin(parent)
        base.remove("readers")
        blocks.pop("readers")
        if len(who)!=1200 or len(set(who))!=1200 or base!=["ratings","plain"]:
            raise ValueError("Different matched cohort or nuisance controls")
    steps = [("need_after_all",["channel"],["need"])]
    if not on:
        steps.insert(0,("need_after_plain",[],["need"]))
    design = "ON" if on else "full"
    margins = {z[1]:float(z[3]) for line in proof["notes"] if
               (z:=line.split("\t"))[0]=="# "+design and z[2]=="m_kind"}
    if set(margins)!={s[0] for s in steps}:
        raise ValueError("Missing calibration margin")
    rot = np.empty((200,len(x),17))
    for i in range(200):
        if i%5==0:
            check()
        rot[i] = expit(x@heads(w,"TP161","rot",i).T+b)
    panels = []
    for h in ([0,1] if name=="TP186-full-halves" else [None]):
        mask = half_mask(who,h)
        check()
        result = op.run(y[mask],{k:z[mask] for k,z in blocks.items()},who[mask],base,steps,
                        rot={"need":rot if h is None else rot[:,mask]},n_folds=5,B=2000,n_shuffle=200,seed=0)
        panel = dict(half=h,events=int(mask.sum()),writers=len(np.unique(who[mask])),
                     void=result["void"],reason=result["reason"])
        if not result["void"]:
            panel["steps"] = {k:dict(gain=z["mean_gain"],shuffles=z["shuffles"],
                                     margin=None if other or ablate else margins[k]) for k,z in result["steps"].items()}
        if on and not ablate:
            panel["decision"] = op.verdict(result,"adds",m=margins["need_after_all"],
                                            step="need_after_all",group="all")
        lane.write(dest/("panel-"+str(h)+".json"),panel)
        panels.append(panel)
    return dict(info,panels=panels,calibration=lane.pin(cal),seconds=time.monotonic()-start,
                plain="Log words and saved reader B pleasantness.",labels=labels.tolist(),
                limit="Only the matched onlooker design can return a decision.")
