"""Design checks on constructed outcomes only. Do not use fixture estimates as margins."""
import gzip
import json
import time

import numpy as np
from scipy.stats import rankdata
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_r44_bind import EVENTS, TEXTS


def corners(x, f, writer, seed=0):
    """Held-out Euclidean corners. Fit each standardization and centroid on training rows."""
    result = np.empty((len(x), 2))
    labels = np.unique(f)
    for people in np.array_split(np.random.default_rng(seed).permutation(np.unique(writer)), 5):
        test = np.isin(writer, people)
        train = ~test
        sd = x[train].std(0)
        if not (sd > 0).all():
            raise ValueError("Constant appraisal")
        z = (x-x[train].mean(0))/sd
        centres = np.array([z[train & (f == k)].mean(0) for k in labels])
        distances = -np.linalg.norm(z[test, None, :] - centres, axis=-1)
        own = distances[np.arange(test.sum()), np.searchsorted(labels, f[test])]
        result[test] = np.column_stack((own, (distances.sum(1)-own)/(len(labels)-1)))
    if not np.isfinite(result).all():
        raise ValueError("Missing corner")
    return result


def partial_links(x, f):
    """Columns are intensity, own, other, matter. Rerank within feeling in each draw."""
    weighted = np.zeros(2)
    for k in np.unique(f):
        z = rankdata(x[f == k], axis=0)
        for i in (1, 2):
            hold = np.column_stack((np.ones(len(z)), z[:, 3-i], z[:, 3]))
            pair = z[:, [0, i]]
            residual = pair - hold @ np.linalg.lstsq(hold, pair, rcond=None)[0]
            weighted[i-1] += np.corrcoef(residual.T)[0, 1]*len(z)
    return weighted/len(x)


def gradient_world(feeling, writer, kind, seed):
    rng = np.random.default_rng(seed)
    x = rng.normal(size=(len(writer), 20)) + rng.normal(size=(len(np.unique(feeling)), 20))[feeling]
    near = corners(x, feeling, writer, seed)
    matter = near[:, 0] + rng.normal(size=len(x))
    noise = rng.normal(size=len(x))
    if kind == "matter":
        intensity = matter + noise
    elif kind == "radius":
        intensity = np.linalg.norm(x-x.mean(0), axis=1) + noise
    else:
        # Tune the planted effect on a fixed synthetic roster, never on study outcomes.
        lo, hi = -2., 2.
        for _ in range(18):
            slope = (lo + hi)/2
            intensity = noise + slope*near[:, 0]
            link = partial_links(np.column_stack((intensity, near, matter)), feeling)[0]
            if link < float(kind):
                lo = slope
            else:
                hi = slope
    return np.column_stack((intensity, near, matter))


def gradient(week, check):
    path = week/"copies/events.npz"
    require_pin(path, EVENTS)
    with np.load(path, allow_pickle=False) as d:
        writer = d["writer"]
        labels, f = np.unique(d["emotion"], return_inverse=True)
    if (len(labels), len(writer), len(np.unique(writer))) != (13, 6600, 2379):
        raise ValueError("Event roster changed")
    stats = {}
    for i, k in enumerate(("matter", "radius", .1, .2, .3)):
        check()
        trial = gradient_world(f, writer, k, i)
        point = partial_links(trial, f)
        if not np.isfinite(point).all() or (i >= 2 and abs(point[0]-k) > .01):
            raise ValueError("Invalid gradient construction")
        stats[str(k)] = point.tolist()
    return dict(events=len(writer), writers=2379, fixtureLinks=stats, source=EVENTS,
                limit="One constructed check per condition. Training-only scaling and fixed fold corners. Calibrate with independent outcomes before interpreting any gradient.")


def synth_strength(y, length, cell, seed, rotations=50):
    rng = np.random.default_rng(seed)
    z = lambda a: (a-a.mean())/a.std()
    noise = rng.normal(size=len(y))
    if cell == "length":
        own = noise + z(length)
    elif cell == "typical":
        latent = rng.normal(size=len(y))
        own = latent + .4*noise
    elif cell == "noise":
        own = noise
    else:
        r = float(cell)
        own = r*z(y) + np.sqrt(1-r*r)*noise
    other = rng.normal(size=(len(y), 9))
    if cell == "typical":
        other += latent[:, None]
    return {"plain": length[:, None], "own": own[:, None], "others": other}, rng.normal(size=(rotations, len(y), 1))


def strength(week, check):
    from w39_week42_topup_bindings import isear_rows
    from rapid_content import CHANNEL, PRIDE

    first = week / "copies/events.npz"
    require_pin(first, EVENTS)
    root = week.parent / "person-teacher/cb"
    second = week / "cards/TP175-bind/result.json"
    prior = lane.read(week / "cards/TP175-event/result.json")
    bind = lane.read(second)
    model = week.parent / "week-20261122/TP58-candidate-b/payload/models"
    require_pin(model/"channels.npz", CHANNEL)
    require_pin(model/"pride.npz", PRIDE)
    raw = root/"isear-meta.json"
    require_pin(raw, bind["sourcePin"])
    meta = isear_rows(raw)
    source = week.parent / "rapid-20261127/inputs/envent.jsonl.gz"
    require_pin(source, TEXTS)
    with gzip.open(source, "rt", encoding="utf8") as fh:
        lengths = {z["id"]: len(z["text"].split()) for z in map(json.loads, fh)}
    with np.load(first, allow_pickle=False) as d:
        a = [(k, w, y, lengths[i]) for k, w, y, i in zip(d["emotion"], d["writer"], d["Y"][:, -1], d["id"], strict=True)]
    groups = lane.read(week/"cards/TP185-bind/result.json")["groups"]
    require_pin(root/"isear.json", prior["pins"]["reports"])
    b = []
    for r, z in zip(meta, lane.read(root/"isear.json"), strict=True):
        if r[0] != z["id"]:
            raise ValueError("ISEAR order differs")
        if str(r[5]) in {"1", "2", "3", "4"}:
            b.append((groups[str(r[2])]["feeling"], r[1], float(r[5]), len(z["text"].split())))
    pins = []
    for name in sorted(bind["frozenBatchPins"]):
        check()
        require_pin(root/"frozen-b/isear"/name, bind["frozenBatchPins"][name])
        pins.append(lane.pin(week/"cards/TP175-event/vectors"/name))
    if lane.string_pin("|".join(pins)) != prior["pins"]["batchManifest"]:
        raise ValueError("ISEAR vector roster changed")
    channel_source = lane.read(week.parent/"week-20261122/Q21-transfer.json")
    mirror = week.parents[1]/channel_source["mirror"]
    require_pin(mirror/"receipt.json", prior["pins"]["Q21"])
    require_pin(mirror/"envent-ten.npz", lane.read(mirror/"receipt.json")["outputs"]["envent-ten.npz"])
    with np.load(mirror/"envent-ten.npz", allow_pickle=False) as f:
        if f["ten"].shape != (6600, 10) or not np.isfinite(f["ten"]).all():
            raise ValueError("Ten-channel inventory differs")
    carry = week/"copies/carry"
    require_pin(carry/"envent-mark.npz", lane.read(carry/"manifest.json")["files"]["envent-mark.npz"])
    result = {}
    for label, rows in (("first", a), ("second", b)):
        result[label] = {}
        for k in ("anger", "fear", "sadness", "shame", "pride", "disgust"):
            if label == "second" and k == "pride":
                continue
            who, y, words = map(np.asarray, zip(*[r[1:] for r in rows if r[0] == k]))
            length = np.log(words)
            if not np.isfinite(length).all() or not np.isfinite(y).all():
                raise ValueError("Missing intensity or length")
            _, frequency = np.unique(y, return_counts=True)
            result[label][k] = dict(events=len(y), people=len(np.unique(who)),
                stepCounts=frequency.tolist(), link=float(np.corrcoef(length, y)[0, 1]))
            for cell in ("noise", "length", "typical", .1, .15, .2, .3):
                blocks, rot = synth_strength(y, length, cell, 188)
                if rot.shape != (50, len(y), 1) or blocks["others"].shape != (len(y), 9):
                    raise ValueError("Strength fixture changed")
    return dict(shapes=result, channelHead=CHANNEL, prideHead=PRIDE, tenAvailable=True,
                rotationInputs=True, batchManifest=prior["pins"]["batchManifest"],
                limit="Intensity codes on the second source have no established direction. No actual channel-intensity link is measured by this inventory.")


def balance(length, valence, groups):
    def tenth(x):
        return np.searchsorted(np.quantile(x, np.arange(1, 10)/10), x, side="left")
    cell = tenth(length)*10 + tenth(valence)
    counts = np.bincount(cell*3+groups, minlength=300).reshape(100, 3)
    mass = counts.min(axis=1)
    weight = mass[cell]/counts[cell, groups]
    return weight, cell, [float(np.mean(weight[groups == i] > 0)) for i in range(3)]


def matching_world(counts, effect, seed):
    rng = np.random.default_rng(seed)
    groups = np.repeat(np.arange(3), counts)
    length = rng.normal(size=len(groups)) + .25*groups
    valence = rng.normal(size=len(groups)) - .25*groups
    tags = np.column_stack((length, valence)) @ rng.normal(size=(2, 17))
    tags += rng.normal(size=tags.shape)
    direction = rng.normal(size=tags.shape[1])
    tags[groups != 1] += effect*direction
    return groups, length, valence, tags


def matching(week, check):
    path = week/"cards/TP181-TP55/result.json"
    original = lane.read(path)
    if original["reports"] != 24850 or original["writers"] != 810:
        raise ValueError("Changed TP55 data")
    counts = [1382, 2441, 1579]
    tests = []
    for i, effect in enumerate((0., .1, .2, .3)):
        check()
        g, x, v, tags = matching_world(counts, effect, 191+i)
        wt, cell, kept = balance(x, v, g)
        sums = np.bincount(cell*3+g, weights=wt, minlength=300).reshape(100, 3)
        if not np.allclose(sums, sums[:, :1]) or not np.isfinite(tags).all():
            raise ValueError("Unequal matched mass")
        tests.append(dict(effect=effect, fractionRetained=kept, keptCells=int((sums[:, 0]>0).sum())))
    return dict(controls=lane.pin(path), counts=counts, fixtures=tests,
                rule="Each retained cell gives each group the smallest of its three counts as total weight. Recompute in every writer draw.",
                limit="Constructed balance checks only. The prior direction was chosen after seeing these data.")


def build(week, name, check):
    start = time.monotonic()
    data = {"TP187-build": gradient, "TP188-build": strength, "TP191-build": matching}[name](week, check)
    return dict(data, seconds=time.monotonic()-start, stage="constructed fixture", calibrated=False)
