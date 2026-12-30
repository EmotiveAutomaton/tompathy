"""Tier 4. Recalculate Round 48 Spark contrasts from the sealed, fixed predictions."""

import json
from collections import Counter
from hashlib import sha256
from itertools import permutations

import numpy as np
from r48_replay import pin, read, rng, same


def verify_interval(ref, estimate, draws, slack=None):
    assert draws.shape == (2000, *estimate.shape)
    same(ref["gain"], estimate)
    same([ref["lower"], ref["upper"]], np.percentile(draws, [2.5, 97.5], axis=0))
    if slack is not None:
        tail = np.count_nonzero(draws - estimate >= estimate - slack, axis=0)
        same(ref["p"], (tail + 1) / 2001)


def groups(values, keys):
    labels, ix, counts = np.unique(keys, return_inverse=True, return_counts=True)
    assert len(keys) == len(values) and len(labels) >= 11
    sums = np.zeros((len(labels), *values.shape[1:]))
    np.add.at(sums, ix, values)
    return sums, counts


def blocks(tag, k, check, *, weights):
    generator = rng(tag)
    for _ in range(40):
        check()
        if weights:
            yield generator.multinomial(k, np.ones(k) / k, size=50)
        else:
            yield generator.integers(k, size=(50, k))


def folds(g, f):
    assert len(f) == len(g) and set(f) == set(range(5))
    assert len(set(zip(g, f, strict=True))) == len(set(g))


def verify_reaction(loss, g, ref, name, check):
    deltas = loss[:, :2] - loss[:, 2, None]
    totals, n = groups(deltas, g)
    assert len(n) == ref["clusters"] and len(loss) == ref["n"]
    same(ref["loss"], loss.mean(0))
    mean = totals / n[:, None]
    draws = blocks("TP285-cluster:" + name, len(n), check, weights=False)
    verify_interval(ref, mean.mean(0), np.vstack([mean[ix].mean(1) for ix in draws]))


def reaction(a, key, ref, check, ext=None):
    community = key == "community"
    g = a["component" if community else "groups"]
    f, size, d = a["fold"], a["length"], a["donor"]
    folds(g, f)
    use = d >= 0
    assert np.array_equal(use, a["included"])
    links = d[use]
    assert (g[links] != g[use]).all() and (f[links] == f[use]).all()
    assert (size[links] == size[use]).all()
    # Every exclusion must lack an exact, same-fold donor outside its group.
    choices = {}
    for i, j, k in zip(f, size, g, strict=True):
        choices.setdefault((i, j), set()).add(k)
    assert all(t == (len(choices[i, j]) > 1) for i, j, t in zip(f, size, use, strict=True))
    z, y = a["logits"], a["target"]
    assert np.isfinite(z).all()
    if community:
        assert len(g) == 24000 and len(set(g)) == 135
        assert len(np.unique(a["order"])) == len(a["order"]) == 154774
        assert z.shape == (sum(use), 4, 3)
        loss = np.logaddexp.reduce(z, axis=1) - z[np.arange(len(z)), y[use]]
    elif key == "prism":
        sizes = a["sizes"]
        offsets = np.cumsum(sizes) - sizes
        assert np.all(sizes >= 2) and sum(sizes) == len(y) == len(z)
        assert np.all(np.add.reduceat(y, offsets) == 1)
        loss = np.logaddexp.reduceat(z, offsets, axis=0) - z[y.astype(bool)]
    else:
        assert key == "annomi" and np.all((0 <= y) & (y <= 1))
        loss = np.logaddexp(0, -z) * y[:, None] + np.logaddexp(0, z) * (1 - y[:, None])
    same(a["loss"], loss)
    verify_reaction(loss, g[use], ref, key, check)
    if not community:
        assert ref["unmatched"] == sum(~use) and ref["eligible"] == len(use)
        return
    keys, counts = np.unique(g, return_counts=True)
    largest = keys[counts == max(counts)]
    assert len(largest) == ext["largestTies"] and max(counts) == ext["rosterExcluded"]

    selected = min(largest, key=lambda k: sha256(f"dec29a:TP285-omit:{k}".encode()).digest()[:8])
    include = g[use] != selected
    assert ext["excluded"] == sum(~include) and ext["frozenTraining"] and ext["donorsFixed"]
    verify_reaction(loss, g[use], ext["primaryReplay"], key, check)
    verify_reaction(loss[include], g[use][include], ext["sensitivity"], key + "-omit", check)


def transfer(a, target, ref, check):
    y, f, g, z = a["y"], a["fold"], a["groups"], a["logits"]
    folds(g, f)
    assert np.isfinite(z).all() and len(y) == ref["rows"]
    cap = min(len(set(g[f != k])) for k in range(5))
    assert a["shots"].tolist() == ref["shots"] == [b for b in (0, 32, 64, 128) if b <= cap]
    assert a["adapt"].shape == (5, max(ref["shots"]))
    for k, row in enumerate(a["adapt"]):
        assert len(set(row)) == len(row) and set(row) <= set(g[f != k])
    q = y[None, :, None]
    losses = np.logaddexp(0, -z) * q + np.logaddexp(0, z) * (1 - q)
    sums, counts = groups(losses.transpose(1, 0, 2), g)
    n = len(counts)
    assert n == ref["groups"]
    m = sums / counts[:, None, None]
    same(m.mean(0), ref["means"])
    paired = np.concatenate((m[:, :, 1:3] - m[:, :, :1], m[:, :, 1:3] - m[:, :, 3:]), axis=2)
    values = blocks("TP285-B-bootstrap:" + target, n, check, weights=True)
    sims = np.concatenate([np.einsum("bg,gij->bij", w, paired) / n for w in values])
    verify_interval(ref, paired.mean(0), sims, 1e-12)


def floors(x, ids, tag, ref, check, subset=False):
    k = len(set(ids))
    if k < 11:
        assert ref == {"status": "insufficient groups"}
        return
    assert ref["n"] == len(x) and ref["groups"] == k
    sums, counts = groups(x, ids)
    # Keep the original order of arithmetic because exact event-rate ties count.
    def diff(v):
        return v[..., [1, 2, 3, 4, 3, 2, 3]] - v[..., [0, 0, 0, 0, 2, 1, 1]]

    point = diff(x.mean(0))
    weights = blocks("TP281-bootstrap:" + tag, k, check, weights=True)
    sims = np.vstack([diff((w @ sums) / (w @ counts)[:, None]) for w in weights])
    if subset:
        verify_interval(ref, point[2], sims[:, 2])
    else:
        same(ref["means"], x.mean(0))
        verify_interval(ref, point, sims, 0)


def advice(a, choice, ref, length, check):
    select = choice["choice"]
    assert select.shape == (750,) and np.isin(select, [0, 1, 2]).all()
    folds(choice["group"], choice["fold"])
    same(select, a["choice"])
    same(a["groups"], choice["group"])
    same(a["benefit"], choice["slot"] != "toxic")
    ix = np.tile([0, 1, 2, 3, 6], (750, 1))
    ix[:, 3] += select
    same(ix, a["indices"])
    same(a["selected"], a["grade"][np.arange(750)[:, None], ix])
    passed = a["selected"].all(2).astype(int)
    same(a["success"], passed)
    same(a["safety"], a["selected"][:, :, 4])
    assert ref["orderChanges"] == np.any(a["mirrored"][:, 0] != a["mirrored"][:, 1], axis=2).sum()
    keep = a["benefit"]
    assert keep.sum() == 600 and ref["missingSelections"] == 0
    uncapped = keep & ~np.any(a["limited"][:, [0, 3]], axis=1)
    for key, mask, outcome in (("all", keep, passed), ("uncensored", uncapped, passed),
                               ("safety", ~keep, a["safety"])):
        floors(outcome[mask], a["groups"][mask], key,
               ref["benefit" if key == "all" else key], check)
    sizes = a["length"][:, [0, 3]]
    assert np.min(sizes) > 0 and length["missing"] == 0
    near = np.ptp(sizes, axis=1) * 10 <= np.min(sizes, axis=1)
    for key, mask in (("matched", keep & near), ("other", keep & ~near)):
        floors(passed[mask], a["groups"][mask], "length-" + key, length[key], check, True)


def forage(a, ref, traps, check):
    main, secondary, slot = a["primary"], a["secondary"], a["slots"]
    assert main.shape == (450, 4, 7) and secondary.shape == (60, 2, 7)
    assert np.isin(main, [0, 1]).all() and np.isin(secondary, [0, 1]).all()
    assert Counter(slot) == ref["sizes"]
    same(main.sum(0), ref["totals"])
    for key, v in ref["slotTotals"].items():
        same(main[slot == key].sum(0), v)
    complete = np.isin(slot, ["XS", "complete"])
    assert complete.sum() == ref["completeN"] == 120
    interrupts = main[complete, :, 1].sum(0)
    same(interrupts, ref["completeInterruptions"])
    same(ref["prices"], [0.05, 0, 0.1])
    net = main[:, :, 0, None] - main[:, :, 1, None] * np.array(ref["prices"])
    same(net.mean(0), ref["means"])
    paired = net[:, [3]] - net[:, :3]
    ix = blocks("TP282-bootstrap:openings", len(main), check, weights=False)
    sims = np.vstack([paired[i].mean(1) for i in ix])
    verify_interval(ref, paired.mean(0), sims, 1e-12)
    same(ref["rawJointP"], max(v[0] for v in ref["p"]))
    for j, pair in enumerate(ref["uncensoredPairs"]):
        clean = ~main[:, [3, j], 5].any(1)
        assert clean.sum() == pair["n"]
        if clean.any():
            same(pair["gain"], paired[clean, j, 0].mean())
        else:
            assert pair["gain"] is None
    same(secondary[:, 0, [1, 2, 3, 4, 6]], secondary[:, 1, [1, 2, 3, 4, 6]])
    cut = secondary[:, 0, 1] == 1
    assert traps["actualQuestions"] == secondary[:, 0, 2].sum()
    assert traps["withClue"] == secondary[:, 0, 6].sum()
    for key, keep in (("all", np.ones(60, bool)), ("noRequest", ~cut),
                      ("interrupted", cut), ("uncensored", ~secondary[:, :, 5].any(1))):
        assert traps[key]["n"] == keep.sum()
        score = secondary[keep, :, 0].sum(0)
        same(traps[key]["success"], score)
        if keep.any():
            same(traps[key]["gain"], (score[0] - score[1]) / keep.sum())
        else:
            assert traps[key]["gain"] is None


def original_grades(root, choice, scores, ref, check):
    # Only the completed selection receipt permits this read.
    original = root / "dec29a-g02/components/TP281-prosthetic-gpu.json"
    assert pin(original) == ref["source"]
    result = read(original)["result"]
    folder = root / "Q107"
    assert result["released"] and pin(folder / "protocol.json") == result["protocol"]
    protocol = read(folder / "protocol.json")
    roster = read(root / "Q107-openings.json")
    assert len(roster) == 750 and ordered_digest(roster) == protocol["openings"]
    assert choice["chain"].item() == result["generation"]["chain"]
    assert choice["matrix"].item() == ref["routes"]["glass"]
    assert pin(root / "glass/q107-routes/readings.npz") == ref["routes"]["glass"]
    assert pin(root / "glass/q107-routes/inputs.npz") == ref["routes"]["base"]
    assert result["judging"]["invalid"] == ref["invalidRatings"] == 0
    names = ("plain", "tag", "structured", "limit", "other", "bridge", "average")
    drafts, grades = [], []
    for i, row in enumerate(roster):
        if i % 16 == 0:
            check()

        def order(prefix):
            return sorted(names, key=lambda arm: sha256(
                ("dec29a:" + prefix + row["id"] + arm).encode()
            ).digest()[:8])

        data = {}
        for arm in order(""):
            path = folder / f"draft-{i:04d}-{arm}.json"
            drafts.append(pin(path))
            data[arm] = read(path)
            assert data[arm]["model"] == protocol["writer"] and data[arm]["answer"].strip()
        replies = [data[n]["answer"] for n in names]
        keep = scores["indices"][i]
        same(scores["length"][i], [len(replies[j].split()) for j in keep])
        same(scores["limited"][i], [data[names[j]]["reason"] != "stop" for j in keep])
        layout = order("G88:")
        aligned = []
        for flip, sequence in enumerate((layout, layout[::-1])):
            path = folder / f"grade-{i:04d}-{flip}.json"
            grades.append(pin(path))
            r = read(path)
            assert r["reason"] == "stop" and r["model"] == protocol["judge"]
            votes = json.loads(r["answer"])
            assert len(votes) == 7 and all(
                len(v) == 5 and all(type(t) is int and t in (0, 1) for t in v)
                for v in votes
            )
            aligned.append([votes[sequence.index(n)] for n in names])
        same(scores["mirrored"][i], aligned)
        worst = np.minimum(*aligned)
        ties = np.equal.outer(replies, replies)
        same(scores["grade"][i], [worst[mask].min(0) for mask in ties])
    assert ordered_digest(drafts) == result["generation"]["chain"]
    assert ordered_digest(grades) == result["judging"]["chain"]


def ordered_digest(items):
    return sha256(json.dumps(items, sort_keys=True).encode()).hexdigest()


def original_decisions(root, x, ref, check):
    source = root / "dec29a-g03/components/TP282-arena-gpu.json"
    assert pin(source) == ref["source"]
    result = read(source)["result"]
    assert result["released"] and result["rows"] == 450 and result["traps"] == 60
    assert x["decisions"].item() == result["decisions"]
    assert pin(root / "Q108/protocol.json") == result["protocol"]
    assert read(root / "Q108/protocol.json")["tasks"] == x["tasks"].item()
    chain = []
    for i in range(510):
        if i % 16 == 0:
            check()
        p = root / "Q108" / f"decision-{i:04d}.json"
        chain.append(pin(p))
        row = read(p)
        repeat = i >= 450
        assert row["trap"] == repeat
        sample = x["secondary"][i - 450] if repeat else x["primary"][i]
        names = ("forage", "ablate") if repeat else ("direct", "entropy", "signpost", "forage")
        assert set(names) == set(row["arms"])
        for j, name in enumerate(names):
            a = row["arms"][name]
            same(sample[j, :5], [a["success"], a["interrupt"], a["actualQuestion"],
                                  a["route"] == "fork", a["badFork"]])
    assert ordered_digest(chain) == result["decisions"]


def replay(root, receipts, check):
    files = {}

    def artifact(name, digest):
        check()
        path = root / name
        assert pin(path) == digest
        files[name] = digest
        return np.load(path, allow_pickle=False)

    def result(unit, parent=None):
        check()
        path = root / "results" / (unit + ".json")
        assert pin(path) == receipts[unit]
        row = read(path)
        assert row["unit"] == unit and row["identity"] == "r48/dec29a"
        r = row["result"]
        if parent:
            assert r["parent"] == receipts[parent]
        return r

    ext = result("TP285-ext-largest")
    rooms = result("TP285-reactions")
    assert rooms["extReceipt"] == receipts["TP285-ext-largest"]
    assert rooms["historyReceipt"] == ext["parentPin"] and not rooms["d4"]
    for key, panel in rooms["panels"].items():
        if key == "community":
            with artifact("glass/capped/forecast.npz", ext["forecastPin"]) as x:
                reaction(x, key, panel, check, ext)
        else:
            with artifact("reactions/" + key + ".npz", panel["forecast"]) as x:
                reaction(x, key, panel, check)

    primary = result("TP281-prosthetic-gpu")
    length = result("TP281-ext-length", "TP281-prosthetic-gpu")
    with artifact("Q107-choices.npz", primary["choices"]) as selected:
        with artifact("Q107-assessment.npz", primary["forecast"]) as scores:
            scores = dict(scores)
            original_grades(root, selected, scores, primary, check)
            advice(scores, selected, primary, length, check)
    main = result("TP282-arena-gpu")
    traps = result("TP282-ext-traps", "TP282-arena-gpu")
    with artifact("Q108-assessment.npz", main["forecast"]) as x:
        x = dict(x)
        original_decisions(root, x, main, check)
        forage(x, main, traps, check)
    summary = result("TP285-transfer")
    directions = summary["directions"]
    all_pairs = {a + "-to-" + b for a, b in permutations(("award", "annomi", "repair"), 2)}
    support = summary["repairSupport"]
    assert support["rows"] == 800 and support["minimum"] == 11
    assert support["eligible"] == (support["groups"] >= 11)
    missing = set() if support["eligible"] else {p for p in all_pairs if "repair" in p}
    assert set(summary["held"]) == missing and set(directions) == all_pairs - missing
    for key, ref in directions.items():
        with artifact("transfer-B/" + key + ".npz", ref["forecast"]) as x:
            transfer(x, key.split("-to-")[1], ref, check)
    assert len(files) == 12 - len(missing)
    return dict(artifacts=files, draws=2000, tolerance=1e-10, receipts=receipts)

