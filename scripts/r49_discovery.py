"""TP287. Nested direction selection and qualification of the learned support test.

This is a second control inside cones-and-words. The fixed-coordinate calibration
is read as a prerequisite. Neither a new result nor a learned codebook is
inferred from the earlier calibration.
"""

from collections import Counter
from pathlib import Path
import hashlib
import numpy as np
from scipy.linalg import helmert
from scipy.special import softmax

import r49_rays as rays
import r49_support as support
from r49_lock import seed
import word_table_lane as lane


def clustered(p, groups, rng):
    """Bootstrap complete speakers, including the occupancy independence correction."""
    k = p.shape[1]
    if k % 2 or len(groups) != len(p) or len(np.unique(groups)) < 2:
        raise ValueError(
            "need independent evaluation groups and an even number of rays"
        )
    _, ids = np.unique(groups, return_inverse=True)
    nearest = np.argpartition(-p, 1, axis=1)[:, :2]
    delta = np.abs(nearest[:, 0] - nearest[:, 1])
    arc = np.minimum(delta, k - delta)
    on = p > 0.15
    contributions = np.column_stack(
        (
            np.ones(len(p)),
            p.max(1) / np.linalg.norm(p, axis=1),
            arc == 1,
            arc == k // 2,
            on.sum(1) >= 3,
            on,
        )
    )
    n = int(ids.max() + 1)
    sums = np.zeros((n, contributions.shape[1]))
    np.add.at(sums, ids, contributions)
    # Integer multiplicities carry entire clusters. The first row is the observed statistic.
    draws = rng.integers(n, size=(2000, n))
    weights = np.zeros((2001, n))
    weights[0] = 1.0
    np.add.at(weights, (np.arange(1, 2001)[:, None], draws), 1.0)
    z = weights @ sums
    cosine = z[:, 1] / z[:, 0]
    void = np.log2((0.5 + z[:, 2] / 2) / (0.5 + z[:, 3]))
    # P(0), P(1), P(2) under the product of the refitted marginals.
    prob = np.zeros((len(z), 3))
    prob[:, 0] = 1.0
    for marginal in (z[:, 5:] / z[:, :1]).T:
        prob = (
            prob * (1 - marginal[:, None])
            + np.pad(prob[:, :2], ((0, 0), (1, 0))) * marginal[:, None]
        )
    values = np.column_stack((cosine, void, 1 - prob.sum(1) - z[:, 4] / z[:, 0]))
    if not np.allclose(values[0], support.statistics(p[None])[0], rtol=0.0, atol=1e-12):
        raise ValueError(
            "bootstrap statistic differs from the fixed-coordinate definition"
        )
    return values


def compare(train_logits, held_logits, held_groups, purpose):
    """Inputs are all ticks in the designated partitions. No peak or voiced mask here."""
    train = np.asarray(train_logits, dtype=float)
    test = np.asarray(held_logits, dtype=float)
    if (
        train.ndim != 2
        or test.ndim != 2
        or train.shape[1] != test.shape[1]
        or train.shape[1] not in rays.SIZES
        or len(test) != len(held_groups)
        or not np.isfinite(train).all()
        or not np.isfinite(test).all()
    ):
        raise ValueError("invalid held or reference panel")
    k = test.shape[1]
    h = helmert(k)
    z = train @ h.T
    mu = z.mean(0)
    cov = np.cov(z, rowvar=False)
    if np.linalg.matrix_rank(cov) != k - 1:
        raise ValueError("singular fitted logistic-normal rival")
    values, vectors = np.linalg.eigh(cov)
    # The smooth rival keeps the four leading continuous axes. No fitted residual noise.
    roots = {
        "full": np.linalg.cholesky(cov),
        "smooth4": vectors[:, -4:] * np.sqrt(values[-4:]),
    }
    held = softmax(test, axis=1)
    actual = clustered(
        held, held_groups, np.random.default_rng(seed(purpose + ":whole"))
    )
    competitors = {}
    for tag, root in roots.items():
        rng = np.random.default_rng(seed(purpose + ":" + tag))
        draws = rng.normal(size=(25, len(test), root.shape[1])) @ root.T + mu
        stats = support.statistics(softmax(draws @ h, axis=2))
        ref = np.quantile(stats, 0.95, axis=0)
        delta = actual - ref
        limits = np.quantile(delta[1:], [0.025, 0.975], axis=0)
        competitors[tag] = dict(
            rank=root.shape[1],
            clouds=stats.tolist(),
            q95=ref.tolist(),
            gain=delta[0].tolist(),
            conditional95=limits.tolist(),
            win=bool((delta[0] > 0).all() and (limits[0] > 0).all()),
        )
    return dict(
        referenceRows=len(train),
        unselected=len(test),
        groups=len(np.unique(held_groups)),
        observed=actual[0].tolist(),
        rivals=competitors,
        bootstrap=2000,
        call=bool(actual[0, 1] > 0.35 and all(v["win"] for v in competitors.values())),
    )


def fit_and_evaluate(train, voiced, burst, tune, test, purpose, check):
    """The fit, tuning and held tuples are (coordinates, speaker components, carriers).

    Supply carriers only when the panel has a script. The caller has already
    drawn the evaluation addresses uniformly, independently of the signals.
    """
    for data, component, script in (train, tune, test):
        if (
            data.ndim != 2
            or data.shape[0] != len(component)
            or (script is not None and len(data) != len(script))
        ):
            raise ValueError("panel identity length differs")
    for a, b in ((train, tune), (train, test), (tune, test)):
        if np.intersect1d(a[1], b[1]).size:
            raise ValueError("speaker component crosses a partition")
        if (a[2] is None) != (b[2] is None) or (
            a[2] is not None and np.intersect1d(a[2], b[2]).size
        ):
            raise ValueError("carrier crosses a partition")
    model, grid = rays.select(train[0], voiced, burst, tune[0], purpose, check)
    check()
    result = compare(model.logit(train[0]), model.logit(test[0]), test[1], purpose)
    return model, dict(
        result, method=model.estimator, k=len(model.directions), grid=grid
    )


def panels(index, planted):
    """Known answers behind a blind rotation with independent speakers and carrier offsets."""
    rng = np.random.default_rng(seed(f"TP287:learned:world:{index}:{int(planted)}"))
    rotation = np.linalg.qr(rng.standard_normal((16, 16)))[0]
    offsets = rng.normal(0, 0.22, (12, 11))
    h = helmert(12)

    def make(count, first_group, start, end):
        person = np.repeat(np.arange(count) + first_group, 48)
        n = len(person)
        script = rng.integers(start, end, size=n)
        nuisance = rng.normal(0, 0.12, (count, 11))[person - first_group]
        zz = rng.standard_normal((n, 11))
        if planted:
            main = rng.integers(12, size=n)
            near = (main + rng.choice([-1, 1], size=n)) % 12
            peaks = np.zeros((n, 12))
            peaks[np.arange(n), main] = 5.0
            peaks[np.arange(n), near] = np.where(rng.random(n) < 0.3, 4.6, 1.2)
            zz = peaks @ h.T + 0.20 * zz
        # The latent null remains full rank in the 11 log-ratio coordinates.
        matrix = np.column_stack(
            (zz + offsets[script] + nuisance, rng.normal(0, 0.12, (n, 5)))
        )
        return matrix @ rotation, person, script

    train = make(24, 0, 0, 6)
    tune = make(8, 24, 6, 9)
    test = make(12, 32, 9, 12)
    voice = rng.random(len(train[0])) < 0.8
    power = np.linalg.norm(train[0], axis=1) + rng.normal(0, 0.3, len(train[0]))
    return train, voice, power, tune, test


def world(index, planted, check):
    purpose = f"TP287:learned:fit:{index}:{int(planted)}"
    _, result = fit_and_evaluate(*panels(index, planted), purpose, check)
    return result


def decision(false, recovered, n):
    if n != 200 or not (0 <= false <= n and 0 <= recovered <= n):
        raise ValueError("must finish both 200-panel banks")
    return bool(false <= 10 and recovered >= 185)


PROTOCOL = "4bb6b0a5e1a0db81cbeeb328ceaa5bc095d782abaa4f1c4bf097e2ffc2c1a609"


def calibrate(root, check):
    """Private substage only, under the counted frozen workstation worker."""
    from r49_scrub import prerequisite
    from r49_units import prior
    import os

    directory = Path(__file__).resolve().parent.parent
    if (
        os.name != "nt"
        or os.environ["CUDA_VISIBLE_DEVICES"] != "-1"
        or directory.parent != root
        or not directory.name.startswith("dec30a-w")
    ):
        raise RuntimeError("requires frozen local worker")
    plan = lane.read(directory / "plan.json")
    if (
        "TP287-cones-and-words" not in plan["units"]
        or plan["identity"] != "r49/dec30a"
        or lane.read(directory / "active.json")["unit"] != "TP287-cones-and-words"
    ):
        raise RuntimeError("no eligible speech block")
    check()
    protocol_pin = lane.pin(Path("docs/exchange/r49/dec30a/DISCOVERY.md"))
    assert protocol_pin == PROTOCOL
    assert (
        prior(root, "TP287-supportgate-cal")["passed"]
        and prior(root, "TP287-cal")["passed"]
    )
    prerequisite(root, "TP287-infoloss-audit")
    hashes = [lane.pin(Path(m.__file__)) for m in (rays, support)]
    digest = hashlib.sha256(
        "".join([*hashes, lane.pin(Path(__file__)), protocol_pin]).encode()
    ).hexdigest()
    folder = root / "learned-bank" / digest
    folder.mkdir(parents=True, exist_ok=True)
    selected = {q: Counter() for q in ("null", "plant")}
    hits = Counter()
    chain = hashlib.sha256()
    for index in range(200):
        for kind in ("null", "plant"):
            check()
            path = folder / f"{kind}-{index:03}.json"
            if not path.exists():
                lane.write(
                    path,
                    dict(
                        index=index,
                        kind=kind,
                        operator=digest,
                        result=world(index, kind == "plant", check),
                    ),
                )
            rec = lane.read(path)
            assert (
                rec["kind"] == kind
                and rec["index"] == index
                and rec["operator"] == digest
            )
            observed = rec["result"]
            assert len(observed["grid"]) == 120 and observed["unselected"] == 576
            assert all(len(r["clouds"]) == 25 for r in observed["rivals"].values())
            selected[kind][f"{observed['method']}/{observed['k']}"] += 1
            hits[kind] += int(observed["call"])
            chain.update(bytes.fromhex(lane.pin(path)))
        lane.write(
            directory / "progress.json",
            dict(step="blind direction calibration", done=index + 1, total=200),
        )
    assert all(sum(s.values()) == 200 for s in selected.values())
    return dict(
        passed=decision(hits["null"], hits["plant"], 200),
        false=hits["null"],
        recovered=hits["plant"],
        operator=digest,
        chain=chain.hexdigest(),
        perBank=200,
        selection=selected,
    )
