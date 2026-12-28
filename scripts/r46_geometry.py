"""Outcome-free mixture diagnostic. No human labels, channel names or live predictions."""

import hashlib
import re
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r46_basin import select, stability
from r46_lock import seed
from r46_panels import ci

WIDE = tuple(range(6, 25))
SEARCH = tuple(range(8, 19))


def score_groups(values, who):
    return np.mean([values[who == k].mean(axis=0) for k in np.unique(who)], axis=0)


def split(X, fold, ids, check, grid=WIDE):
    """Five outer folds and inner speaker splits. Refit the basis without the test speakers."""
    assert np.isfinite(X).all() and len(set(zip(ids, fold))) == len(set(ids))
    assert set(fold) == set(range(5))
    signal = np.full(len(ids), np.nan)
    choices = []
    for outer in range(5):
        check()
        test = fold == outer
        tr = ~test
        valid = fold == ((outer + 1) % 5)
        fit = tr & ~valid
        # Both halves use the same basis, with no validation or test inputs.
        mean = X[fit].mean(0)
        sd = np.maximum(1e-6, X[fit].std(0))
        a = (X - mean) / sd
        _, v = np.linalg.eigh(a[fit].T @ a[fit])
        z = a @ v[:, -10:]

        def run(mask, validation, z=z):
            check()
            assert mask.sum() >= 2 * max(grid)
            return select(z[mask], z[validation], grid)[1]

        curves = run(fit, valid)
        halves = [
            run(fit & (np.isin(fold, [(outer + 2) % 5, (outer + 3) % 5]) == s), valid)
            for s in (True, False)
        ]
        consistency = np.array([stability(l[-1], r[-1]) for l, r in zip(*halves)])
        gain = score_groups(np.stack([c[1] for c in curves], axis=1), ids[valid])
        assert np.isfinite(consistency).all() and np.isfinite(gain).all()
        # Select by equal-speaker held density with stability as the prespecified tiebreak.
        k = max(
            (j for j in grid if j in SEARCH),
            key=lambda j: (gain[grid.index(j)], consistency[grid.index(j)], -j),
        )
        check()
        _, d, _ = select(z[tr], z[test], [k])[0]
        signal[test] = d
        choices.append(
            {
                "selected": int(k),
                "innerGain": gain.tolist(),
                "stability": consistency.tolist(),
            }
        )
    assert np.isfinite(signal).all()
    return signal, choices


def fixture():
    r = np.random.default_rng(seed("R46:geometry:fixture"))
    # No prefilter, speaker groups persist and no unblinded dimensions.
    q = r.normal(size=(10, 10))[r.integers(10, size=800)] + 0.05 * r.normal(
        size=(800, 10)
    )
    who = np.arange(len(q)) // 10
    z, c = split(q, who % 5, who, lambda: None, grid=(8, 9, 10, 11, 12, 17))
    assert z.mean() > 0 and all(h["selected"] in SEARCH for h in c)
    a = r.normal(size=(15, 10))
    assert abs(stability(a, a[::-1]) - 1) < 1e-8
    return "Group isolation, non-fixed count, permutation-invariant matching and positive constructed gain passed."


def actor_key(tag, member):
    """Keep released actor tokens intact. Speech and song share RAVDESS actors."""
    stem = Path(member).stem
    if tag == "crema":
        # The workstation archive replaces the original actor number with
        # an opaque prefix. Only that prefix may determine group membership.
        token, sep, rest = stem.partition("_")
        if sep and rest and re.fullmatch(r"[A-Za-z][a-f0-9]{24}", token):
            return "crema", token
    elif tag in ("speech", "song"):
        rest, sep, token = stem.rpartition("-")
        if sep and rest and re.fullmatch(r"[0-9]{2}", token):
            return "ravdess", token
    raise ValueError("Unrecognized actor key in the bound audio inventory")


def feature_matrix(w, root, proof, check):
    from r46_audio import operator_at, streams

    work = root / "wave13"
    hashes = []
    sets = {}
    assert proof["labels"] is False and proof["features"] == [13, 3, 768]
    for i, (tag, member, _) in enumerate(streams(w, check)):
        if i % 100 == 0:
            check()
        f = work / f"{i:05d}.npz"
        hashes.append(lane.pin(f))
        # The isolated actor corpora have repeated utterances. Do not infer a speaker
        # from a session id, a language, a file position or an emotion code.
        if tag not in ("crema", "speech", "song"):
            continue
        source, person = actor_key(tag, member)
        with np.load(f, allow_pickle=False) as z:
            op = operator_at(proof["operator"], proof.get("prefix"), i)
            sig = hashlib.sha256(
                (op + proof["model"] + tag + member).encode()
            ).hexdigest()
            assert sig == z["signature"].item()
            voice = z["signal"][3:9, 0].astype(float).mean(0)
            acoustic = z["acoustic"][:, :22].astype(float)
            features = np.r_[
                voice / np.linalg.norm(voice), acoustic.mean(0), acoustic.std(0)
            ]
            sets.setdefault(source, []).append((person, features))
    assert hashlib.sha256("".join(hashes).encode()).hexdigest() == proof["artifact"]
    return sets


def compare(w, root, check, prior):
    c = prior("TP270-cal")
    assert c["diagnostics"]["kWithinOne"] >= 170 and c["nulls"][1] <= 10
    assert prior("TP270-deep")["diagnostics"]["kWithinOne"] >= 850
    f = fixture()
    proof = prior("TP270-extract")
    records = feature_matrix(w, root, proof, check)
    out = {}
    for source, rows in records.items():
        check()
        g, x = zip(*rows)
        people = sorted(set(g), key=lambda k: seed("geometry:" + source + ":" + k))
        assert len(people) == (91 if source == "crema" else 24)
        ids = np.array([people.index(t) for t in g])
        fold = ids % 5
        x = np.stack(x)
        # Offline within-speaker centering separately in each group. It uses that
        # group's unlabelled recordings, so this cannot estimate online performance.
        for j in range(len(people)):
            x[ids == j] -= x[ids == j].mean(0)
        gain, selections = split(x, fold, ids, check)
        means = np.array([gain[ids == j].mean() for j in range(len(people))])
        out[source] = {
            "speakers": len(people),
            "clips": len(rows),
            "outer": selections,
            "actorGain": ci(means, np.arange(len(people)), "basins:" + source)[0],
        }
    return {
        "panels": out,
        "fixture": f,
        "selectedGrid": list(SEARCH),
        "curveGrid": list(WIDE),
        "source": proof["artifact"],
        "labels": False,
        "lead": False,
    }
