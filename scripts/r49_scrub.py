"""TP287. Prespecified offline audit. No cone selection, text training or serving."""

from pathlib import Path
import hashlib

import numpy as np
from scipy.special import log_softmax
from sklearn.covariance import LedoitWolf
from sklearn.utils.extmath import randomized_svd

import word_table_lane as lane
from r49_lock import seed
from r49_studio import build
from r49_units import prior

ARMS = ("raw", "upper", "full", "innovation")
TAGS = ("crema", "C3b", "tess")
AUDIT = "TP287-infoloss-audit"


def assign(keys, n, name):
    keys, inv, counts = np.unique(keys, return_inverse=True, return_counts=True)
    assert len(keys) >= n
    order = sorted(
        range(len(keys)), key=lambda i: (-counts[i], seed(f"{AUDIT}:{name}:{keys[i]}"))
    )
    buckets = np.zeros(n, int)
    folds = np.zeros(len(keys), int)
    for i in order:
        j = int(buckets.argmin())
        folds[i] = j
        buckets[j] += counts[i]
    return folds[inv]


def partitions(person, carrier, tag):
    fold = assign(person, 5, tag + ":actor")
    half = assign(carrier, 2, tag + ":script")
    for f in range(5):
        test = fold == f
        for h in range(2):
            train = (~test) & (half == h)
            assert not np.intersect1d(person[test], person[train]).size
            assert not np.intersect1d(carrier[test & (half != h)], carrier[train]).size
            assert np.isin(carrier[test & (half == h)], carrier[train]).all()
            yield f, h, train, test, (half[test] != h).astype(int)


def reduce(x, train, width, purpose):
    """Training-only principal directions. Keep scale, never whiten."""
    a = x[train]
    mu = a.mean(axis=0, dtype=float).astype(x.dtype)
    a -= mu
    n = min(width, min(a.shape) - 1)
    assert n > 0 and np.isfinite(a).all()
    _, _, vt = randomized_svd(
        a, n_components=n, n_iter=3, random_state=seed(purpose) % (2**32)
    )
    # Avoid a projection basis affected by the number or order of held-out items.
    return ((x - mu) @ vt.T).astype(float)


def impute(x, train):
    z = x.astype(float)
    for j in range(z.shape[1]):
        missing = ~np.isfinite(z[:, j])
        seen = z[train & ~missing, j]
        if not len(seen):
            raise ValueError("No training support for formants")
        z[missing, j] = np.median(seen)
    return z


def erase(low, high, train):
    """Training cross-covariance erasure with a shrinkage metric, in native coordinates."""
    a = low - low[train].mean(0)
    b = high - high[train].mean(0)
    b /= b[train].std(0).clip(1e-8)
    q = a[train].T @ b[train] / train.sum()
    cov = LedoitWolf(assume_centered=True).fit(a[train]).covariance_
    reverse = np.linalg.solve(cov, q)
    out = a - (a @ reverse) @ np.linalg.pinv(q.T @ reverse, rcond=1e-12) @ q.T
    error = float(np.abs(out[train].T @ b[train] / train.sum()).max())
    assert np.isfinite(out).all() and error < 1e-6
    return out, error


def arms(table, train, salt, check, width=128):
    check()
    lo = reduce(table["low"], train, width, salt + ":low")
    check()
    hi = reduce(table["high"], train, width // 4, salt + ":upper")
    ff = impute(table["form"], train)
    upper, e1 = erase(lo, hi, train)
    full, e2 = erase(lo, np.column_stack((hi, ff)), train)
    check()
    dynamics = table["dynamic"]
    trend = reduce(dynamics[:, :-6], train, width, salt + ":movement")
    change = impute(dynamics[:, -6:], train)
    return (
        np.column_stack((lo, ff)),
        np.column_stack((upper, ff)),
        full,
        np.column_stack((trend, change)),
    ), max(e1, e2)


def predict(x, y, groups, train, test):
    """Unpenalized intercept, fixed penalty 10. Equal total weight per training actor."""
    assert not np.any(train & test)
    z = x[train]
    _, inv, count = np.unique(groups[train], return_inverse=True, return_counts=True)
    w = 1.0 / count[inv]
    w *= len(w) / w.sum()
    mu = np.average(z, axis=0, weights=w)
    sd = np.sqrt(np.average((z - mu) ** 2, axis=0, weights=w)).clip(1e-8)
    z = (z - mu) / sd
    intercept = np.average(y[train], axis=0, weights=w)
    a = z.T * w
    coef = np.linalg.solve(a @ z + 10 * np.eye(z.shape[1]), a @ (y[train] - intercept))
    return intercept + ((x[test] - mu) / sd) @ coef


def interval(values, groups, label):
    """Each group supplies one mean. Preserve the pairing in every draw."""
    from collections import defaultdict

    buckets = defaultdict(list)
    for v, g in zip(values, groups, strict=True):
        buckets[g].append(v)
    m = np.array([np.mean(v, axis=0) for v in buckets.values()])
    if len(m) < 2:
        return dict(n=len(values), groups=len(m), gain=None)
    assert np.isfinite(m).all()
    rng = np.random.default_rng(seed(f"{AUDIT}:bootstrap:{label}"))
    draws = m[rng.integers(0, len(m), size=(2000, len(m)))].mean(1)
    return dict(
        n=len(values),
        groups=len(m),
        gain=m.mean(0).tolist(),
        ci95=np.quantile(draws, [0.025, 0.975], axis=0).tolist(),
    )


def measure(logp, y, groups, label, votes=None):
    assert np.isfinite(logp).all() and np.allclose(np.exp(logp).sum(2), 1.0)
    correct = logp.argmax(2) == y[:, None]
    ll = np.take_along_axis(logp, y[:, None, None], 2)[:, :, 0]
    result = dict(
        n=len(y),
        groups=len(set(groups)),
        accuracy=correct.mean(0).tolist(),
        logScore=ll.mean(0).tolist(),
        pairedAccuracy=interval(
            correct[:, 1:].astype(float) - correct[:, :1], groups, label + ":accuracy"
        ),
        pairedLog=interval(ll[:, 1:] - ll[:, :1], groups, label + ":log"),
    )
    if votes is not None and votes.shape[1]:
        assert votes.shape == (len(y), logp.shape[2]) and (votes.sum(1) > 0).all()
        voice = (logp * votes[:, None, :]).sum(2) / votes.sum(1)[:, None]
        result.update(
            voiceVotes=int(votes.sum()),
            voiceLogScore=voice.mean(0).tolist(),
            pairedVoiceLog=interval(
                voice[:, 1:] - voice[:, :1], groups, label + ":ratings"
            ),
        )
    return result


def extension(pred, y, groups, above, label):
    good = pred.argmax(2) == y[:, None]
    delta = good[:, 1].astype(float) - good[:, 2]
    ll = np.take_along_axis(pred, y[:, None, None], axis=2)[:, :, 0]
    value = np.column_stack((delta, ll[:, 1] - ll[:, 2]))
    assert np.isin(above, [-1, 0, 1]).all()
    return dict(
        absent=int(sum(above == -1)),
        **{
            s: interval(value[above == h], groups[above == h], label + ":" + s)
            for h, s in enumerate(("atOrBelow", "above"))
        },
    )


def part(path, binding, create):
    from r46_features import batchwrite

    if not path.exists():
        batchwrite(path, binding=binding, **create())
    with np.load(path, allow_pickle=False) as z:
        if z["binding"].item() != binding:
            raise ValueError("Previous artifact has another dependency")
        return {k: z[k] for k in z.files if k != "binding"}


def category_fit(table, train, test, labels, salt, check):
    assert np.array_equal(np.unique(table["y"][train]), np.arange(labels))
    target = np.eye(labels)[table["y"]]
    features, error = arms(table, train, salt, check)
    fits = [predict(a, target, table["person"], train, test) for a in features]
    lp = log_softmax(np.stack(fits, axis=1) * 5, axis=2)
    movement = table["motion"]
    median = np.nanmedian(movement[train])
    assert np.isfinite(median)
    level = np.where(np.isfinite(movement[test]), movement[test] > median, -1).astype(
        "i1"
    )
    return dict(
        logp=lp, above=level, median=median, error=error, train=train, test=test
    )


def progress(**values):
    lane.write(
        Path(__file__).resolve().parent.parent / "progress.json",
        dict(unit=AUDIT, **values),
    )


def studio(tag, table, directory, link, check):
    y, g, c = [table[k] for k in ("y", "person", "carrier")]
    n = len(y)
    k = 6 if tag == "crema" else 7
    output = np.full((2, n, 4, k), np.nan)
    above = np.full(n, -2, int)
    pins, errors, sizes = {}, [], []
    for f, h, train, test, index in partitions(g, c, tag):
        check()
        key = f"{tag}-{f}-{h}"
        path = directory / (key + ".npz")
        rec = part(
            path,
            link,
            lambda: category_fit(table, train, test, k, AUDIT + ":" + key, check),
        )
        assert np.array_equal(rec["train"], train) and np.array_equal(rec["test"], test)
        pos = np.flatnonzero(test)
        assert np.isnan(output[index, pos]).all()
        output[index, pos] = rec["logp"]
        above[pos[index == 1]] = rec["above"][index == 1]
        pins[key] = lane.pin(path)
        sizes.append(int(train.sum()))
        errors.append(float(rec["error"]))
        progress(source=tag, fold=f, half=h)
    assert (above >= -1).all()
    dest = directory / (tag + "-forecast.npz")
    merged = part(dest, link, lambda: dict(pred=output, above=above, y=y, person=g))
    for key, val in dict(pred=output, above=above, y=y, person=g).items():
        assert np.array_equal(merged[key], val)
    return dict(
        same=measure(output[0], y, g, tag + ":same", table["votes"]),
        joint=measure(output[1], y, g, tag + ":joint", table["votes"]),
        scriptGap=(
            np.mean(output[0].argmax(2) == y[:, None], 0)
            - np.mean(output[1].argmax(2) == y[:, None], 0)
        ).tolist(),
        folds=pins,
        forecasts=lane.pin(dest),
        trainRange=[min(sizes), max(sizes)],
        missingForm=int(np.isnan(table["form"][:, 0]).sum()),
        maxResidual=max(errors),
    )


def external(tag, table, external, directory, link, check):
    """Six common intended categories. Never fit to either TESS actor or a target word."""
    keep = table["y"] < 6
    show = external["y"] < 6
    keys = ("low", "high", "dynamic", "form", "motion", "person", "y")
    both = {k: np.concatenate((table[k][keep], external[k][show])) for k in keys}
    train = np.arange(len(both["y"])) < keep.sum()
    word = external["carrier"][show]
    assert len(np.unique(word)) == 200 and len(word) == 2400
    f = directory / ("transfer-" + tag + ".npz")
    rec = part(
        f,
        link,
        lambda: category_fit(both, train, ~train, 6, AUDIT + ":transfer:" + tag, check),
    )
    assert np.array_equal(rec["train"], train) and np.array_equal(rec["test"], ~train)
    return dict(
        transfer=measure(rec["logp"], external["y"][show], word, tag + ":transfer"),
        fit=int(keep.sum()),
        excluded=int((~show).sum()),
        transferForecasts=lane.pin(f),
    )


def partner(table, matched, directory, link, check):
    """Retrospective closed-prefix sensitivity only. Never use any future context."""
    idx = table["index"]
    x, y, g, folds = [matched[k][idx] for k in ("x", "y", "groups", "folds")]
    assert len(set(zip(g, folds))) == len(set(g))
    if len(np.unique(folds)) != 5 or min(np.bincount(folds)) < 2:
        return dict(
            available=False, n=len(idx), reason="incomplete closed-context folds"
        )
    output = np.full((len(g), 5), np.nan)
    pins = []
    for j in range(5):
        check()
        train, test = folds != j, folds == j

        def fit():
            matrices, error = arms(table, train, f"{AUDIT}:partner:{j}", check)
            raw = [predict(v, y, g, train, test) for v in (x, *matrices)]
            p = np.stack(raw, axis=1).clip(0.01, 0.99)
            return dict(
                test=test,
                score=np.where(y[test, None], np.log(p), np.log1p(-p)),
                error=error,
            )

        f = directory / f"partner-{j}.npz"
        rec = part(f, link, fit)
        assert np.array_equal(rec["test"], test)
        output[test] = rec["score"]
        pins.append(lane.pin(f))
        progress(source="seamless", fold=j)
    assert np.isfinite(output).all()
    return dict(
        available=True,
        used=len(idx),
        excluded=len(matched["keys"]) - len(idx),
        groups=len(set(g)),
        folds=pins,
        logScore=output.mean(0).tolist(),
        gainOverWordCounts=interval(output[:, 1:] - output[:, :1], g, "partner:cheap"),
        gainOverRaw=interval(output[:, 2:] - output[:, 1:2], g, "partner:raw"),
    )


def prerequisite(root, name):
    """Require the verifier, successful releases and the matching, immutable parent receipt."""
    p = root / "results" / (name + ".json")
    rec = lane.read(p)
    b = rec["block"]
    v = lane.read(root / (b + "-verified.json"))
    assert v["nativeExited"] and v["ok"] and v["plan"]["identity"] == "r49/dec30a"
    assert v["released"]["native"] == lane.read(root / b / "owner.json")["native"]
    assert v["results"][name] == [rec, lane.pin(p)]
    return prior(root, name)


def run(root, check, companion=False):
    if companion:
        receipt = lane.read(root / "results" / (AUDIT + ".json"))
        if receipt["block"] == Path(__file__).resolve().parent.parent.name:
            old = prior(root, AUDIT)
        else:
            old = prerequisite(root, AUDIT)
        report = {}
        directory = root / "scrub" / old["binding"]
        for tag in TAGS[:2]:
            check()
            p = directory / (tag + "-forecast.npz")
            assert lane.pin(p) == old["studios"][tag]["forecasts"]
            with np.load(p, allow_pickle=False) as rec:
                report[tag] = extension(
                    rec["pred"][1], rec["y"], rec["person"], rec["above"], tag
                )
        return dict(
            comparisons=report,
            parent=lane.pin(root / "results" / (AUDIT + ".json")),
            refit=False,
        )
    data = prerequisite(root, "TP287-extract")
    swap = prerequisite(root, "TP287-swap-cal")
    assert swap["waveProof"]["receipt"] == lane.pin(root / "results/TP287-extract.json")
    assert swap["waveProof"]["inputs"] == data["n"] == 23197
    assert (
        prior(root, "TP287-cal")["passed"]
        and prior(root, "TP287-supportgate-cal")["passed"]
    )
    protocol = Path("docs/exchange/r49/dec30a/SCRUB.md")
    assert lane.pin(protocol) == PROTOCOL
    chain = [
        PROTOCOL,
        lane.pin(Path(__file__)),
        lane.pin(Path(__file__).with_name("r49_studio.py")),
        lane.pin(root / "results/TP287-extract.json"),
        lane.pin(root / "results/TP287-swap-cal.json"),
    ]
    link = hashlib.sha256("".join(chain).encode()).hexdigest()
    directory = root / "scrub" / link
    directory.mkdir(exist_ok=True, parents=True)

    def load(tag, matched=None):
        check()
        progress(source=tag, phase="summaries")
        p = directory / (tag + ".npz")
        table = part(p, link, lambda: build(root, tag, data, check, matched))
        return table, lane.pin(p)

    ext, extpin = load("tess")
    studios = {}
    for tag in TAGS[:2]:
        table, pin = load(tag)
        row = studio(tag, table, directory, pin, check)
        transfer = external(tag, table, ext, directory, pin + extpin, check)
        if row.keys() & transfer.keys():
            raise ValueError("studio and external receipt fields overlap")
        row.update(transfer)
        row.update(summary=pin, tailLoss=data["panels"][tag]["rows"] - len(table["y"]))
        studios[tag] = row
        del table
    partner_result = dict(available=False, reason="failed stranger control")
    if swap["passed"]:
        f = root / "strangers/matched.npz"
        assert lane.pin(f) == swap["matched"]
        with np.load(f, allow_pickle=False) as datafile:
            matched = {k: datafile[k] for k in ("keys", "x", "y", "groups", "folds")}
        table, pin = load("seamless", matched)
        partner_result = partner(table, matched, directory, pin, check)
        partner_result["summary"] = pin
    return dict(
        binding=link,
        protocol=PROTOCOL,
        studios=studios,
        partner=partner_result,
        partial=True,
        externalSummary=extpin,
        arms=list(ARMS),
        rep4="pending support",
        resamples=2000,
        voteSource="finishedResponses.queryType=1",
        reextracted=False,
    )


PROTOCOL = "39a8ae82e1691be9f838fb728f2555239ea3ecf8aba67d068cc6b72c59c69fe1"
