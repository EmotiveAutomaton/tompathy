"""TP247 one-shot replication. The local preparation step has no connection to Spark."""

import json
import zipfile
from bisect import bisect_right
from pathlib import Path

import numpy as np
import word_table_lane as lane


def seal(exchange, private, close):
    # Called only on the workstation after the closing exchange. Return hashes only.
    receipt = exchange / "r43/dec21a/results/A.json"
    report = exchange / "r48/R43-A.md"
    if not all(p.is_file() for p in (report, receipt, close)):
        raise ValueError("R43-A and verified R43 closure required")
    anchor = lane.read(private / "dec21a-g02-reconciliation.json")
    audit = lane.read(private / "dec21a-g02-verified.json")
    record = lane.read(receipt)
    assert audit["ok"] and not audit["running"]
    assert audit["released"]["owner"] == audit["launch"]["owner"]
    assert audit["results"]["A"][1] == anchor["source"] == record["sourceReceiptPin"]
    assert record["unit"] == "A" and record["aggregate"]["rows"] == 158929
    assert anchor["prefixes"]["158929"]["pin"] == record["aggregate"]["rowsPin"]
    return {
        "source": anchor["source"],
        "close": lane.pin(close),
        "report": lane.pin(report),
    }


def check_release(old, proof):
    if (
        not isinstance(proof, dict)
        or set(proof) != {"close", "report", "source"}
        or not all(len(h) == 64 for h in proof.values())
    ):
        raise ValueError("No local closure proof")
    f = old / "dec21a-g02"
    release = lane.read(f / "released.json")
    assert release["owner"] == lane.read(f / "launch.json")["owner"]
    p = old / "results/A.json"
    assert lane.pin(p) == proof["source"]
    x = lane.read(p)
    assert x["owner"] == release["owner"] and x["block"] == "dec21a-g02"
    assert x["result"]["rows"] == 158929
    return x["result"]


def replicate(w, root, check, proof):
    import r44_text as rules
    from day_archive_jobs import AREA, FILES, WIKI
    from r44_cal import receipt, standard
    from r44_test import interval
    from w39_event import FEATURES
    from w39_week41_gpu import talk_reader_key

    old = w.parent / "r43/dec21a"
    source = check_release(old, proof)
    assert lane.pin(Path(rules.__file__)) == receipt(root, "TP247-bind")["rule"]
    assert (
        receipt(root, "TP247-cal")["passNull"]
        and receipt(root, "TP247-cal")["passDose"]
    )
    path = old / "reader/A/arm/rows.jsonl"
    assert lane.pin(path) == source["rowsPin"]
    a, v = rules.ordered(root)
    keys = {}
    assert lane.pin(AREA / WIKI) == FILES[WIKI]
    with (
        zipfile.ZipFile(AREA / WIKI) as z,
        z.open("wiki-corpus/utterances.jsonl") as stream,
    ):
        for i, row in enumerate(map(json.loads, stream)):
            if i % 10000 == 0:
                check()
            keys[talk_reader_key(row["id"])] = i
    assert len(keys) == 391294
    known = np.isfinite(v)
    fresh = np.full(len(v), np.nan)
    seen = set()
    with path.open("rb") as f:
        for row in map(json.loads, f):
            k = keys[row["id"]]
            assert k not in seen and not known[k]
            seen.add(k)
            if row["values"] is not None:
                fresh[k] = row["values"][FEATURES.index("pleasantness")]
    assert len(seen) == 158929 and np.isfinite(fresh).sum() == source["valid"]
    t, u, p = a["t"], a["u"], a["p"]
    trajectory = a["ten"][:, 5]
    writers = {}
    for i in np.argsort(t, kind="stable"):
        writers.setdefault(u[i], []).append(i)
    top = {k: np.quantile(trajectory[ix], 0.8) for k, ix in writers.items()}
    rows = []
    # The original evaluation conversations plus the disjoint conversation
    # partition, with only valid direct reply edges newly covered by A.
    for k in np.intersect1d(
        np.r_[a["e"], a["other"]], np.flatnonzero(np.isfinite(fresh))
    ):
        i = p[k]
        if t[i] >= t[k] or trajectory[i] < top[u[i]]:
            continue
        s = writers[u[i]]
        b = bisect_right(s, t[k], key=t.__getitem__)
        if (
            b == len(s)
            or t[s[b]] - t[k] > 604800
            or (b + 1 < len(s) and t[s[b]] == t[s[b + 1]])
        ):
            continue
        rows.append((i, k, s[b], int(p[i] >= 0 and u[p[i]] == u[k])))
    if not rows:
        return {"eligible": False}
    i, k, j, s = np.asarray(rows).T
    texts = rules.read_text(set(k) | set(j), check)
    import re

    classes = np.array(
        [
            rules.label(texts[t])
            if texts[o].strip() and not re.search(rules.QUOTE, texts[o])
            else "X"
            for t, o in zip(k, j, strict=True)
        ]
    )
    out = {}
    for letter in "RH":
        n = len(set(u[i[classes == letter]]))
        out[letter] = [int(sum(classes == letter)), n] if n >= 11 else None
    if not all(v and v[0] >= 150 and v[1] >= 80 for v in out.values()):
        return {"eligible": False, "counts": out}
    ok = np.isin(classes, ["R", "H"])
    x = np.column_stack(
        [
            classes == "R",
            np.ones(len(i)),
            trajectory[i],
            fresh[k],
            np.log1p([len(rules.clean(texts[q]).split()) for q in k]),
            s,
            np.log1p(t[j] - t[k]),
        ]
    )[ok]
    x[:, 2:] = standard(x[:, 2:])
    return {
        "eligible": True,
        "counts": out,
        "estimate": interval(
            x, trajectory[j[ok]], u[i[ok]], "TP247-reserve-A", sign=-1
        ),
        "proof": proof,
    }
