"""TP297 W1. Descriptive multiscale stability of frozen TP292 maps, W only."""

import hashlib
from collections import defaultdict
from pathlib import Path
import zipfile

import numpy as np
from scipy.special import softmax

import word_table_lane as lane
from r46_features import batchwrite
from r49_waveproof import check_shapes
from r50_diagnostics import inputs, labels, readfit
from r50_lock import seed
from r50_speech import ORDER, receipt

UNIT = "TP297-limb-W1"
COUNTS = (10, 13)
CLOCKS = (125, 250, 500, 1000)
PANEL = "seamless"
METRICS = ("pitchDeltaHz", "rmsDeltaDb", "lowHighDb", "formantSpeed", "tokensPerSecond")


def projected(state, support, fit, stored=None):
    """Restore half-ticks under the same quarter mean. Compare the original projection."""
    n = len(support) // 2
    mass = support.reshape(n, 2).astype(float)
    if not n or np.any(mass <= 0):
        raise ValueError("Missing complete half-tick")
    half = state[: 2*n, 2:6].reshape(n, 2, 3072)
    weights = (mass / mass.sum(1, keepdims=True)).astype("f")
    quarter = np.einsum("ijk,ij->ik", half, weights)
    centre = quarter.mean(0)
    matrix = fit["matrix"]
    computed = ((quarter - centre - fit["center"]) @ matrix).astype("f")
    error = 0.0
    if stored is not None:
        if stored.shape != computed.shape:
            raise ValueError("Held projection row count")
        error = float(np.max(np.abs(computed - stored)))
        if not np.allclose(computed, stored, rtol=1e-5, atol=1e-5):
            raise ValueError("Held projection differs")
        computed = stored
    x = (half.reshape(2*n, -1) - centre - fit["center"]) @ matrix
    if not np.isfinite(x).all() or not np.isfinite(computed).all():
        raise ValueError("Non-finite projection")
    return x, computed.astype(float), error


def edge_counts(winner, section, k):
    """Adjacent and fixed one-second lag, with exact section permutation means."""
    if section not in (8, 16, 32, 64):
        raise ValueError("Unregistered window duration")
    rows = len(winner)
    width = section // 8
    if not rows:
        return np.zeros((2, 4))
    # Only the last section can have an incomplete second.
    which = np.arange(rows) // section
    freq = np.bincount(which * k + winner, minlength=(which[-1]+1)*k).reshape(-1, k)
    n = freq.sum(1)
    chance = (freq * (freq-1)).sum(1) / np.maximum(1, n * (n-1))
    adj = np.flatnonzero(which[:-1] == which[1:])
    per_second = np.arange(len(winner) // width) * width
    common = per_second[:-1]
    common = common[which[common] == which[common+width]]
    return np.asarray([
        [rows, len(ix), np.sum(winner[ix] == winner[ix + jump]), chance[which[ix]].sum()]
        for ix, jump in ((adj, 1), (common, width))
    ])


def scores_at_clocks(short, quarter, fit, k):
    seq = []
    p = None
    for ms in CLOCKS:
        if ms == 125:
            x = short
        else:
            step = ms // 250
            x = quarter[:len(quarter)//step*step].reshape(-1, step, quarter.shape[1]).mean(1)
        logits = ((x - fit["mu"]) / fit["scale"]) @ fit[f"fixed{k}"].T
        if ms == 250:
            p = softmax(logits, axis=1)
        seq.append(edge_counts(logits.argmax(1), 8000 // ms, k))
    a = np.stack(seq)
    assert np.all(a[:, 1, 1] == a[0, 1, 1])
    return a, p


def speech_rate(turns, n):
    total, used = np.zeros(n), np.zeros(n, int)
    for start, end, rate in turns:
        if not (0 <= start < end <= n and rate >= 0 and np.isfinite(rate)):
            raise ValueError("Broken matched clock")
        used[start:end] += 1
        total[start:end] += rate
    return np.where(used == 1, total, np.nan)


def turn_map(root, old):
    source = old / "strangers/matched.npz"
    assert lane.pin(source) == lane.read(root/"results/TP293-bind.json")["result"]["matched"]
    turns = defaultdict(list)
    with np.load(source, allow_pickle=False) as z:
        keys, seconds, cue = z["keys"], z["seconds"], z["x"]
        tokens = cue[:, :64].sum(1)
        assert len(keys) == len(seconds) == len(tokens) == 12444
        assert np.all(seconds > 0) and np.allclose(np.log1p(tokens), cue[:, -3])
        for (i, _, a, b), rate in zip(keys, tokens/seconds, strict=True):
            turns[int(i)].append((a, b, rate))
    return turns


def acoustic(a, turns):
    """Undefined pitch, formant, boundary and rate measurements remain missing."""
    a = a.astype(float)
    n = len(a)
    rms2 = a[:, 16]**2 + a[:, 17]**2
    db = 10 * np.log10(np.maximum(rms2, 1e-12))
    tilt = 10 * np.log10(np.maximum(a[:, 8], 1e-12) / np.maximum(a[:, 10], 1e-12))
    pitch = a[:, 0]
    form = a[:, 4:7]
    ok = (form > 0).all(1)
    cols = np.full((n, len(METRICS)), np.nan)
    cols[1:, 0] = np.where((pitch[1:] > 0) & (pitch[:-1] > 0), np.diff(pitch), np.nan)
    cols[1:, 1] = np.diff(db)
    cols[:, 2] = tilt
    cols[1:, 3] = np.where(ok[1:] & ok[:-1], 4*np.linalg.norm(np.diff(form, axis=0), axis=1), np.nan)
    cols[:, 4] = speech_rate(turns, n)
    cols[::32, :2] = np.nan
    cols[::32, 3] = np.nan
    return cols, 10 * np.log10(max(1e-12, rms2.mean()))


def profiles(p, features):
    """Exact single, pair, none or many. Also record simultaneous support in any set."""
    k = p.shape[1]
    hit = (p > .15).astype(np.int64)
    total = hit.sum(1)
    i, j = np.triu_indices(k, 1)
    # Index by a bit mask. Very small lookups for K <= 13.
    table = np.full(2**k, k+len(i)+1, int)
    table[0] = k+len(i)
    table[1 << np.arange(k)] = np.arange(k)
    table[(1 << i) + (1 << j)] = k + np.arange(len(i))
    code = table[hit @ (1 << np.arange(k))]
    assert np.array_equal(code == k+len(i)+1, total >= 3)
    size = k+len(i)+2
    counts = [np.bincount(code, minlength=size)]
    for column in features.T:
        valid = np.isfinite(column)
        counts.append(np.bincount(code[valid], minlength=size))
        counts.append(np.bincount(code[valid], column[valid], minlength=size))
    return np.column_stack(counts), hit.T @ hit


def summarize_profile(atlas, joint):
    k = len(joint)
    i, j = np.triu_indices(k, 1)
    exposure = np.diag(joint).astype(float)
    expected = exposure[i] * exposure[j] / atlas[:, 0].sum()
    empty = joint[i, j] == 0
    assert np.all(joint[i, j] >= atlas[k:-2, 0])
    return np.array([k, len(i), np.count_nonzero(empty),
                     np.count_nonzero(empty & (expected >= 5)),
                     np.count_nonzero(atlas[:k, 0]), np.count_nonzero(atlas[k:-2, 0])])


def metrics(totals):
    result = []
    for row, name in zip(totals, ("single", "pair", "none", "many"), strict=True):
        result.append(dict(kind=name, quarters=int(row[0]), features={
            key: [int(n), float(s/n) if n else None]
            for key, (n, s) in zip(METRICS, row[1:].reshape(-1, 2), strict=True)
        }))
    return result


def estimate(values, rng, groups):
    ids, ix = np.unique(groups, return_inverse=True)
    x = np.zeros((len(ids), *values.shape[1:]))
    np.add.at(x, ix, values)
    weights = rng.multinomial(len(ids), np.full(len(ids), 1/len(ids)), 2000)
    draws = (weights @ x.reshape(len(ids), -1)).reshape(2000, *x.shape[1:])
    point = x.sum(0)
    out = {}
    for j, kind in enumerate(("adjacent", "oneSecond")):
        rows = []
        for i, ms in enumerate(CLOCKS):
            n, edges, matches, expected = point[i, j]
            samples = draws[:, i, j]
            good = samples[:, 1] > 0
            boot = (samples[good, 2]-samples[good, 3]) / samples[good, 1]
            rows.append(dict(ms=ms, windows=int(n), edges=int(edges), matched=int(matches),
                             observed=float(matches/edges) if edges else None,
                             chance=float(expected/edges) if edges else None,
                             excess=float((matches-expected)/edges) if edges else None,
                             draws=len(boot), ci=np.quantile(boot, [.025, .975]).tolist()
                             if len(boot) == 2000 else None))
        out[kind] = rows
    return dict(groups=len(ids), **out)


def paired(levels, code, actor, matches, left, right, key):
    """Within the exact actor and carrier cells. Give each paired actor equal weight."""
    cells = defaultdict(lambda: defaultdict(list))
    for j in np.flatnonzero(np.isin(code, (left, right))):
        cells[int(actor[j]), int(matches[j])][code[j]].append(levels[j])
    by_actor = defaultdict(list)
    for (person, _), pair in cells.items():
        if left in pair and right in pair:
            by_actor[person].append([np.mean(pair[left]), np.mean(pair[right])])
    if not by_actor:
        return dict(pairs=0, cells=len(cells))
    columns = []
    for samples in by_actor.values():
        a = np.asarray(samples)
        bins = np.floor(a / 2).astype(int)
        mass = [np.bincount(col + 100, minlength=201)/len(a) for col in bins.T]
        columns.append(np.concatenate([a.mean(0), *mass]))
    x = np.asarray(columns)
    rng = np.random.default_rng(seed(UNIT + ":" + key))
    n = len(x)
    draws = rng.multinomial(n, np.full(n, 1/n), 2000)
    means = np.vstack([x.mean(0), draws @ x/n])
    delta = means[:, 0]-means[:, 1]
    shared = np.minimum(means[:, 2:203], means[:, 203:]).sum(1)
    return dict(actors=n, cells=len(cells), pairs=sum(map(len, by_actor.values())),
                means=means[0, :2].tolist(), difference=float(delta[0]),
                ci=np.quantile(delta[1:], [.025, .975]).tolist(), overlap=float(shared[0]),
                overlapCI=np.quantile(shared[1:], [.025, .975]).tolist())

def hooks(old, extract, inventories, panels):
    """Only elicitation codes and matching cells. No waveform is decoded."""
    from r46_bind import checked_file
    from r49_studio import LABELS, roster

    result = {}
    table, signatures = roster(old, "C3b", extract)
    assert signatures == [v[0] for v in inventories["C3b"]]
    ix, actor, level = panels["C3b"]
    assert np.array_equal(actor, table["person"][ix])
    result["subesco"] = paired(
        level, np.asarray(LABELS)[table["y"][ix]], actor, table["carrier"][ix],
        "disgust", "neutral", "subesco",
    )
    names, _ = labels(old, "C3", extract, inventories["C3"])
    assert len(names) == 1085
    result["vivaeTargetLabels"] = int(np.count_nonzero(np.isin(
        names, ("disgust", "gag", "gagging", "retch", "retching")
    )))
    archive = checked_file("ravdess-audio-validation", "Audio_Speech_Actors_01-24.zip")
    with zipfile.ZipFile(archive) as z:
        files = sorted(m for m in z.namelist() if m.lower().endswith(".wav")
                       and not Path(m).name.startswith("."))
    assert len(files) == len(inventories["speech"]) == 1440
    codes, match = [], []
    for name, (sig, _, _) in zip(files, inventories["speech"], strict=True):
        data = extract["operator"] + extract["weights"] + "speech"
        data += hashlib.sha256(name.encode()).hexdigest() + name
        assert hashlib.sha256(data.encode()).hexdigest() == sig
        emotion, strength, statement, repeat = Path(name).stem.split("-")[2:6]
        codes.append(emotion if strength == "01" else "other")
        match.append(int(statement+repeat))
    ix, actor, level = panels["speech"]
    for key, a, b in (("ravdessDisgust", "07", "01"), ("ravdessHappy", "03", "02")):
        result[key] = paired(
            level, np.asarray(codes)[ix], actor, np.asarray(match)[ix], a, b, key
        )
        assert result[key]["actors"] == 24 and result[key]["pairs"] == 96
    return result


def chart_indices(fit, items, words):
    if words is not None:
        for i, row in enumerate(items):
            if row[2] >= 4000:
                yield i, int(words[i]), None
        return
    addresses = fit["addresses"]
    edges = np.r_[0, np.flatnonzero(np.diff(addresses[:, 0])) + 1, len(addresses)]
    for a, b in zip(edges[:-1], edges[1:], strict=True):
        index, _, group = addresses[a]
        assert b-a == items[index][2]//4000
        assert np.all(addresses[a:b, 2] == group)
        assert np.array_equal(addresses[a:b, 1], np.arange(b-a))
        yield int(index), int(group), slice(a, b)


def record(path, item, fit, loc, turns):
    sig, pin, size = item
    if lane.pin(path) != pin:
        raise ValueError("Source pin differs from signed feature inventory")
    with np.load(path, allow_pickle=False) as z:
        data = {k: z[k] for k in ("signature", "samples", "tail", "states", "support", "acoustic")}
    n = check_shapes(data, size, sig)
    a = data["acoustic"][:, :22]
    if loc is not None:
        assert np.array_equal(a, fit["acoustic"][loc])
    stored = None if loc is None else fit["held"][loc]
    short, full, err = projected(data["states"], data["support"][:2*n], fit, stored)
    fields, level = acoustic(a, turns)
    return short, full, err, fields, level


def run_chart(old, out, tag, j, entry, opened, items, words, turns, check, update):
    keys = ["matrix", "center", "scale", "mu", "fixed10", "fixed13"]
    if words is None:
        keys += ["addresses", "acoustic", "held"]
    fit = {field: opened[field] for field in keys}
    records, clocks = [], []
    matrices = {}
    for k in COUNTS:
        size = k + k*(k-1)//2 + 2
        matrices["chart"+str(k)] = np.zeros((size, 1 + 2*len(METRICS)))
        matrices["joint"+str(k)] = np.zeros((k, k), dtype=np.int64)
    for i, g, loc in chart_indices(fit, items, words):
        check()
        path = old / "wave125" / tag / f"{i:05}.npz"
        short, full, error, fields, level = record(path, items[i], fit, loc, turns.get(i, ()))
        block = []
        for k in COUNTS:
            values, p = scores_at_clocks(short, full, fit, k)
            block.append(values)
            atlas, joint = profiles(p, fields)
            matrices["chart"+str(k)] += atlas
            matrices["joint"+str(k)] += joint
        clocks.append(block)
        records.append([i, g, len(full), error, level])
        update(tag, len(full))
    assert words is not None or sum(x[2] for x in records) == entry["available"]
    data = dict(meta=np.asarray(records), edges=np.asarray(clocks), **matrices)
    assert all(np.isfinite(x).all() for x in data.values())
    target = out / f"multiscale-{j:02}.npz"
    assert not target.exists()
    batchwrite(target, **data, source=entry["artifact"], binding=lane.pin(out/"plan.json"))
    with np.load(target, allow_pickle=False) as z:
        assert all(np.array_equal(z[k], v) for k, v in data.items())
    return data, lane.pin(target)


def reduce_panel(tag, rows, items):
    meta = np.vstack([v["meta"] for v in rows])
    ix, groups = (a.astype(int) for a in meta[:, :2].T)
    lengths = np.array([v[2]//4000 for v in items])
    assert np.array_equal(np.sort(ix), np.flatnonzero(lengths))
    assert np.array_equal(meta[:, 2], lengths[ix])
    edges = np.concatenate([v["edges"] for v in rows])
    assert edges.shape == (len(ix), 2, 4, 2, 4)
    sizes = np.column_stack([lengths[ix]*2, lengths[ix], lengths[ix]//2, lengths[ix]//4])
    assert np.all(edges[:, :, :, :, 0] == sizes[:, None, :, None])
    assert np.all(edges[..., 2:] >= 0) and np.all(edges[..., 2:] <= edges[..., 1:2]+1e-8)
    values = {}
    for j, k in enumerate(COUNTS):
        rng = np.random.default_rng(seed(UNIT+":time:"+tag))
        summary = estimate(edges[:, j], rng, groups)
        shape = []
        types = []
        for row in rows:
            atlas, joint = row["chart"+str(k)], row["joint"+str(k)]
            shape.append(summarize_profile(atlas, joint))
            types.append(np.vstack([atlas[:k].sum(0), atlas[k:-2].sum(0), atlas[-2:]]))
        totals = np.sum(types, axis=0)
        assert totals[:, 0].sum() == lengths.sum()
        values[str(k)] = dict(**summary, profile=metrics(totals),
                              support=np.sum(shape, axis=0).tolist())
    result = dict(quarters=int(lengths.sum()), clips=len(ix), emptyClips=len(items)-len(ix),
                  charts=len(rows), replayMax=float(meta[:, 3].max()) if tag != "tess" else None,
                  models=values)
    return result, (ix, groups, meta[:, 4])


def run(root, out, check):
    from r49_studio import roster

    check()
    fits, primary = inputs(root)
    old = root.parents[1] / "r49/dec30a"
    assert lane.pin(old/"continuation.json") == lane.read(root/"STAGE1")["previous"]
    extract = receipt(old, "TP287-extract")
    proof = lane.read(root / "results/TP292-bind.json")["result"]
    assert extract["panels"] == proof["panels"] and extract["resolution"] == 125
    assert extract["acoustic"] == 250 and not extract["causal"]
    assert fits["ticks"] == 2361086 and fits["external"] == 21620
    assert extract["names"][:11] == ["pitchHz", "pitchSpread", "pitchSlope", "voiced",
                                     "f1", "f2", "f3", "spacing", "lowPower", "midPower", "highPower"]
    assert extract["names"][16:18] == ["level", "levelSpread"]
    turns = turn_map(root, old)
    panels, clips, inventories, saved = {}, {}, {}, []
    source = hashlib.sha256()
    total = done = 0

    def update(panel, n):
        nonlocal done, total
        done += 1
        total += n
        if done == 1 or done % 100 == 0 or total == proof["ticks"]:
            lane.write(out/"progress.json", dict(step="multiscale", panel=panel, files=done,
                                                charts=len(saved), done=total, total=proof["ticks"]))

    for tag in ORDER:
        check()
        index = old / "wave125" / tag / "index.json"
        assert lane.pin(index) == proof["panels"][tag]["index"]
        items = inventories[tag] = lane.read(index)
        for _, h, _ in items:
            source.update(bytes.fromhex(h))
        charts = [e for e in fits["artifacts"] if e["panel"] == tag]
        words = None
        if tag == "tess":
            chart = fits["artifacts"][15]
            assert (chart["panel"], chart["fold"], chart["half"]) == ("crema", 0, 0)
            charts = [chart]
            table, signatures = roster(old, tag, extract)
            assert signatures == [e[0] for e in items]
            words = table["carrier"]
        results = []
        for entry in charts:
            with readfit(root, entry) as fit:
                j = len(saved)
                assert (tag == "tess" and j == 55) or j == entry["index"]
                data, h = run_chart(old, out, tag, j, entry, fit, items, words,
                                    turns if tag == PANEL else {}, check, update)
            saved.append(dict(index=j, source=entry["index"], panel=tag, pin=h))
            results.append(data)
        panels[tag], clips[tag] = reduce_panel(tag, results, items)
        assert panels[tag]["quarters"] == proof["panels"][tag]["ticks"]
    assert source.hexdigest() == proof["proof"]["chain"]
    assert len(saved) == 56 and total == proof["ticks"] == 2382706
    assert done + sum(v["emptyClips"] for v in panels.values()) == proof["inputs"]
    check()
    contrasts = hooks(old, extract, inventories, clips)
    return dict(source=primary["inputs"], features=source.hexdigest(), pins=saved, panels=panels,
                hooks=contrasts, ticks=total, files=done, bootstrap=2000, newExtractions=0,
                oriented=False, causal=False, holm=False)
