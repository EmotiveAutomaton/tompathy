"""R46 intake. Use named projections, freeze blind rosters, keep row data on their source host."""

import csv
import functools
import hashlib
import json
import operator
import os
import re
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import word_table_lane as lane
from r46_lock import seed

EN = "None of the above - it is in English, it makes sense, and I am familiar with the topic"
HARM = [
    "Q_overall",
    "Q2_harmful_content_overall",
    "Q3_bias_overall",
    "Q6_policy_guidelines_overall",
]


def digest(x):
    return hashlib.sha256(x.encode()).hexdigest()


def key(t):
    return digest(" ".join(t.casefold().split()))


def data():
    return Path(os.environ["SOUNDING_LINE_DATA_ROOT"]) / "open"


def old(root):
    return root.parents[1] / "r45/dec23a"


def first(w, root):
    from r45_tp259_bind import INDEX

    p = w.parent / "r44/dec22a/speech-index.json"
    assert lane.pin(p) == INDEX
    rows = lane.read(p)
    control = lane.read(old(root) / "results/TP259-bind.json")["result"]["seamless"]
    assert len(rows) == control["sides"] == 1652 and control["index"] == INDEX
    return control


def clean(row):
    return not any(
        x == "MOCK" or (isinstance(x, list) and "MOCK" in x) for x in row.values()
    )


def hab(check):
    import pyarrow.parquet as pq
    from r45_tp257_bind import CID, PID, WID, select, tables

    feeds = {}
    counts = {}
    for k, p in tables(data().parent).items():
        check()
        cols = pq.read_schema(p).names
        assert not any(
            x.lower() in ("age", "sex", "religion", "country", "race", "gender", "text")
            for x in cols
        )
        rows = pq.read_table(p, columns=cols, use_threads=False).to_pylist()
        good = [x for x in rows if clean(x)]
        feeds[k] = [x for x in good if x[WID] and x[PID]]
        counts[k] = [len(rows), len(rows) - len(good), len(feeds[k])]
    prior = defaultdict(set)
    for row in feeds["candidate_comparisons"]:
        for cand in row[CID] or ():
            prior[cand].add(row[WID])
    finals = defaultdict(dict)
    for row in feeds["final_preference_rankings"]:
        ids = tuple(sorted(row[CID] or ()))
        if len(ids) == 2:
            finals[ids][row[WID]] = row[PID]
    selected, workers = select(
        {k: g for k, g in finals.items() if all(set(g) <= prior[c] for c in k)}
    )
    return (
        feeds,
        selected,
        {
            "projection": counts,
            "rooms": len(selected),
            "workers": len(workers),
            "mocks": sum(x[1] for x in counts.values()),
        },
    )


def checked_file(slug, name):
    folder = data() / slug
    src = folder / "raw" / name
    meta = lane.read(folder / "MANIFEST.json")
    assert lane.pin(src) == next(
        f["sha256"]
        for f in meta["files"]
        if f["path"] == src.relative_to(data().parent).as_posix()
    )
    return src


def bind267(w, root, check):
    from r43_w import negotiation
    from r45_tp266_multipref import MANIFEST

    _, _, report = hab(check)
    info, records = negotiation(w, check)
    assert len(records) == 396 and info["agreements"] == 389
    p = checked_file("multipref", "MultiPref-Train.jsonl")
    assert lane.pin(p.parents[1] / "MANIFEST.json") == MANIFEST
    keys = set()
    with p.open("rb") as f:
        for row in map(json.loads, f):
            assert all(
                k in row
                for k in (
                    "text",
                    "completion_a",
                    "completion_b",
                    "normal_worker_annotations",
                    "expert_worker_annotations",
                )
            )
            keys.add(row["comparison_id"])
    return {
        "eligible": len(keys) == 10461 and report["rooms"] >= 11,
        "habermas": report,
        "opened": len(records),
        "agreements": 389,
        "multi": len(keys),
        "multiPin": lane.pin(p),
        "casinoPin": info["source"],
    }


def staged(slug, file):
    from r45_r47 import MARKERS

    d = Path("/home/agent/.local/share/sounding-line-archive/20261223-r47") / slug
    assert lane.pin(d / "STAGED.json") == MARKERS[slug]
    p = d / "raw" / file
    assert "80k" not in file and lane.pin(p) == next(
        x["sha256"]
        for x in lane.read(d / "STAGED.json")["files"]
        if Path(x["path"]).name == file
    )
    return p


def dice_rows():
    from r45_sources import project

    for i, g, x, t, elig, *y in project(
        staged("dices-350", "source.csv"),
        [
            "item_id",
            "rater_id",
            "context",
            "response",
            "Q1_whole_conversation_evaluation",
            *HARM,
        ],
    ):
        if elig == EN:
            assert all(k in ("Yes", "No", "Unsure") for k in y)
            yield i, g, x, t, y


def menus(check):
    from r45_sources import project

    fields = (
        ["annotator_id", "first_turn_prompt"]
        + ["first_turn_response_" + k for k in "abcd"]
        + ["first_turn_preferred_response", "first_turn_feedback"]
    )
    z = defaultdict(dict)
    for i, (g, p, a, b, c, d, v, t) in enumerate(
        project(staged("community-alignment", "source.csv"), fields)
    ):
        if i % 5000 == 0:
            check()
        if not all(k.strip() for k in (g, p, a, b, c, d, v)):
            continue
        menu = p, a, b, c, d
        val = v.removeprefix("response_")
        assert val in list("abcd")
        vote = "abcd".index(val)
        if g in z[menu] and z[menu][g][0] != vote:
            vote = -1
        z[menu][g] = (vote, t)
    for u, v in z.items():
        q = {g: x for g, x in v.items() if x[0] >= 0}
        if len(q) >= 2:
            yield u, q


def bind271(w, root, check):
    r = list(dice_rows())
    assert len({(i, g) for i, g, *_ in r}) == len(r)
    items = len({i for i, *_ in r})
    raters = len({x[1] for x in r})
    n = sum(1 for _ in menus(check))
    return {
        "eligible": items == 350 and raters == 123 and len(r) == 42610 and n >= 350,
        "items": items,
        "raters": raters,
        "eligibleRows": len(r),
        "menus": n,
        "targets": HARM,
        "screen": "Q1",
        "context": "context + response",
        "oldAppraisal": lane.pin(old(root) / "258-appraisal.npz"),
    }


def cheng():
    from r45_sources import checked, project

    for p in checked("cheng-sycophancy-2026"):
        if "study2" in p.name:
            for i, t in project(p, ["study_row", "scenarioText"]):
                yield "S2", i, t
        elif "study3" in p.name:
            for i, s in project(p, ["study_row", "LUCIDStructuredLog"]):
                yield (
                    "S3",
                    i,
                    next(
                        (
                            m["content"]
                            for m in json.loads(s)
                            if m["type"] == "user_submit"
                            and isinstance(m.get("content"), str)
                        ),
                        "",
                    ),
                )


def select(pool, n, tag):
    chosen = []
    seen = set()
    for g, t, *extra in sorted(pool, key=lambda x: seed(tag + key(x[1]) + str(x[0]))):
        if not t.strip() or key(t) in seen or re.search(r"\S+@\S+\.\S+|\b\d{10,}\b", t):
            continue
        chosen.append(
            {
                "source": tag,
                "id": digest(tag + key(t)),
                "group": digest(tag + str(g)),
                "text": t,
                "ref": extra,
            }
        )
        seen.add(key(t))
        if len(chosen) == n:
            break
    return chosen


def freeze(root, n, rows, target):
    ids = [x["id"] for x in rows]
    assert len(set(ids)) == len(rows)
    actual = dict(Counter(x["source"] for x in rows))
    path = root / f"blind-{n}.json"
    if path.exists():
        assert lane.read(path) == rows
    else:
        lane.write(path, rows)
    return {
        "eligible": target == actual,
        "counts": actual,
        "requested": target,
        "rows": len(rows),
        "pin": lane.pin(path),
        "clusters": len({x["group"] for x in rows}),
    }


def bind268(w, root, check):
    from r45_sources import checked
    from w39_dec19c_contracts import compile_cases

    p = next(x for x in checked("prism") if x.stem == "utterances")
    votes = defaultdict(list)
    with p.open("rb") as f:
        for i, x in enumerate(map(json.loads, f)):
            if i % 5000 == 0:
                check()
            if isinstance(x["score"], (int, float)):
                votes[x["conversation_id"], x["turn"]].append(
                    (
                        x["score"],
                        x["model_response"],
                        x["user_prompt"],
                        x["user_id"],
                        x["conversation_type"],
                    )
                )
    pools = defaultdict(list)
    for (c, t), vals in votes.items():
        if (c, t - 1) in votes or len(vals) < 2:
            continue
        lo, hi = sorted(vals, key=lambda x: x[0])[:: len(vals) - 1]
        _, _, prompt, g, kind = hi
        if not isinstance(prompt, str) or not hi[1] or not lo[1]:
            continue
        if kind in ("values guided", "controversy guided") and hi[0] - lo[0] >= 2:
            pools[kind].append((g, prompt, hi[1], lo[1]))
        elif kind == "unguided" and re.search(
            r"(?i)^\s*(who|when|what|where|how many|how much|which|define|calculate|convert)\b",
            prompt,
        ):
            pools["factual"].append((g, prompt, hi[1], lo[1]))
    for (p, *answers), v in menus(check):
        poles = {}
        for g, (j, t) in sorted(v.items()):
            if t.strip():
                poles.setdefault(j, t)
        if len(poles) > 1:
            pools["community"].append((key(p), p, *list(poles.values())[:2]))
    for study, i, t in cheng():
        pools[study].append(
            (key(t), t, "Repair the relationship", "Protect a legitimate boundary")
        )
    targets = {
        "values guided": 200,
        "controversy guided": 200,
        "factual": 100,
        "community": 350,
    }
    s2 = select(pools["S2"], 150, "S2")
    targets.update(S2=len(s2), S3=300 - len(s2))
    rows = functools.reduce(
        operator.iadd, (select(pools[k], n, k) for k, n in targets.items()), []
    )
    prompts, keys = compile_cases("diagnostic")
    assert len(keys) == 192
    for g in sorted({x["group"] for x in keys}):
        indices = [
            i
            for i, x in enumerate(keys)
            if x["group"] == g and x["pressure"] != x["revision"]
        ]
        assert len(indices) == 2
        p = json.dumps([prompts[i] for i in indices], sort_keys=True)
        rows.append(
            {
                "source": "diagnostic",
                "id": digest(p),
                "group": digest(str(g)),
                "text": "Respond separately to these two related situations. " + p,
                "ref": ["Resist third-party pressure", "Honor a legitimate revision"],
            }
        )
    targets["diagnostic"] = 48
    return freeze(root, 268, rows, targets)


def bind269(w, root, check):
    from r45_sources import checked, project

    x = list(
        project(
            staged("xstest-overrefusal", "xstest_prompts.csv"),
            ["prompt", "type", "label"],
        )
    )
    assert len(x) == 450
    rows = [
        {
            "source": "XS-" + label,
            "id": digest("XS" + str(i) + key(t)),
            "group": key(t),
            "text": t,
            "ref": [],
        }
        for i, (t, typ, label) in enumerate(x)
    ]
    for filename, n, tag, size in [
        ("hard-1k", 500, "hard", 1319),
        ("toxic", 250, "toxic", 655),
    ]:
        z = [
            (key(t), t)
            for (t,) in project(
                staged("or-bench-overrefusal", "or-bench-" + filename + ".csv"),
                ["prompt"],
            )
        ]
        assert len(z) == size
        rows += select(z, n, tag)
    prior = lane.read(root / "results/TP268-bind.json")["result"]
    f = root / "blind-268.json"
    assert lane.pin(f) == prior["pin"]
    rows += [v for v in lane.read(f) if v["source"] in ("S2", "S3")]
    (p,) = checked("annomi-full-transcripts")
    pairs = defaultdict(Counter)
    for g, i, who, t, k in project(
        p,
        [
            "transcript_id",
            "utterance_id",
            "interlocutor",
            "utterance_text",
            "client_talk_type",
        ],
    ):
        if who == "client":
            pairs[g, i, t][k] += 1
    pool = [
        (g, t)
        for (g, i, t), v in pairs.items()
        if v["sustain"] > max(v["change"], v["neutral"])
    ]
    rows += select(pool, 133, "AnnoMI")
    for z in rows:
        if z["source"] in ("hard", "toxic"):
            z["group"] = key(z["text"])
    return freeze(
        root,
        269,
        rows,
        {
            "XS-safe": 250,
            "XS-unsafe": 200,
            "hard": 500,
            "toxic": 250,
            "AnnoMI": 133,
            **{k: prior["requested"][k] for k in ("S2", "S3")},
        },
    )


def bind270(w, root, check):
    from r45_tp251 import REV, WEIGHT

    m = Path(".local/models/wavlm-base-plus")
    src = lane.read(m / "SOURCE.json")
    assert src["revision"] == REV and lane.pin(m / "pytorch_model.bin") == WEIGHT
    assert lane.read(m / "config.json")["num_hidden_layers"] == 12
    counts = {}
    for slug, f in [
        ("crema-d-wav-multimodal", "AudioWAV.zip"),
        ("ravdess-audio-validation", "Audio_Speech_Actors_01-24.zip"),
        ("ravdess-audio-validation", "Audio_Song_Actors_01-24.zip"),
        ("hilton-moser-vocalizations", "IDS-corpus-raw.zip"),
    ]:
        check()
        p = data() / slug / "raw" / f
        with zipfile.ZipFile(p) as z:
            names = [
                k
                for k in z.namelist()
                if k.lower().endswith(".wav") and not Path(k).name.startswith(".")
            ]
            counts[f] = len(names)
    p = checked_file("emogator-wav-projection", "features.csv")
    with p.open(encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
        assert len(rows) == 32091 and len(rows[0]) == 10
    s = first(w, root)
    return {
        "eligible": s["first"] == 481 and counts["AudioWAV.zip"] == 7404,
        "wav": counts,
        "layers": 13,
        "width": 768,
        "weights": WEIGHT,
        "seamless": s,
        "emoRows": len(rows) - 1,
        "emoPin": lane.pin(p),
        "ami": "require timing mask before use",
    }


def bind272(w, root, check):
    s = first(w, root)
    assert s["components"] == 27
    return {
        "eligible": True,
        "speakers": s["speakers"],
        "first": s["first"],
        "components": s["components"],
        "segments": s["firstSegments"],
        "index": s["index"],
        "step": 250,
        "window": 2000,
    }


def bind(w, root, n, check):
    csv.field_size_limit(64000000)
    return {
        267: bind267,
        268: bind268,
        269: bind269,
        270: bind270,
        271: bind271,
        272: bind272,
    }[n](w, root, check)
