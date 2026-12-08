"""TP139. Openness and five need readings on the original changed, recalled sentences."""

import json
from pathlib import Path

import numpy as np
import word_table_lane as lane
from day_need import NEEDS as CODES
from rapid_gpu import require_pin
from rapid_marks import digest
from tompathy_engine.packs.trigger import TAG_MAP_V2, TAGS
from w39_rosters import Q30_PIN


def story_roster(week):
    q = week.parent / "day-20261128/archive-b/jobs/Q30"
    require_pin(q / "receipt.json", Q30_PIN)
    files = lane.read(q / "receipt.json")["artifacts"]
    require_pin(q / "stories.json", files["stories.json"])
    full = lane.read(q / "stories.json")
    owners, who = np.unique([s["writer"] for s in full], return_inverse=True)
    labels = np.asarray([s["openness"] for s in full], float)
    minimum = np.full(len(owners), np.inf)
    maximum = -minimum.copy()
    np.minimum.at(minimum, who, labels)
    np.maximum.at(maximum, who, labels)
    consistent = np.isfinite(minimum) & (minimum == maximum)
    if (len(full), len(owners), int(consistent.sum())) != (2779, 2662, 2589):
        raise ValueError("The original stable-openness roster differs")
    return q, files, full, owners, who, minimum, consistent


def panel(week, check, *, include_alignment=False):
    q, files, full, owners, who, minimum, consistent = story_roster(week)
    sizes = [s["n"] for s in full]
    sentence_who = np.repeat(who, sizes)
    ids = [digest(f"{s['id']}:{j}") for s in full for j in range(s["n"])]
    if len(ids) != 49395 or len(set(ids)) != len(ids):
        raise ValueError("The Q30 sentence census differs")
    changed = []
    for f in sorted((q / "sentence").glob("from-*.json")):
        check()
        require_pin(f, files["sentence/" + f.name])
        for row in lane.read(f):
            if row["id"] != ids[len(changed)]:
                raise ValueError("Original change decisions are out of order")
            changed.append(bool(row["values"] and row["values"]["change"] is True))
    changed = np.array(changed, bool)
    if changed.shape != (len(ids),) or changed.sum() != 25910:
        raise ValueError("The registered set of changed sentences differs")

    offset, vectors, tags = 0, [], []
    for f in sorted((q / "frozen").glob("from-*.npz")):
        check()
        require_pin(f, files["frozen/" + f.name])
        with np.load(f, allow_pickle=False) as d:
            n = len(d["id"])
            if d["id"].tolist() != ids[offset : offset + n]:
                raise ValueError("Frozen sentence identity differs")
            selected = changed[offset : offset + n]
            vectors.append(d["x"][selected])
            tags.append(d["tags"][selected])
            offset += n
    if offset != len(ids):
        raise ValueError("Incomplete frozen sentence coverage")
    x, probs = np.concatenate(vectors), np.concatenate(tags)
    input_receipts = {"Q30": Q30_PIN}
    combined_ids = [s["id"] for s in full] + ids
    q37 = week / "jobs/Q37s"
    rec = lane.read(q37 / "done.json")
    input_receipts["Q37s"] = lane.pin(q37 / "done.json")
    values, offset = [], 0
    for name, pin in sorted(rec["batches"].items()):
        check()
        f = q37 / "batches" / name
        require_pin(f, pin)
        with np.load(f, allow_pickle=False) as d:
            n = len(d["id"])
            if d["id"].tolist() != combined_ids[offset : offset + n]:
                raise ValueError(
                    "Worry is not in the original story and sentence order"
                )
            values.append(d["worry"].reshape(n))
            offset += n
    if offset != len(combined_ids) or rec["storyRows"] != len(full):
        raise ValueError("Incomplete worry coverage")
    worry = np.concatenate(values)[len(full) :][changed]
    if not all(np.isfinite(a).all() for a in (x, probs, worry)) or probs.shape != (
        25910,
        19,
    ):
        raise ValueError("Invalid saved readings")
    need_names = ["competence", "respect", "belonging", "meaning"]
    groups = [
        np.array([TAG_MAP_V2.get(t) == tag_group for t in TAGS])
        for tag_group in ("N1", "N4", "N3", "N2")
    ]
    marks = {
        "tags": np.column_stack([*[probs[:, g].mean(axis=1) for g in groups], worry])
    }
    selected_ids = np.asarray(ids)[changed]
    for role, job in (("B", "Q43"), ("W", "G20")):
        d = week / "jobs" / job
        rec = lane.read(d / "done.json")
        require_pin(d / "rows.jsonl", rec["rowsPin"])
        input_receipts[job] = lane.pin(d / "done.json")
        codes = []
        with (d / "rows.jsonl").open(encoding="utf8") as f:
            for expected, row in zip(selected_ids, map(json.loads, f), strict=True):
                if expected != row["id"]:
                    raise ValueError("Changed sentence and need mark identities differ")
                answer = row["values"][role + "-need"]
                codes.append(
                    -1 if answer is None else list(CODES).index(answer["need"])
                )
        codes = np.asarray(codes)
        available = (codes >= 0) & (codes != list(CODES).index("none"))
        needs = np.column_stack(
            [codes == list(CODES).index(k) for k in need_names]
        ).astype(float)
        needs[~available] = np.nan
        marks[role] = np.column_stack((needs, worry))
    who = sentence_who[changed]
    has_target = consistent[who]
    seen, person = np.unique(who[has_target], return_inverse=True)
    result = (
        x[has_target],
        person,
        minimum[seen, None],
        {k: m[has_target] for k, m in marks.items()},
        {
            "sourceReceipts": input_receipts,
            "stories": len(full),
            "allWriters": len(owners),
            "stableOpennessWriters": int(consistent.sum()),
            "changedSentences": len(who),
            "eligibleChangedSentences": int(has_target.sum()),
            "eligibleChangedWriters": len(seen),
        },
    )
    if include_alignment:
        return (*result, selected_ids[has_target], probs[has_target])
    return result


def rotation_vectors(week, texts, ids, component, weights, bias, expected, check):
    from scipy.special import expit
    from w39_frozen import REG
    from w39_leg40_vectors import save_batch
    from w39_week41_trait_rotations import cpu_encoder

    models = week.parent / "week-20261122/models"
    registry = models.parent / "registration.json"
    require_pin(registry, REG)
    pins = lane.read(registry)["models"]
    files = [f for f in pins if f.startswith(component + "/")]
    if not files:
        raise ValueError("Missing registered encoder")
    for f in files:
        check()
        require_pin(models / f, pins[f])
    folder = week / "week41/rotation-inputs" / ("recalled-changed-" + component)
    folder.mkdir(exist_ok=True, parents=True)
    encode = None
    vectors = []
    worst = 0.0
    for start in range(0, len(ids), 100):
        check()
        keys = ids[start : start + 100]
        path = folder / f"from-{start:05}.npz"
        if not path.exists():
            if encode is None:
                encode = cpu_encoder(models / component, check)
            block = encode([texts[k] for k in keys])
            save_batch(path, id=keys, x=block, registration=np.asarray(REG))
        with np.load(path, allow_pickle=False) as z:
            if str(z["registration"]) != REG or not np.array_equal(keys, z["id"]):
                raise ValueError("Misaligned story encoder batch")
            block = z["x"]
        raw = block @ weights.T + bias
        predicted = expit(raw) if component == "need" else raw
        gap = float(np.max(np.abs(predicted - expected[start : start + len(keys)])))
        if not np.isfinite(gap) or gap > 1e-4:
            raise ValueError(
                f"Original {component} outputs differ in batch {start}: {gap}"
            )
        worst = max(worst, gap)
        vectors.append(block)
    return np.concatenate(vectors), worst


def rotations(week, name, check):
    import op_trait_need as op
    from rapid_nulls import heads
    from scipy.special import expit
    from w39_frozen import REG
    from w39_rosters import marked

    role = name.rsplit("-", 1)[1]
    parent = week / "cards/TP139-stories/result.json"
    previous = lane.read(parent)
    require_pin(Path(op.__file__), previous["operatorPin"])
    test = lane.read(week / "week41/selftests/trait_need.json")
    if not test["passed"] or test["sha256"] != previous["operatorPin"]:
        raise ValueError("Trait operator differs")
    x, person, traits, marks, census, ids, probabilities = panel(
        week, check, include_alignment=True
    )
    if any(previous.get(k) != value for k, value in census.items()):
        raise ValueError("Source bindings differ from the original Openness panel")
    eligible = set(ids)
    rows = [r for r in marked(week, check) if r["id"] in eligible]
    if [r["id"] for r in rows] != ids.tolist():
        raise ValueError("Changed, recalled sentences differ from the registered order")
    texts = {r["id"]: r["text"] for r in rows}
    models = week.parent / "week-20261122/models"
    registry = models.parent / "registration.json"
    require_pin(registry, REG)
    pins = lane.read(registry)["models"]
    require_pin(models / "worry.npz", pins["worry.npz"])
    with np.load(models / "worry.npz", allow_pickle=False) as z:
        ww, wb = z["weights"].reshape(1, -1), z["bias"].reshape(-1)
    values = marks[role]
    worry, wg = rotation_vectors(
        week, texts, ids, "worry", ww, wb, values[:, -1:], check
    )
    joint = ww
    tag_gap = None
    if role == "tags":
        require_pin(models / "tags.npz", pins["tags.npz"])
        with np.load(models / "tags.npz", allow_pickle=False) as z:
            tw, tb = z["weights"], z["bias"]
        tag_x, tag_gap = rotation_vectors(
            week, texts, ids, "need", tw, tb, probabilities, check
        )
        joint = np.vstack([ww, tw])
        groups = [
            np.array([TAG_MAP_V2.get(t) == g for t in TAGS])
            for g in ("N1", "N4", "N3", "N2")
        ]

    def contrast(draw):
        result = op.run(
            x,
            person,
            traits,
            marks=draw,
            pairing=(0,),
            k=16,
            direct=True,
            B=1,
            n_perm=1,
            n_shuffle=0,
            seed=41,
            trait_names=["Openness"],
            need_names=["Competence", "Respect", "Belonging", "Meaning", "Stress"],
        )
        if result["void"]:
            raise ValueError("A required story route is void")
        pair = [result[r]["contrast"][0] for r in ("topic", "direct")]
        if not np.isfinite(pair).all():
            raise ValueError("Incomplete Openness comparison")
        return pair

    actual = contrast(values)
    saved = [
        previous["panels"][role][r]["contrast"]["estimate"] for r in ("topic", "direct")
    ]
    if not np.allclose(actual, saved, atol=1e-10, rtol=0):
        raise ValueError("Original Openness comparisons do not reproduce")
    parent_pin = lane.pin(parent)
    folder = week / "cards" / name
    draws = []
    for i in range(200):
        check()
        path = folder / f"draw-{i:03}.json"
        if not path.exists():
            directions = heads(joint, "TP159-TP139-stories", "rot", i)
            shifted = values.copy()
            shifted[:, -1] = (worry @ directions[:1].T + wb).ravel()
            if role == "tags":
                prob = expit(tag_x @ directions[1:].T + tb)
                shifted[:, :4] = np.column_stack([prob[:, g].mean(1) for g in groups])
            lane.write(
                path,
                {
                    "draw": i,
                    "parentPin": parent_pin,
                    "role": role,
                    "pair": contrast(shifted),
                },
            )
        item = lane.read(path)
        if (item["draw"], item["parentPin"], item["role"]) != (i, parent_pin, role):
            raise ValueError("Different saved story rotation")
        draws.append(item["pair"])
        lane.write(
            folder / "progress.json", {"role": role, "rotations": i + 1, "total": 200}
        )
    a = np.asarray(draws)
    if a.shape != (200, 2) or not np.isfinite(a).all():
        raise ValueError("Incomplete story rotation band")
    return {
        **census,
        "role": role,
        "parentPin": parent_pin,
        "operatorPin": previous["operatorPin"],
        "draws": 200,
        "routes": {
            r: {
                "observed": actual[j],
                "band": np.quantile(a[:, j], [0.025, 0.975]).tolist(),
            }
            for j, r in enumerate(("topic", "direct"))
        },
        "maxWorryDifference": wg,
        "maxTagDifference": tag_gap,
        "limit": "One self-reported trait. Reader marks stay fixed when only the worry head rotates. The tag panel rotates worry and tag heads together on their original encoders.",
    }


def measure(week, check):
    import op_trait_need as op

    test = lane.read(week / "week41/selftests/trait_need.json")
    require_pin(Path(op.__file__), test["sha256"])
    if not test["passed"]:
        raise ValueError("Trait–need operator failed its constructed test")
    x, who, traits, marks, census = panel(week, check)
    out = week / "cards/TP139-stories"
    panels = {}
    for role in ("B", "W", "tags"):
        check()
        path = out / (role + ".json")
        if not path.exists():
            result = op.run(
                x,
                who,
                traits,
                marks=marks[role],
                pairing=(0,),
                k=16,
                direct=True,
                seed=41,
                trait_names=["Openness"],
                need_names=["Competence", "Respect", "Belonging", "Meaning", "Stress"],
            )
            if result["void"]:
                raise ValueError(
                    "Openness row unexpectedly unavailable: " + str(result["reason"])
                )
            routes = {}
            for route in ("topic", "direct"):
                z = result[route]
                routes[route] = {
                    "contrast": z["release5"][0],
                    "cells": z["release25"],
                    "shuffle": z["shuffles"]["pair_0"],
                    "operatorVerdict": op.verdict(result, "pair_0", route=route),
                }
            lane.write(
                path,
                {
                    "routes": routes,
                    "sources": census["sourceReceipts"],
                    "op": test["sha256"],
                    "role": role,
                },
            )
        data = lane.read(path)
        if (data["op"], data["sources"], data["role"]) != (
            test["sha256"],
            census["sourceReceipts"],
            role,
        ):
            raise ValueError("A saved study arm has different sources")
        panels[role] = data["routes"]
    return {
        **census,
        "operatorPin": test["sha256"],
        "panels": panels,
        "limit": "One trait was measured. The four competing needs include the trained worry score. Head-dependent interpretations await rotation controls. Recalled events and change-marked sentences condition the comparison.",
    }
