"""TP276 D4. Locked prompts only, no solution or later turn in a feature."""

import csv
import hashlib
import json
from collections import Counter

import numpy as np
import r45_sources as src
import r46_features as features
import r46_natural as natural
import r47_anchor_b as anchors
import r47_inquiry as q
import r47_prism as prism
import r47_survey as survey
import word_table_lane as lane
from r46_archive import staged
from r46_bind import key

PANEL = "TP276-tasks"


def render(menu):
    return "\n".join([*menu.context, *(k + " = " + v for k, v in menu.definitions)])


def questions(files, ref, check):
    csv.field_size_limit(32 * 1024 * 1024)
    groups = q.Joined()
    items = []
    for name, size in q.ROWS.items():
        h = hashlib.sha256()
        count = 0
        with files["raw/" + name + ".csv"].open(encoding="utf-8-sig", newline="") as f:
            for i, p in enumerate(csv.DictReader(f, strict=True)):
                if i % 256 == 0:
                    check()
                count += 1
                menu = q.visible(name, p)
                if name == "Logic-Q":
                    try:
                        q.key(name, p, menu)
                    except ValueError as e:
                        if str(e) == "no-askable-answer":
                            continue
                        raise
                groups.link(name, p, menu)
                h.update(
                    bytes.fromhex(
                        q.digest([i, menu.context, menu.choices, menu.definitions])
                    )
                )
                value = render(menu)
                assert value.strip()
                items.append((name, value))
        assert count == size and h.hexdigest() == ref["tables"][name]["inputs"]
    gids = [groups.find(i) for i in range(len(groups.parent))]
    assert q.digest(gids) == ref["groupPin"] and len(items) == len(gids) == 38878
    return [(label, text, g) for (label, text), g in zip(items, gids, strict=True)]


def prefixes(files, ref):
    data = json.loads(files["raw/lost_in_conversation.json"].read_bytes())
    projected = [q.portions(x) for x in data]
    assert q.prefix_audit(projected) == ref
    out = []
    groups = {}
    for x, (_, parts) in zip(data, projected, strict=True):
        if all(parts):
            g = groups.setdefault(key(parts[0]), len(groups))
            out.append((x["task"], parts[0], g))
    assert len(out) == 535 and len(groups) == 528
    assert {i for i, _, _ in out} == {
        "data2text",
        "math",
        "code",
        "database",
        "actions",
    }
    return out


def known(root, plan, texts, check, *, full=None):
    wanted = set(texts)
    seen = {}
    pins = {}

    def capture(name, entries, values, pin):
        assert values.shape == (len(entries), 38)
        pins[name + "-heads"] = pin
        for i, text in enumerate(entries):
            if text in wanted and text not in full:
                assert text in seen
                full[text] = values[i].copy()

    def retain(name, entries, values, pin):
        assert len(entries) == len(values) and values.shape[1] == 384
        pins[name] = pin
        for j, t in enumerate(entries):
            if t in wanted and t not in seen:
                seen[t] = values[j].copy()

    p, meta = anchors.get_table(
        root, plan, "dec28a-b14", "TP276-rooms-b", "TP276-rooms"
    )
    directions = anchors.direction(root, meta)
    # The small source table and its exact signed text order.
    from r46_targets import cheng
    from r47_room_inputs import assemble, sessions

    (f,) = src.checked("annomi-full-transcripts")
    groups = sessions(
        src.project(
            f, ["transcript_id", "utterance_id", "interlocutor", "utterance_text"]
        ),
        check,
    )
    pairs, counts = assemble(groups, [(a, b) for a, b, *_ in cheng("S3", check)])
    assert counts["order"] == meta["inputs"]["order"]
    keys = sorted(dict.fromkeys(s for row in pairs for s in row), key=len)
    assert natural.signature(keys, natural.CURRENT) == meta["base"]["ordered"]
    with np.load(p, allow_pickle=False) as z:
        retain("rooms", keys, z["base"], meta["base"]["inputs"])
        if full is not None:
            f = p.with_name("readings.npz")
            assert lane.pin(f) == meta["readings"]
            with np.load(f, allow_pickle=False) as g:
                capture("rooms", keys, g["glass"], meta["readings"])
    p, meta = anchors.get_table(root, plan, "dec28a-b10", "TP275-panels", prism.PANEL)
    f = next(p for p in src.checked("prism") if p.stem == "utterances")
    with f.open("rb") as fd:
        pairs, counts = prism.roster(map(json.loads, fd), check)
    assert counts["order"] == meta["inputs"]["order"]
    keys = sorted(dict.fromkeys(s for row in pairs for s in row), key=len)
    assert natural.signature(keys, natural.CURRENT) == meta["base"]["ordered"]
    with np.load(p, allow_pickle=False) as z:
        retain("prism", keys, z["base"], meta["base"]["inputs"])
        if full is not None:
            f = p.with_name("readings.npz")
            assert lane.pin(f) == meta["readings"]
            with np.load(f, allow_pickle=False) as g:
                capture("prism", keys, g["glass"], meta["readings"])
    del pairs, keys
    previous = root / "dec28a-b09/components/TP279-blind.json"
    assert lane.pin(previous) == plan["b09"]
    survey_record = lane.read(previous)["result"]
    f = root / "glass" / survey.PANEL / "inputs.npz"
    assert lane.pin(f) == survey_record["metadata"]["features"]
    rows, _ = survey.roster(staged("B1", plan["open"]["B1"]), check)
    keys = sorted(
        dict.fromkeys([*features.ANCHORS, *(s for item in rows for s in item)]), key=len
    )
    with np.load(f, allow_pickle=False) as z:
        assert (
            z["signature"].item()
            == survey_record["metadata"]["signature"]
            == natural.signature(keys, natural.CURRENT)
        )
        retain("survey", keys, z["base"], survey_record["metadata"]["features"])
        if full is not None:
            capture("survey", keys, z["glass"], survey_record["metadata"]["features"])
    del rows, keys
    old = root.parents[1] / "r46/dec26a"
    previous = old / "results/TP271-spark.json"
    assert lane.pin(previous) == prism.SOURCES["TP271-spark"]
    from r46_text import community, dice
    from r46_text import prism as first

    signature = natural.verified_producer(old)
    for name, make in [
        ("dices", dice),
        ("community", lambda: community(check)),
        ("prism", lambda: first(check)),
    ]:
        check()
        rows = make()[0]
        keys = sorted(
            dict.fromkeys([*features.ANCHORS, *(s for item in rows for s in item)]),
            key=len,
        )
        f = old / "glass" / name / "inputs.npz"
        prior = lane.read(previous)["result"]["panels"][name]["models"]
        assert (
            lane.pin(f) == prior["features"]
            and natural.signature(keys, signature) == prior["signature"]
        )
        with np.load(f, allow_pickle=False) as z:
            retain("old-" + name, keys, z["base"], prior["features"])
            if full is not None:
                capture("old-" + name, keys, z["glass"], prior["features"])
    return seen, pins, directions


def samples(values, task, group, guided, reference_groups):
    task = np.asarray(task)
    group = np.asarray(group)
    deterministic = np.isin(task, ["code", "math", "database"])
    arms = {}
    for name, which in [*((n, task == n) for n in q.ROWS), ("Lost", deterministic)]:
        assert which.any()
        codes = np.unique(group[which], return_inverse=True)[1]
        guest = (
            np.unique(reference_groups, return_inverse=True)[1] + int(codes.max()) + 1
        )
        arms[name] = (
            np.r_[values[which], guided],
            np.r_[np.ones(which.sum()), np.zeros(len(guided))],
            np.r_[codes, guest],
        )
    for name, positive in [
        ("Lost-internal", deterministic),
        ("Lost-actions", task == "actions"),
    ]:
        use = positive | (task == "data2text")
        arms[name] = (values[use], positive[use].astype(float), group[use])
    return arms


def run(root, plan, check, *, audit=False):
    assert plan["phase"] == "objective" and plan["units"] == ["TP276-anchors"]
    folder = root / plan["block"]
    parent = root / "dec28a-b15"
    assert lane.pin(parent / "components/TP276-anchors.json") == plan["b15"]
    earlier = lane.read(parent / "components/TP276-anchors.json")["result"]
    ref = parent / "D4-design.npz"
    assert lane.pin(ref) == earlier["comparisons"]["D4-design"]["pin"]
    with np.load(ref, allow_pickle=False) as z:
        guide = z["y"] == 0
        values, ref_groups = z["x"][guide], z["g"][guide]
    bind = root / "dec28a-b03/components/TP279-bind.json"
    assert lane.pin(bind) == plan["b03"]["TP279-bind"]
    binding = lane.read(bind)["result"]["quest"]
    assert binding["eligible"]
    check()
    tasks = questions(staged("B4", plan["open"]["B4"]), binding, check)
    original = lane.read(root / "results/TP279-bind.json")["result"]["prefix"]
    tasks.extend(prefixes(staged("B3", plan["open"]["B3"]), original))
    names, texts, groups = zip(*tasks, strict=True)
    keys = sorted(dict.fromkeys(texts), key=len)
    cache, pins, directions = known(root, plan, keys, check)
    meta = {
        "rows": len(texts),
        "unique": len(keys),
        "cached": len(cache),
        "types": dict(Counter(names)),
        "order": q.digest(texts),
    }
    dest = root / "glass" / PANEL
    if not audit:
        dest.mkdir(parents=True, exist_ok=True)
        if not (dest / "roster.json").exists():
            lane.write(dest / "roster.json", meta)
    assert lane.read(dest / "roster.json") == meta
    check()
    w = root.parents[1] / "week-20261129"
    order = [(s, s) for s in texts]
    _, details = natural.encode_pairs(
        w, root, dest, PANEL, order, check, (cache, pins), audit=audit
    )
    del _
    assert details["fresh"] == len(keys) - len(cache)
    with np.load(dest / "inputs.npz", allow_pickle=False) as z:
        opening = (z["base"].astype(float) @ directions[3])[z["indices"][:, 0]]
    arms = samples(opening, names, groups, values, ref_groups)
    scores = {}
    for label, parts in arms.items():
        x, y, g = parts
        f = folder / (label + ".npz")
        if not audit and not f.exists():
            features.batchwrite(f, x=x, y=y, g=g)
        with np.load(f, allow_pickle=False) as z:
            assert all(
                np.array_equal(z[k], v)
                for k, v in zip(("x", "y", "g"), parts, strict=True)
            )
        if audit:
            continue
        scores[label] = {
            "pin": lane.pin(f),
            "roster": len(g),
            **anchors.estimate(x, y, g, "D4-" + label, check),
        }
    return {
        "inputs": meta,
        "base": details,
        "comparisons": scores,
        "prior": plan["b15"],
        "protocol": plan["audit"],
        "primary": False,
    }
