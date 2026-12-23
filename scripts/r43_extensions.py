"""Exploratory December 22 checks. Use the counted W runner and only its pinned inputs."""

import itertools
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import r43_event as event
import r43_tempo as tempo
import r43_trade as trade
import word_table_lane as lane
from r43_lock import seed

RULE = "a20d6315a1916202aff7a6df02421bcb1f326728114a72441fdc8caf40d86529"
BINDINGS = {
    "TP241-read": "6d328b20664f44b9a9feaffd165c5b743fe59860ba0f2fe20e65c3b077d28e5e",
    "TP241-mediator": "9d21187244d16880633fabae7cf92c21c99f9ea4318614cc403db3facc2e2d24",
    "TP243-bind": "714fb579e6082610ec91cdc2080b77d6dd589464d593814706b04b3a1fff3e23",
    "TP243-first": "9c2706ab21e7165e4fd2221f987903335c3f8911915e6de7da2d608e103b6c07",
    "TP243-second": "bda943cb00117d031900653f9ed4b8b74bc4d8f142f11bd33ea812f39dece9ec",
}
MAPPING = "31238ba3488636472995e2db95da116e6dd44420ed2fee45cfbe79e8051a8c58"
TOP = np.array(trade.ORDERS)[:, 0]
HIGH = {"anger", "fear"}
REF = {"joy", "sadness"}


def bound(base, name):
    path = base / (name + ".json")
    assert lane.pin(path) == BINDINGS[name]
    return lane.read(path)["result"]


def answers(p, stated):
    """Each answer leaves two possible rankings. A zero mass is a binding error."""
    mask = TOP == stated[:, :, None]
    assert np.all(mask.sum(2) == 2)
    restricted = mask * p
    mass = restricted.sum(2, keepdims=True)
    assert np.isfinite(mass).all() and (mass > 0).all()
    return mask / 2, restricted / mass


def pay(split, order):
    split = np.broadcast_to(split, (len(order), 3))
    return (np.stack((split, 3 - split), axis=1) * trade.WEIGHTS[order]).sum(2)


def objective(pts):
    return np.column_stack([pts.sum(1), pts.min(1)])


def paired(x, by):
    return [trade.stats(col, by) for col in x.T]


def disclosure(p, y, check):
    # Enumerate the possible top reports exactly. Average the lower payoff
    # AFTER scoring each split, before averaging over the answer noise.
    totals = {}
    for prob in (1.0, 0.9, 0.75):
        totals[prob] = np.zeros((3, len(y), 2))
    for pair in itertools.product(range(3), repeat=2):
        check()
        stated = np.broadcast_to(pair, y.shape)
        top, joint = answers(p, stated)
        vals = np.stack([objective(pay(trade.propose(x), y)) for x in (top, joint)])
        for prob, val in totals.items():
            mass = np.where(stated == TOP[y], prob, (1 - prob) / 2).prod(1)
            val[:2] += vals * mass[None, :, None]
            val[2] += mass[:, None]
    for val in totals.values():
        np.testing.assert_allclose(val[2], 1)
    return totals


def frontiers(y, actual):
    scores = np.stack([pay(s, y) for s in trade.SPLITS], axis=1)
    assert (scores == actual[:, None, :]).all(2).any(1).all()
    joint = scores.sum(2)
    best = joint.max(1)
    both = (scores > actual[:, None, :]).all(2).any(1)
    feasible = (scores >= actual[:, None, :]).all(2)
    safe = np.where(feasible, joint, -1).max(1)
    assert ((best >= safe) & (safe >= actual.sum(1))).all()
    return best, safe, both


def frequency(mask, by):
    hits = int(mask.sum())
    if min(hits, len(mask) - hits) < 11:
        return None
    return trade.stats(mask, by)


def trade_unit(root, name, check):
    base = root / "results"
    med = bound(base, "TP241-mediator")
    path = root / "TP241-forecasts.npz"
    assert lane.pin(path) == med["pin"] == bound(base, "TP241-read")["pin"]
    with np.load(path, allow_pickle=False) as z:
        mask = (z["actual"] >= 0).all(1)
        assert len(mask) == 396 and mask.sum() == 389 and trade.CUTS[-1] == "pre-offer"
        p, y, actual = z["p"][-1, mask], z["y"][mask], z["actual"][mask]
    assert p.shape == (389, 2, 6) and y.shape == actual.shape == (389, 2)
    assert (p > 0).all() and np.isfinite(p).all()
    np.testing.assert_allclose(p.sum(2), 1)
    by = trade.draws(len(y), name)
    ref = objective(actual)
    text = objective(pay(trade.propose(p), y))
    old = med["table"]["pre-offer"]
    np.testing.assert_allclose(text.mean(0), [old["sum"][0], old["low"][0]])
    np.testing.assert_allclose(ref.mean(0), [med["own"][0], med["ownLow"][0]])
    out = {
        "n": len(y),
        "forecasts": med["pin"],
        "actual": paired(ref, by),
        "text": paired(text, by),
    }
    if name == "TP241-frontier":
        check()
        known = objective(pay(trade.propose(np.eye(6)[y]), y))
        best, safe, both = frontiers(y, actual)
        safe_gain = safe - ref[:, 0]
        weak = safe_gain > 0
        assert np.all(~both | weak)
        out.update(
            known=paired(known, by),
            knownVsActual=paired(known - ref, by),
            knownVsText=paired(known - text, by),
            possibleGain=trade.stats(best - ref[:, 0], by),
            preservingGain=trade.stats(safe_gain, by),
            preservingShare=frequency(weak, by),
            bothGainShare=frequency(both, by)
            if int((weak & ~both).sum()) >= 11
            else None,
        )
    else:
        out["conditions"] = {}
        for prob, (top, joint, _) in disclosure(p, y, check).items():
            out["conditions"][str(prob)] = {
                "answers": paired(top, by),
                "combined": paired(joint, by),
                "answersVsActual": paired(top - ref, by),
                "combinedVsActual": paired(joint - ref, by),
                "answersVsText": paired(top - text, by),
                "combinedVsText": paired(joint - text, by),
                "combinedVsAnswers": paired(joint - top, by),
            }
    return out


def opening(text):
    """Apply the frozen TP243 conventions to the first sentence, without changing that splitter."""
    segments = []
    for line in text.splitlines():
        line = line.strip()
        if re.match(r"^(?:--(?:$|\s)|~{3,}|sent from my\b)", line, re.IGNORECASE):
            break
        if not line or re.match(
            r"^(?:[>:|#*={<>;]|\[\[(?:file|image|category):)", line, re.IGNORECASE
        ):
            continue
        line = re.sub(
            r"\[\[user(?: talk)?:.*$|\d\d:\d\d,\s+\d{1,2}\s+\w+\s+\d{4}.*$",
            "",
            line,
            flags=re.IGNORECASE,
        )
        for s in re.findall(r"[^.!?\n]+[.!?]*", line):
            size = len(re.findall(r"[^\W_]+(?:['’\-][^\W_]+)*", s))
            if size:
                segments.append((size, s.strip()[-1]))
    frozen = tempo.measure(text)
    if not segments:
        assert np.isnan(frozen).all()
        return None
    total = sum(x for x, _ in segments)
    endings = Counter(c for _, c in segments)
    n = len(segments)
    marked = (endings["."] + endings["!"]) / n
    np.testing.assert_allclose(
        frozen[[0, 2, 3]], [total / n, marked, np.log(total)], atol=1e-12
    )
    question = endings["?"] / n
    return total, segments[0][0], question, 1 - marked - question


def event_table(rows, unit, tag, check):
    paired_rows = {
        k: v for k, v in rows.items() if {lbl in HIGH for lbl, _ in v} == {False, True}
    }
    if len(paired_rows) < 11:
        return {"suppressed": True}
    if unit == "TP243-ends":
        # If either component has sparse positive support, suppress the
        # decomposition together because the parent coefficient is public.
        for i in range(2):
            for group in [HIGH, REF]:
                participants = sum(
                    any(k in group and v[i] > 1e-12 for k, v in items)
                    for items in paired_rows.values()
                )
                if participants < 11:
                    return {"suppressed": True}
        result = {}
        for i, key in enumerate(["question", "unmarked"]):
            check()
            result[key] = event.compare(
                paired_rows, i, HIGH, REF, np.random.default_rng(seed(unit + tag + key))
            )
        return result
    deltas = []
    for v in paired_rows.values():
        means = [
            np.mean([r for lbl, r in v if lbl in group], axis=0)
            for group in [HIGH, REF]
        ]
        deltas.append(means[0] - means[1])
    by = trade.draws(len(deltas), unit + tag)
    return {
        "writers": len(deltas),
        "reports": sum(map(len, paired_rows.values())),
        "breakShare": trade.stats(np.asarray(deltas)[:, 0], by),
        "cappedWords": trade.stats(np.asarray(deltas)[:, 1], by),
    }


def event_unit(w, root, unit, check, loader):
    base = root / "results"
    bind = bound(base, "TP243-bind")
    assert lane.pin(tempo.__file__) == bind["splitter"]
    path = w / "cards/TP185-bind/result.json"
    assert lane.pin(path) == MAPPING
    groups = lane.read(path)["groups"]
    table = {}
    for tag, source in zip(("first", "second"), loader(w), strict=True):
        parent = bound(base, "TP243-" + tag)
        assert bind[tag]["labels"] == Counter(y for _, y, _ in source)
        rows = defaultdict(list)
        for i, (key, y, text) in enumerate(source):
            if i % 200 == 0:
                check()
            label = y if tag == "first" else groups[y]["feeling"]
            if label not in HIGH | REF:
                continue
            features = opening(text)
            if features is None:
                continue
            total, first, question, unmarked = features
            if unit == "TP243-ends":
                rows[key].append(
                    (label, np.array([question, unmarked, 0, np.log(total)]))
                )
            elif total >= 20:
                rows[key].append((label, [float(first < 20), min(first, 20)]))
        obs = event_table(rows, unit, tag, check)
        if unit == "TP243-ends" and "suppressed" not in obs:
            old = parent["table"]["anger+fear minus joy+sadness / final"]
            assert all(
                (v["writers"], v["reports"]) == (old["writers"], old["reports"])
                for v in obs.values()
            )
            assert (
                abs(sum(v["estimate"][0] for v in obs.values()) + old["estimate"][0])
                < 1e-9
            )
        table[tag] = obs
    return {"table": table, "splitter": bind["splitter"], "mapping": MAPPING}


def fixture():
    combinations = np.array(list(itertools.product(range(6), repeat=2)))
    exact = np.eye(6)[combinations]
    chosen = trade.propose(exact)
    golden = pay(chosen, combinations)
    best, safe, both = frontiers(combinations, golden)
    assert not both.any() and np.array_equal(safe, golden.sum(1))
    for j, (l, r) in enumerate(combinations):
        # Scalar reference, independent of the vectorized utility code.
        seats = [trade.ORDERS[l], trade.ORDERS[r]]

        def points(v, seats=seats):
            return tuple(
                sum(
                    (5 - order.index(i)) * (3 - q if seat else q)
                    for i, q in enumerate(v)
                )
                for seat, order in enumerate(seats)
            )

        options = list(itertools.product(range(4), repeat=3))
        winner = max(options, key=lambda v: np.prod(points(v)))
        assert tuple(chosen[j]) == winner and tuple(golden[j]) == points(winner)
        assert best[j] == max(sum(points(v)) for v in options)
    flat = np.ones_like(exact) / 6
    out = disclosure(flat, combinations, lambda: None)
    for x, y, _ in out.values():
        np.testing.assert_allclose(x, y)
    guessed = answers(flat, TOP[combinations])[0]
    np.testing.assert_allclose(
        out[1.0][0], objective(pay(trade.propose(guessed), combinations))
    )
    soft = np.arange(1, 7, dtype=float) / 21
    pp = np.broadcast_to(soft, flat.shape)
    _, restricted = answers(pp, TOP[combinations])
    np.testing.assert_allclose(restricted.sum(2), 1)
    assert np.all((restricted > 0) == (TOP == TOP[combinations][:, :, None]))
    tempo.fixture()
    assert opening("> quoted line\n-- signed") is None
    np.testing.assert_allclose(opening("Why now? Yes! No mark"), [5, 2, 1 / 3, 1 / 3])
    assert opening("word " * 19 + ". last")[1] == 19
    assert opening("word " * 20 + "? last")[1] == 20
    assert opening("word " * 20 + "\n-- signed")[0] == 20
    assert opening("[[File:skip]]\nWhy?!\n> skip\nLine two.")[1] == 1
    for shift in [0.0, 0.2]:
        sample = {
            k: [
                ("anger", np.array([shift, 0.0, 0.0, k % 2])),
                ("joy", np.array([0.0, 0.0, 0.0, k % 3])),
            ]
            for k in range(40)
        }
        assert (
            abs(
                event.compare(sample, 0, HIGH, REF, np.random.default_rng(5))[
                    "estimate"
                ][0]
                - shift
            )
            < 1e-10
        )
    small = {i: [("fear", [1.0, 5]), ("joy", [0.0, 20])] for i in range(10)}
    assert event_table(small, "TP243-opening", "fixture", lambda: None) == {
        "suppressed": True
    }
    sample = {
        i: [("fear", [1.0, 5]), ("anger", [1.0, 9]), ("joy", [0.0, 20])]
        for i in range(40)
    }
    obs = event_table(sample, "TP243-opening", "fixture", lambda: None)
    assert obs["breakShare"][0] == 1 and obs["cappedWords"][0] == -13
    return len(combinations)


def calibration(check):
    count = fixture()
    levels = [0.0, 0.1, 0.25, 0.5]
    calls = {"top": np.zeros(4, int), "break": np.zeros(4, int)}
    n = 389

    def stat(delta, rng):
        # Multinomial over identical paired changes is exactly a resample
        # of dialogues (or writers), without expanding identical values.
        values, counts = np.unique(delta, return_counts=True)
        rep = (
            rng.multinomial(len(delta), counts / len(delta), 2000) @ values / len(delta)
        )
        return int(np.quantile(rep, 0.025) > 0)

    for j in range(20):
        check()
        g = np.random.default_rng(seed("TP241-243-check/" + str(j)))
        y = g.integers(0, 6, (n, 2))
        x, ref = g.integers(0, 3, (2, n, 2))

        def scores(z, y=y):
            return pay(trade.propose((TOP == z[:, :, None]) / 2), y).sum(1)

        reference = scores(ref)
        random_delta = g.integers(0, 2, (n, 2)) @ np.array([1, -1])
        u = g.random(n)
        for i, level in enumerate(levels):
            use = u < level
            diff = scores(np.where(use[:, None], TOP[y], x)) - reference
            calls["top"][i] += stat(diff, g)
            calls["break"][i] += stat(np.where(use, 1, random_delta), g)
    out = {
        "orderPairs": count,
        "levels": levels,
        "sets": 20,
        "perSet": n,
        "draws": 2000,
    }
    for k, a in calls.items():
        out[k] = {
            "calls": a.tolist(),
            "passed": bool(a[0] <= 2 and (np.diff(a) >= 0).all() and a[-1] > a[0]),
            "minimum": next(
                (
                    level
                    for level, v in zip(levels, a, strict=True)
                    if level > 0 and v >= 16
                ),
                None,
            ),
        }
    return out


def extension(w, root, name, check, loader):
    assert lane.pin(Path("docs/exchange/r43/dec21a/FOLLOWUPS_2026-12-22.md")) == RULE
    check()
    if name == "TP241-243-check":
        result = calibration(check)
    else:
        ctrl = lane.read(root / "results/TP241-243-check.json")
        assert ctrl["unit"] == "TP241-243-check" and ctrl["identity"] == "r43/dec21a"
        evidence = ctrl["result"]
        assert evidence["rule"] == RULE and evidence["orderPairs"] == 36
        gate = {"TP241-ask": "top", "TP243-opening": "break"}.get(name)
        if gate and not evidence[gate]["passed"]:
            result = {"closed": "control failed", "check": gate}
        elif name.startswith("TP241-"):
            result = trade_unit(root, name, check)
        else:
            result = event_unit(w, root, name, check, loader)
        result["controlPin"] = lane.pin(root / "results/TP241-243-check.json")
    check()
    return {**result, "rule": RULE}


if __name__ == "__main__":
    print(
        fixture(),
        "order pairs, declaration masks, exact frontiers and punctuation fixtures passed",
    )
