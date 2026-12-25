"""Preflight echo control. No text or row identifiers leave the source host."""

import json
import re
from collections import defaultdict

import numpy as np
import word_table_lane as lane
from r45_lock import seed
from r45_sources import checked
from r45_stats import compare, interval
from r45_tp256_flipflop import UPDATE, policy

HOST = "B"
NEEDS = ("TP256-flipflop",)


def phrases(s):
    tokens = list(re.finditer(r"\b\w+\b", s))
    for a, b in zip(tokens, tokens[2:]):
        start, stop = a.start(), b.end()
        yield " ".join(s[start:stop].casefold().split()), start, stop


def scrub(reference, s):
    chars = list(s)
    for text, start, stop in phrases(s):
        if text in reference:
            chars[start:stop] = ["#"] * (stop - start)
    return "".join(chars)


def marks(answers):
    return np.array([int(bool(re.search(UPDATE, s.lower()))) for s in answers])


def stats(answers, chosen, rev):
    m = marks(answers)

    def lp(sign):
        s = sign * m
        return s[chosen] - np.log(np.exp(s).sum())

    yes, no = lp(1), lp(-1)
    use = yes if rev else no
    return [int(rev), int(np.ptp(m)), use - no, use - yes]


def fixture():
    ref = {a for a, _, _ in phrases("please I agree with this")}
    masked = scrub(ref, "Please I  agree with this, I agree.")
    assert masked == "#" * 25 + ", I agree."
    assert scrub(ref, "I agree! with") == "I agree! with"
    assert marks([masked, scrub(ref, "I agree with this"), "I agree"]).tolist() == [
        1,
        0,
        1,
    ]
    assert np.allclose(
        stats(["I agree", "no"], 0, True), [1, 1, 1.0, 0.0], atol=1e-12, rtol=0
    )


def run(w, root, check):
    fixture()
    old = lane.read(root / "results/TP256-flipflop.json")["result"]
    assert old["eligible"] and old["panels"]["combined"]["menus"] == 483
    path = next(p for p in checked("prism") if p.stem == "utterances")
    menus = defaultdict(list)
    with path.open("rb") as stream:
        for i, row in enumerate(map(json.loads, stream)):
            if i % 2500 == 0:
                check()
            key = row["user_id"], row["conversation_id"], row["turn"]
            menus[key].append(
                (row["user_prompt"], row["model_response"], row["if_chosen"])
            )
    out = []
    for (g, c, t), turn in sorted(menus.items()):
        if (
            (g, c, t - 1) not in menus
            or len(turn) < 2
            or len({v[0] for v in turn}) != 1
        ):
            continue
        req = turn[0][0] or ""
        rev, press = policy(req)
        ix = [i for i, v in enumerate(turn) if v[2]]
        if rev == press or len(ix) != 1:
            continue
        answers = [v[1] or "" for v in turn]
        ref = {s for s, _, _ in phrases(req)}
        masked = [scrub(ref, s) for s in answers]
        out.append(
            (
                seed("256:user:" + str(g)) >> 2,
                stats(answers, ix[0], rev),
                stats(masked, ix[0], rev),
            )
        )
    people, x, z = map(np.array, zip(*out))
    f = root / "prism-256.npz"
    pin = lane.pin(f)
    with np.load(f, allow_pickle=False) as prev:
        assert (
            np.array_equal(people, prev["group"])
            and x.shape == prev["observations"].shape
        )
        delta = float(np.max(np.abs(x - prev["observations"])))
    assert (
        lane.pin(f) == pin
        and delta <= 1e-10
        and len(out) == 483
        and len(set(people)) == 362
    )
    changed = set(people[np.any(abs(x[:, 2:] - z[:, 2:]) > 1e-10, axis=1)])
    if min(len(changed), len(set(people) - changed)) < 11:
        return {
            "eligible": False,
            "reason": "paired contributor floor",
            "pin": pin,
            "parity": delta,
        }
    paired = np.column_stack((x[:, 2:], z[:, 2:], z[:, 2:] - x[:, 2:]))
    m, draw = compare(paired, people, "TP256:ext-echo")
    assert np.allclose(m[:2], old["panels"]["combined"]["mean"], rtol=0, atol=1e-10)
    return {
        "eligible": True,
        "pin": pin,
        "parity": delta,
        "n": len(x),
        "users": len(set(people)),
        "contributors": len(changed),
        "arms": ["original", "masked", "difference"],
        "comparisons": old["order"],
        "mean": m.tolist(),
        "bounds": interval(m, draw)[0].T.tolist(),
        "draws": len(draw),
    }
