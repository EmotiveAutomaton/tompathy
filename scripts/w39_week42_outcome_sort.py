"""TP177-sort. Use the frozen outcome roster once per question and preserve source blocks."""
import json
import math
import time
from collections import defaultdict
from statistics import fmean

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_r44_inventory import agree
from w39_week42_topup_labels import COVERAGE_PIN, ROOT, question_id

MANIFEST = "week42/inputs/tp177-sort-pins.json"
PIN = "c05e2600608ac845038a666ff367fa4908cf5214707a45fb3fd68ae42ecbe299"
KINDS = ("NET", "SINGLE", "OTHERS")
DRAWS = 2000


def inputs(week):
    """Check report and source identities without joining labels to measured leads."""
    require_pin(week / MANIFEST, PIN)
    require_pin(week / ROOT / "coverage.json", COVERAGE_PIN)
    coverage = lane.read(week / ROOT / "coverage.json")
    rows = coverage["outcomes"]
    if len(rows) != 60 or len({row["id"] for row in rows}) != 60:
        raise ValueError("TP177 needs exactly 60 distinct questions")
    parents = {}
    for name, item in lane.read(week / MANIFEST).items():
        path = week.parents[1] / "docs/exchange/r42" / item["path"]
        require_pin(path, item["sha256"])
        data = lane.read(path)
        if data["unit"] != name or data["aggregate"]["unit"] != name:
            raise ValueError("Wrong source report")
        if name in coverage["formA"] and data["sourceReceiptPin"] != coverage["formA"][name]["parentPin"]:
            raise ValueError("Changed TP163 parent")
        if name == "TP177-agree":
            require_pin(week / "cards/TP177-agree/result.json", data["sourceReceiptPin"])
        parents[name] = data["aggregate"]
    links = {(ref["unit"], ref["forecast"], row["id"]) for row in rows for ref in row["tp163"]}
    if len(links) != 38 or links != {
        (unit, name, key) for unit, route in coverage["formA"].items()
        for name, key in route["routes"].items()
    }:
        raise ValueError("Forecast coverage changed")
    if any(row["id"] != question_id(row["source"], row["outcome"]) for row in rows):
        raise ValueError("Inconsistent question identity")
    return rows, parents


def corrected(form, name):
    if form["void"] or name not in form["scores"]:
        raise ValueError("Unscored or void registered outcome")
    value = form["scores"][name]["lead_corrected"]["est"]
    if not math.isfinite(value):
        raise ValueError("Nonfinite lead")
    return float(value)


def panels(rows, parents):
    """Keep the early talk panel in history and the full panel only in the prospective arm."""
    out = {"historical": {}, "TP160": {}, "TP163": {}, "prospective": {}}
    counts = defaultdict(int)
    for row in rows:
        key, name = row["id"], row["outcome"]
        base, routes = [], []
        for unit in row["tp160"]:
            source = parents[unit]
            form = source["panels"][source["primary"]]["results"]["registered"]
            base.append(corrected(form, name))
            counts["tp160"] += 1
            if unit == "TP160-talk-early":
                full = parents["TP160-talk"]
                form = full["panels"][full["primary"]]["results"]["registered"]
                out["prospective"][key] = corrected(form, name)
        for route in row["tp163"]:
            source = parents[route["unit"]]
            forecast = route["forecast"]
            item = source["pairs"][forecast] if "pairs" in source else source
            forms = item["forms"]
            which = item.get("registered", "signed" if "signed" in forms else "length")
            form = forms[which]
            score, = form["score_names"]
            if score not in (forecast, name):
                raise ValueError("Forecast is not the bound question")
            routes.append(corrected(form, score))
            counts["tp163"] += 1
        if base:
            out["TP160"][key] = fmean(base)
        if routes:
            out["TP163"][key] = fmean(routes)
        out["historical"][key] = fmean(base + routes)
    if dict(counts) != {"tp160": 58, "tp163": 38} or len(out["prospective"]) != 1:
        raise ValueError("Review eligibility before changing the roster")
    return out


def source_sort(records, levels, check, *, seed=177):
    """Quantities are equally weighted over sources. Contrasts need both arms in a source."""
    groups = defaultdict(list)
    seen = set()
    for key, source, label, value in records:
        if key in seen or label not in levels or not math.isfinite(value):
            raise ValueError("Duplicate label, unknown class or nonfinite estimate")
        seen.add(key)
        groups[source].append((label, value))
    table = {}
    for label in levels:
        n, means, diffs = 0, [], []
        null = np.zeros(DRAWS)
        rng = np.random.default_rng(seed)
        for source in sorted(groups):
            check()
            codes, values = zip(*groups[source], strict=True)
            y = np.asarray(values, dtype=float)
            mask = np.asarray(codes) == label
            count = int(mask.sum())
            n += count
            if not count:
                continue
            means.append(float(y[mask].mean()))
            if count == len(mask):
                continue
            diffs.append(float(y[mask].mean() - y[~mask].mean()))
            # An independent uniform permutation within every source in each draw.
            assignment = rng.permuted(np.broadcast_to(mask, (DRAWS, len(mask))), axis=1)
            null += ((assignment * y).sum(axis=1) / count -
                     ((~assignment) * y).sum(axis=1) / (len(mask) - count))
        entry = dict(outcomes=n, sources=len(means), mixedSources=len(diffs))
        table[label] = entry
        if n < 6:
            entry.update(word="could not say", reason="fewer than six outcomes")
            continue
        entry["meanLead"] = fmean(means)
        if not diffs:
            entry.update(word="could not say", reason="no source has both groups")
            continue
        delta = fmean(diffs)
        null /= len(diffs)
        entry.update(word="description", difference=delta, draws=DRAWS,
                     band=np.quantile(null, [.025, .975]).tolist(),
                     atOrBelow=int(np.count_nonzero(null <= delta + 1e-12)),
                     atOrAbove=int(np.count_nonzero(null >= delta - 1e-12)))
    return table


def measure(week, check):
    start = time.monotonic()
    rows, parents = inputs(week)
    evidence = agree(week, check)
    if any(parents["TP177-agree"][name] != value for name, value in evidence.items()):
        raise ValueError("Changed reader agreement")
    projections = panels(rows, parents)
    b = dict(lane.read(week / ROOT / "B-codes-only.json"))
    w = {}
    with (week / "jobs/G61/W-r43_outcome/rows.jsonl").open(encoding="utf8") as f:
        for line in f:
            item = json.loads(line)
            w[item["id"]] = item["values"]
    metadata = {entry["id"]: entry["source"] for entry in rows}
    tables = {}
    for pos, (field, levels) in enumerate([("kind", KINDS), ("time", ("FORWARD", "NOT"))]):
        agreement = evidence["fields"][field]
        k = agreement["kappa"]
        if k is None or k < .6:
            tables[field] = dict(kappa=k, word="could not say", reason="undefined or below .6")
            continue
        labels = {key: v[field] for key, v in w.items()
                  if v and b[key] and v[field] == b[key].split()[pos]}
        if len(labels) != agreement["equal"]:
            raise ValueError("Reconstructed paired count differs")
        tables[field] = dict(kappa=k, agreeing=len(labels), panels={
            panel: source_sort([(key, metadata[key], labels[key], score)
                                for key, score in scores.items() if key in labels], levels, check)
            for panel, scores in projections.items()})
    return dict(manifestPin=PIN, coveragePin=COVERAGE_PIN, fields=tables, draws=DRAWS,
                seed=177, counts={key: len(values) for key, values in projections.items()},
                seconds=time.monotonic() - start,
                limit="Historical summaries are descriptive. A repeated question counts once. "
                      "The full talk panel supplies only one prospective outcome. "
                      "No timing inference from a constant label.")

