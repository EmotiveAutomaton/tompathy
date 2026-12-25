"""Verify cached layers without evaluating another encoder or moving any private rows."""

import hashlib
import json
import os
import re
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r45_lock import seed
from r45_tp258_wiki import AW, openings

HOST = "W"
NEEDS = ("TP258-wiki",)


def verify(root, receipt, model, ids, check):
    tag_dir = root / "258-wiki"
    code = lane.read(root / "dec23a-w12/plan.json")["scripts"]["r45_tp258_wiki.py"]
    assert code == lane.pin(Path(__file__).with_name("r45_tp258_wiki.py"))
    audit = {}
    for tag, t in receipt["encoders"].items():
        descriptor = model[tag]
        assert descriptor["weights"] == t["model"]
        binding = hashlib.sha256(
            (code + receipt["order"] + descriptor["manifest"]).encode()
        ).hexdigest()
        pins = []
        for i in range(0, len(ids), 8):
            if i % 80 == 0:
                check()
            f = tag_dir / tag / f"{i:06}.npz"
            part = ids[i : i + 8]
            with np.load(f, allow_pickle=False) as batch:
                values = batch["values"]
                assert values.shape == (
                    len(part),
                    2,
                    descriptor["depth"],
                    descriptor["width"],
                )
                assert np.isfinite(values).all()
                assert np.array_equal(part, batch["ids"])
                assert (
                    batch["identity"].item() == binding
                    and batch["delta"].item() == t["delta"]
                )
            pins.append(lane.pin(f))
        pin = hashlib.sha256("".join(pins).encode()).hexdigest()
        assert len(pins) == t["batches"] and pin == t["pin"]
        audit[tag] = {"batches": len(pins), "pin": pin}
    return audit


def run(w, root, check):
    receipt = lane.read(root / "results/TP258-wiki.json")["result"]
    info = lane.read(root / "results/TP258-bind.json")["result"]["encoders"]
    rows = openings(check)
    ids = [r[0] for r in rows]
    assert len(ids) == len(set(ids)) == receipt["n"] == 3428
    assert (
        hashlib.sha256(json.dumps(rows, ensure_ascii=False).encode()).hexdigest()
        == receipt["order"]
    )
    audit = verify(root, receipt, info, ids, check)
    name = "conversations-gone-awry-corpus"
    path = (
        Path(os.environ["SOUNDING_LINE_DATA_ROOT"])
        / "open"
        / name
        / "raw"
        / (name + ".zip")
    )
    assert lane.pin(path) == AW
    history = defaultdict(list)
    selected = set(ids)
    with zipfile.ZipFile(path) as archive:
        labels = {
            k: v["conversation_has_personal_attack"]
            for k, v in json.loads(archive.read(name + "/conversations.json")).items()
            if k in selected
        }
        with archive.open(name + "/utterances.jsonl") as f:
            for i, u in enumerate(map(json.loads, f)):
                if i % 500 == 0:
                    check()
                key = u["conversation_id"]
                if key in selected and not u["meta"]["is_section_header"]:
                    history[key].append((u["timestamp"], i, u["speaker"], u["text"]))
    plain = []
    targets = []
    splits = []
    kept = []
    people = [set(), set()]
    folds = [set() for _ in range(5)]
    for i in range(0, len(rows), 2):
        first, second = rows[i : i + 2]
        assert first[1] == second[1]
        y = [labels[k[0]] for k in (first, second)]
        if not all(isinstance(t, (bool, int)) for t in y) or set(y) != {0, 1}:
            continue
        fold = seed("TP258:wiki:pair:" + first[1]) % 5
        x = []
        for row, positive in zip((first, second), y):
            turns = sorted(history[row[0]])[:2]
            assert tuple(q[3] for q in turns) == tuple(row[2:])
            for turn in turns:
                people[int(positive)].add(turn[2])
                folds[fold].add(turn[2])
            counts = [np.log1p(len(q[3].split())) for q in turns]
            words = [
                len(
                    re.findall(
                        r"\b(?:please|thanks?|sorry|happy|appreciate|understand|respect)\b",
                        q[3],
                        re.IGNORECASE,
                    )
                )
                for q in turns
            ]
            delay = (
                np.nan
                if any(q[0] is None for q in turns)
                else np.log1p(float(turns[1][0]) - float(turns[0][0]))
            )
            x.append([*counts, abs(counts[0] - counts[1]), *words, delay])
        kept.append(i)
        plain.append(np.subtract(*x))
        targets.append(int(y[0]))
        splits.append(fold)
    counts = [len(u) for u in people]
    if min(counts) < 11 or min(map(len, folds)) < 11:
        return {
            "eligible": False,
            "audit": audit,
            "reason": "No release at contributor floor",
        }
    x = np.array(plain)
    if not np.isfinite(x[:, -1]).all():
        x = x[:, :-1]
    assert np.isfinite(x).all()
    shared = len({s for u in folds for s in u if sum(s in v for v in folds) > 1})
    p = root / "wiki-pair-keys.npz"
    with p.open("xb") as f:
        np.savez(
            f, order=receipt["order"], indices=kept, plain=x, y=targets, fold=splits
        )
    return {
        "eligible": True,
        "audit": audit,
        "pairs": len(kept),
        "excluded": len(rows) // 2 - len(kept),
        "speakerMin": min(counts),
        "uniqueSpeakers": len(people[0] | people[1]),
        "shared": shared if shared >= 11 else None,
        "delay": x.shape[1] == 6,
        "foldSizes": np.bincount(splits).tolist(),
        "pin": lane.pin(p),
    }
