"""TP151. Forecast last-third suggestion uptake from the bound original session decisions."""

import hashlib
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin


def measure(week, check, halves=False, extra_shuffles=False):
    import op_own_choice as op

    test = lane.read(week / "week41/selftests/own_choice.json")
    require_pin(Path(op.__file__), test["sha256"])
    if not test["passed"]:
        raise ValueError("Own-choice selftest failed")
    cfg = lane.read(week.parent / "bench/two-day-input-config.json")
    roster = Path(cfg["rawRoster"]).resolve()
    root = roster.parent
    complete = root / "COMPLETE.json"
    require_pin(
        complete, "4e45e0ac03ad975abf29ee7e5f181bf87744801f82eaeb7f7310c9d4a27b24b2"
    )
    files = lane.read(complete)["outputs"]
    require_pin(roster, files["ROSTER.json"])
    raw = lane.read(roster)
    if (
        len(raw) != 1445
        or len({s["timestamp"] for s in raw}) != 1445
        or len({s["session"] for s in raw}) != 1445
    ):
        raise ValueError("Whole-session chronology differs")
    by = defaultdict(list)
    for session in raw:
        by[session["writer"]].append(session)
    genres = ["argumentative", "creative"]
    people, dims, choices, blocks = [], [], [], []
    half_by_writer = []
    counts = Counter()
    sessions = [0, 0]
    for i, (writer, items) in enumerate(sorted(by.items())):
        check()
        if halves:
            half_by_writer.append(
                hashlib.sha256(str(writer).encode("utf8")).digest()[-1] % 2
            )
        ordered = sorted(items, key=lambda item: item["timestamp"])
        cut = 2 * len(ordered) // 3
        for j, row in enumerate(ordered):
            held = int(j >= cut)
            sessions[held] += 1
            key = "evaluator/" + row["session"] + ".json"
            file = (root / key).resolve()
            if not file.is_relative_to(root / "evaluator"):
                raise ValueError("Session path differs")
            require_pin(file, files[key])
            used = set()
            for dec in lane.read(file):
                if dec["key"] in used or dec["source_sha256"] != row["source_sha256"]:
                    raise ValueError("Decision binding differs")
                used.add(dec["key"])
                action = dec["target"]["handling"]
                counts[action] += 1
                people.append(i)
                dims.append(genres.index(row["domain"]))
                choices.append(int(action in ("accept", "edit")))
                blocks.append(held)
    if len(by) != 61 or counts != {
        "accept": 9602,
        "edit": 3148,
        "ignore": 137,
        "dismiss": 4072,
    }:
        raise ValueError("The original 16,959-decision census differs")
    if extra_shuffles:
        parent = week / "cards/TP151-own/result.json"
        prior = lane.read(parent)
        if (
            prior["sourcePin"] != lane.pin(complete)
            or prior["operatorPin"] != test["sha256"]
        ):
            raise ValueError("Original source or choice operator differs")
        table = prior["table"]
        arrays = list(map(np.asarray, (people, dims, choices, blocks)))
        seed = [41, 151, 2]
        if halves:
            half_path = week / "cards/TP153-TP151-own/result.json"
            saved = lane.read(half_path)
            if (
                saved["parentPin"] != lane.pin(parent)
                or saved["operatorPin"] != test["sha256"]
            ):
                raise ValueError("Original writer halves do not bind")
            chosen = np.asarray(half_by_writer)[arrays[0]] == 0
            arrays = [a[chosen] for a in arrays]
            table = saved["halves"][0]
            parent = half_path
            seed = [41, 153, 151, 0, 2]
        return stranger_shuffles(op, arrays, parent, table, test["sha256"], seed, check)
    if halves:
        parent = week / "cards/TP151-own/result.json"
        prior = lane.read(parent)
        if prior["sourcePin"] != lane.pin(complete) or set(prior["rules"].values()) != {
            "met"
        }:
            raise ValueError("The eligible own-choice parent or its source differs")
        arrays = [np.asarray(v) for v in (people, dims, choices, blocks)]
        assignments = np.asarray(half_by_writer)[arrays[0]]
        tables = []
        for half in (0, 1):
            check()
            chosen = assignments == half
            result = op.run(*(a[chosen] for a in arrays), seed=41)
            tables.append(
                {
                    "sourceWriters": half_by_writer.count(half),
                    "counts": result["counts"],
                    "own_over_crowd": result["own_over_crowd"],
                    "own_over_stranger": result["own_over_stranger"],
                    "shuffles": result["shuffles"],
                }
            )
        return {
            "parentPin": lane.pin(parent),
            "operatorPin": test["sha256"],
            "halves": tables,
            "split": "Low bit of SHA-256 of the original UTF-8 writer key. All sessions stay with their writer.",
        }
    result = op.run(people, dims, choices, blocks, seed=41)
    rules = {}
    for kind in ("own_beats_crowd", "own_beats_stranger"):
        verdict = op.verdict(result, kind)["verdict"]
        rules[kind] = "met" if verdict == "met" else "descriptive"
    # Only the two main comparisons and aggregate genre rows leave the study.
    keep = (
        "counts",
        "loss",
        "own_over_crowd",
        "own_over_stranger",
        "specific_over_pooled",
        "by_dim",
        "shuffles",
        "a_hat",
    )
    return {
        "sourcePin": lane.pin(complete),
        "operatorPin": test["sha256"],
        "writers": len(by),
        "decisions": len(people),
        "sessions": sessions,
        "traceDecisions": int(np.sum(np.array(blocks) == 0)),
        "genres": genres,
        "handling": dict(counts),
        "table": {k: result[k] for k in keep},
        "rules": rules,
        "limit": "The last third rounds up separately for each writer using whole sessions and their original session timestamps. Accept and edit both count as uptake under the original baseline definition. Within-session clock irregularities do not affect the date split. The packet permits met or descriptive here. Uptake is one writing habit.",
    }


def stranger_shuffles(op, arrays, parent, table, operator_pin, seed, check):
    """Repeat the eligible stranger null with a separate deterministic stream."""
    ref = table["counts"]
    first = table["shuffles"]["own_beats_stranger"]
    if first["n"] != 200 or not 10 <= first["met"] <= 20:
        raise ValueError("Original stranger verdict does not qualify for more shuffles")
    people, dims, choices, blocks = arrays
    writers, people = np.unique(people, return_inverse=True)
    shape = (len(writers), ref["D"])
    cells = people * shape[1] + dims

    def counts(side, weights):
        take = blocks == side
        return np.bincount(
            cells[take], weights=weights[take], minlength=np.prod(shape)
        ).reshape(shape)

    n, hn = (counts(side, np.ones_like(choices)) for side in (0, 1))
    keep = (n.sum(axis=1) > 0) & (hn.sum(axis=1) > 0)
    k, hk = (counts(side, choices)[keep] for side in (0, 1))
    n, hn = n[keep], hn[keep]
    if (len(n), int(n.sum()), int(hn.sum())) != (
        ref["n_people"],
        ref["n_trace"],
        ref["n_heldout"],
    ):
        raise ValueError("Original held-out or trace counts differ")
    crowd = op._crowd(k, n)
    rng = np.random.default_rng(seed)
    passed = 0
    for _ in range(200):
        check()
        perm = rng.permutation(len(n))
        loss, _, _ = op._core(
            k[perm],
            n[perm],
            hk,
            hn,
            ref["a_grid"],
            ref["n_strangers"],
            ref["min_trace"],
            rng,
            fixed=(crowd[perm], ref["a_hat"]),
        )
        per = op._person_loss(loss, hn)
        delta = per["stranger_plus"] - per["own_plus"]
        half_width = 1.96 * delta.std(ddof=1) / np.sqrt(len(n))
        passed += (
            op._read(delta.mean() - half_width, delta.mean() + half_width, ref["m"])
            == "met"
        )
    return {
        "parentPin": lane.pin(parent),
        "operatorPin": operator_pin,
        "seed": seed,
        "people": len(n),
        "decisions": int(hn.sum()),
        "original": first,
        "second": {"n": 200, "met": int(passed)},
        "combined": {"n": 400, "met": first["met"] + int(passed)},
        "observed": table["own_over_stranger"],
        "limit": f"Additional permutations use the same {len(n)} eligible writers and the original fitted smoothing. No new writers entered the comparison.",
    }
