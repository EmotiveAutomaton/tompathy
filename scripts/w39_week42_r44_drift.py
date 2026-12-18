"""TP193-drift. Read a complete, immutable priority prefix without touching Q85."""
import gzip
import hashlib
import json
import time

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin

ROSTER = "43a56d1fb27b9912ef94959cbcdbb6a22a259c0dd7b44eb8ce784699661c49ab"
PREFIX = 138829 + 138


def links(values):
    centered = values - values.mean(axis=0)
    lengths = np.linalg.norm(centered, axis=0)
    denom = lengths[:-1]*lengths[-1]
    return np.divide(centered[:, :-1].T @ centered[:, -1], denom,
                     out=np.full(len(denom), np.nan), where=denom > 1e-12)


def repeatability(matrix):
    """Subtract each split's common link. Compare like writers and tags across splits."""
    z = np.asarray(matrix, float)
    if z.ndim != 3 or z.shape[1] != 4:
        raise ValueError("Expected writer by four splits by tag")
    summaries = []
    for j in range(z.shape[-1]):
        panel = z[:, :, j]
        panel = panel[np.isfinite(panel).all(axis=1)]
        if len(panel) < 11:
            summaries.append(dict(writers=len(panel), dated=None, alternating=None, gap=None))
            continue
        z0 = panel-panel.mean(axis=0)
        a = links(z0[:, :2])[0]
        b = links(z0[:, 2:])[0]
        clean = lambda x: float(x) if np.isfinite(x) else None
        summaries.append(dict(writers=len(panel), dated=clean(a), alternating=clean(b),
                              gap=clean(a-b), means=panel.mean(axis=0).tolist()))
    return summaries


def prefix(week, check):
    roster = week/"week42/rosters/blogs-852.jsonl.gz"
    require_pin(roster, ROSTER)
    with gzip.open(roster,"rt",encoding="utf8") as f:
        wanted = {json.loads(line)["id"] for line in f}
    if len(wanted) != 138829:
        raise ValueError("Priority roster mismatch")
    folder = week/"jobs/Q85/hs/B-features"
    protocol = lane.read(folder/"protocol.json")
    original = week/"jobs/Q85/B-features/protocol.json"
    require_pin(original,"fbb438dcac163f028d0ded85e5717c0e29ca84f80519a567514895b3ddae5e4e")
    if protocol != dict(lane.read(original), inputPin=lane.read(folder.parent/"input-binding.json")["orderPin"]):
        raise ValueError("Changed reader protocol")
    carry = lane.read(folder/"carry.json")
    old_pin, new_pin = lane.pin(original), lane.pin(folder/"protocol.json")
    if (carry["rows"], carry["protocolPin"], carry["newProtocolPin"]) != (153, old_pin, new_pin):
        raise ValueError("Unbound protocol handoff")
    digest = hashlib.sha256()
    seen, scores = set(), {}
    with (folder/"rows.jsonl").open("rb") as f:
        for i in range(PREFIX):
            if i%2000 == 0:
                check()
            line = f.readline()
            if not line.endswith(b"\n"):
                raise ValueError("Incomplete priority prefix")
            digest.update(line)
            row = json.loads(line)
            if row["index"] != i or row["binding"] != (old_pin if i < 153 else new_pin):
                raise ValueError("Q85 index or protocol changed")
            k = row["id"]
            if k in seen:
                raise ValueError("Repeated answer")
            seen.add(k)
            if k in wanted:
                a = row["values"]
                if a is not None and (not isinstance(a, list) or len(a) != 8 or
                                      any(type(value) is not int for value in a)):
                    raise ValueError("Invalid Q85 answer vector")
                if a is not None and len(a) == 8 and np.isfinite(float(a[0])):
                    scores[k] = float(a[0])
    if not wanted <= seen:
        raise ValueError("Priority coverage incomplete")
    return wanted, scores, digest.hexdigest()


def measure(week, check):
    from w39_leg40_slopes import ORDER_PIN
    from w39_week41_atlas import Q57
    from tompathy_engine.packs.trigger import TAGS
    start = time.monotonic()
    wanted, scores, pin = prefix(week,check)
    q = week/"jobs/Q57"
    require_pin(q/"done.json",Q57)
    receipt = lane.read(q/"done.json")
    require_pin(q/"opening-keys.json",receipt["orderPin"])
    binding = dict(lane.read(q/"opening-keys.json"))
    if len(binding)!=138833 or not wanted <= binding.keys():
        raise ValueError("Original roster differs")
    tags = {}
    for file, sha in receipt["batches"].items():
        check()
        path = q/"batches"/file
        require_pin(path,sha)
        with np.load(path,allow_pickle=False) as f:
            for key,row in zip(f["id"].tolist(),f["tags"],strict=True):
                if key in tags or len(row)!=19 or not np.isfinite(row).all():
                    raise ValueError("Invalid tag panel")
                tags[key] = row
    order = week/"copies/blog-order.json"
    require_pin(order,ORDER_PIN)
    groups = order.parent/lane.read(order)["file"]
    require_pin(groups,lane.read(order)["pin"])
    counts, matched, rows = 0, 0, []
    with gzip.open(groups,"rt",encoding="utf8") as stream:
        for keys in map(json.loads,stream):
            ids = [k for k in keys if k in wanted]
            if not ids:
                continue
            counts += 1
            matched += len(ids)
            valid = [k for k in ids if k in scores]
            if len(valid)<40:
                continue
            check()
            a = np.array([np.r_[tags[binding[k]],scores[k]] for k in valid])
            mid = len(a)//2
            rows.append([links(z) for z in (a[:mid],a[mid:],a[::2],a[1::2])])
    if counts!=852 or matched!=len(wanted):
        raise ValueError("Different writer roster")
    labels = ["acceptance" if k=="belonging" else k for k in TAGS]
    return dict(writers=counts,eligible=len(rows),valid=len(scores),prefixRows=PREFIX,prefixPin=pin,
                rosterPin=ROSTER,results=dict(zip(labels,repeatability(rows),strict=True)),
                seconds=time.monotonic()-start,
                limit="Reader pleasantness only. Order preserved after excluding invalid readings.")
