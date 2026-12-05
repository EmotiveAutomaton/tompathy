"""TP138 forum comparisons of raw and thread-centred Competence, with TP159 controls."""

import hashlib
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_nulls import heads
from scipy.special import expit
from w39_leg40_awards import source_table
from w39_leg40_vectors import save_batch


def bind(week, check):
    from tompathy_engine.packs.trigger import TAGS

    intake = week / "cards/TP137-intake"
    source = week / "jobs/Q64"
    receipt = lane.read(intake / "result.json")
    require_pin(intake / "rows.npz", receipt["privateTablePin"])
    pins = {
        "intake": lane.pin(intake / "result.json"),
        "Q64": lane.pin(source / "done.json"),
    }
    cache = week / "week41/inputs/TP138-forum"
    cache.mkdir(parents=True, exist_ok=True)
    data, manifest = cache / "rows.npz", cache / "bound.json"
    if manifest.exists():
        prior = lane.read(manifest)
        if prior["sources"] != pins:
            raise ValueError("Forum inputs differ from saved binding")
        require_pin(data, prior["pin"])
        return data, prior
    _, direct, _, awards, _, unknown, _, _ = source_table(week, check, "TP127-prior")
    roster = sorted(
        (ts, key, author, thread)
        for thread, items in direct.items()
        for ts, key, author, _, text in items
        if author not in unknown
        and isinstance(text, str)
        and text.strip().lower() not in ("", "[deleted]", "[removed]")
    )
    n = len(roster)
    keys = {
        hashlib.sha256(("Q64:41:" + key).encode()).hexdigest(): i
        for i, (_, key, _, _) in enumerate(roster)
    }
    _, author = np.unique([r[2] for r in roster], return_inverse=True)
    _, thread = np.unique([r[3] for r in roster], return_inverse=True)
    award = np.array([r[1] in awards for r in roster])
    with np.load(intake / "rows.npz", allow_pickle=False) as ref:
        if (
            n != len(keys)
            or n != receipt["eligible"]
            or not all(
                np.array_equal(ref[k], v)
                for k, v in (("author", author), ("thread", thread), ("award", award))
            )
        ):
            raise ValueError("Forum reconstruction disagrees with the TP137 cohort")
    x = np.empty((n, 384), np.float32)
    tag_x = np.empty_like(x)
    teacher = np.empty(n, float)
    curiosity = np.empty(n, float)
    covered = np.zeros(n, bool)
    q = lane.read(source / "done.json")
    tag_idx = TAGS.index("curiosity")
    for name, pin in q["batches"].items():
        check()
        file = source / q["batchDirectory"] / name
        require_pin(file, pin)
        with np.load(file, allow_pickle=False) as b:
            take = [(j, keys[k]) for j, k in enumerate(b["id"].tolist()) if k in keys]
            if not take:
                continue
            i, dest = np.asarray(take).T
            if covered[dest].any() or len(set(dest)) != len(dest):
                raise ValueError("Repeated forum reply")
            x[dest], tag_x[dest] = b["x"][i], b["needX"][i]
            teacher[dest], curiosity[dest] = (
                b["competence"].reshape(-1)[i],
                b["tags"][i, tag_idx],
            )
            covered[dest] = True
    if not covered.all() or not all(
        np.isfinite(v).all() for v in (x, tag_x, teacher, curiosity)
    ):
        raise ValueError("Incomplete forum head coverage")
    save_batch(
        data,
        x=x,
        tag_x=tag_x,
        taught=teacher,
        curiosity=curiosity,
        award=award,
        thread=thread,
    )
    proof = {
        "sources": pins,
        "pin": lane.pin(data),
        "rows": n,
        "authors": len(set(author)),
        "threads": len(set(thread)),
        "awards": int(award.sum()),
    }
    lane.write(manifest, proof)
    return data, proof


def measure(week, name, check):
    import op_awards as op
    import week_spark as fit
    from tompathy_engine.packs.trigger import TAGS

    rotation = name.startswith("TP159-")
    parent = name.removeprefix("TP159-")
    kind = parent.removeprefix("TP138-forum-")
    if kind not in ("taught", "curiosity"):
        raise ValueError("Unknown forum Competence measure")
    test = lane.read(week / "week41/selftests/awards.json")
    require_pin(Path(op.__file__), test["sha256"])
    if not test["passed"]:
        raise ValueError("Award operator selftest failed")
    data, proof = bind(week, check)
    result = {
        "binding": proof,
        "kind": kind,
        "operatorPin": test["sha256"],
        "margin": 0.0016,
        "limit": "Competence was taught on week reports. Its validity on arguments is unknown.",
    }
    with np.load(data, allow_pickle=False) as b:
        y, group, actual = b["award"], b["thread"], b[kind]
        if not rotation:
            real = op.relative(y, actual, group, m=0.0016, seed=41)
            return dict(
                result,
                table=real,
                rule=op.verdict(real, "relative_beats_raw", m=0.0016),
            )
        p = week / "cards" / parent / "result.json"
        baseline = lane.read(p)
        if baseline["binding"] != proof or baseline["operatorPin"] != test["sha256"]:
            raise ValueError("Rotated calculation has a different parent")
        d = week / "cards/TP121/competence-direction.npz"
        require_pin(d, lane.read(d.parent / "result.json")["directionPin"])
        t = fit.MODELS / "tags.npz"
        require_pin(t, lane.read(fit.ROOT / "registration.json")["models"]["tags.npz"])
        with (
            np.load(d, allow_pickle=False) as teacher,
            np.load(t, allow_pickle=False) as tags,
        ):
            weights = np.vstack((teacher["direction"].reshape(1, -1), tags["weights"]))
            index = 0 if kind == "taught" else 1 + TAGS.index("curiosity")
            vectors = (
                (b["x"].astype(float) - teacher["mu"]) / teacher["sd"]
                if index == 0
                else b["tag_x"]
            )
            bias = 0.0 if index == 0 else tags["bias"][index - 1]

        def predict(w):
            score = vectors @ w + bias
            return score if index == 0 else expit(score)

        if not np.allclose(predict(weights[index]), actual, rtol=1e-5, atol=1e-5):
            raise ValueError("Original head fails to reconstruct the Q64 reading")
        dest = week / "cards" / name / "draws"
        dest.mkdir(exist_ok=True)
        pin = lane.pin(p)
        scores = []
        for i in range(200):
            check()
            f = dest / f"{i:03}.json"
            if not f.exists():
                v = predict(heads(weights, "TP159-TP138-forum", "rot", i)[index])
                sample = op.relative(y, v, group, B=1, n_shuffle=0, seed=41)
                lane.write(
                    f,
                    {"draw": i, "parentPin": pin, "gain": sample["relative_minus_raw"]},
                )
            saved = lane.read(f)
            if (saved["draw"], saved["parentPin"]) != (i, pin):
                raise ValueError("Rotated forum gain has a different parent")
            scores.append(saved["gain"])
        if not np.isfinite(scores).all():
            raise ValueError("Nonfinite forum rotation")
        return dict(
            result,
            parentPin=pin,
            draws=len(scores),
            band=np.quantile(scores, [0.025, 0.975]).tolist(),
            observed=baseline["table"]["relative_minus_raw"],
        )
