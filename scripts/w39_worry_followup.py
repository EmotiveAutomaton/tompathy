"""Two prespecified follow-ups on the Worry Waves person-wave roster."""

import hashlib
import hmac
import json
from pathlib import Path

import numpy as np
import word_table_lane as lane
from day_need import NEEDS
from rapid_gpu import require_pin
from scipy.stats import spearmanr
from w39_cards import CHANNELS
from w39_rosters import staged
from w39_source import SCALES, WAVES, present, take, verify_stage
from w39_waves import NAMES, frozen, per_text

OUTCOMES = tuple(SCALES[1:])
MATCH = {
    "worry": "worry",
    "anger": "RAGE",
    "disgust": "DISGUST",
    "fear": "FEAR",
    "anxiety": "FEAR",
    "sadness": "SADNESS",
    "happiness": "PLAY",
}
MAPPING = Path(__file__).with_name("w39_concern_map.json")


def load_answers(folder, rows, arm, *, separate=False):
    receipt = lane.read(folder / "done.json")
    if separate:
        if arm != "C-direct":
            raise ValueError("Only the restricted C panel has a separate roster")
        entry = receipt["CCompleteWritersLong"]
        if len(rows) != entry["rows"]:
            raise ValueError("The restricted reader panel has a different size")
        path = folder / arm / "rows.jsonl"
        require_pin(folder / arm / "protocol.json", entry["protocolPin"])
        require_pin(path, entry["rowsPin"])
    else:
        path = folder / "rows.jsonl"
        require_pin(path, receipt["rowsPin"])
    result = []
    with path.open(encoding="utf8") as stream:
        for i, (row, answer) in enumerate(
            zip(rows, map(json.loads, stream), strict=True)
        ):
            if row["id"] != answer["id"]:
                raise ValueError("The registered source and reader IDs differ")
            if separate and (
                answer["index"] != i or answer["binding"] != entry["protocolPin"]
            ):
                raise ValueError("The separate reader arm differs from its protocol")
            result.append(answer["values"] if separate else answer["values"][arm])
    return result


def concern_arrays(rows, answers, mapping):
    needs = list(NEEDS)
    named = sorted({v for v in mapping.values() if v is not None})
    if set(named) != {"belonging", "body", "money"} or len(mapping) != 12:
        raise ValueError("Unregistered concern mapping")
    marks, outcomes, people = [], [], []
    for row, answer in zip(rows, answers, strict=True):
        if row["wave"] != 3 or row["kind"] != "long":
            continue
        concerns = row["concerns"]
        expected = {"ccaq_worry_" + key + "_wave3" for key in mapping}
        if {k for k in concerns if k.startswith("ccaq_worry_")} != expected:
            raise ValueError("Concern columns differ from the registered map")
        scores = {}
        for key, need in mapping.items():
            if need is None:
                continue
            val = concerns["ccaq_worry_" + key + "_wave3"]
            if present(val):
                number = float(val)
                if number not in range(1, 10):
                    raise ValueError("Worry item outside the released 1–9 scale")
                scores.setdefault(need, []).append(number)
        if answer is not None and answer["need"] not in needs:
            raise ValueError("Unexpected need label")
        marks.append(
            [
                np.nan if answer is None else int(answer["need"] == need)
                for need in needs
            ]
        )
        outcomes.append([np.mean(scores[n]) if n in scores else np.nan for n in named])
        people.append(row["writer"])
    if len(people) != len(set(people)) or not people:
        raise ValueError("Expected one third-wave long report per writer")
    pairs = [(needs.index(n), j) for j, n in enumerate(named)]
    return needs, named, np.asarray(marks), np.asarray(outcomes), people, pairs


def concern_table(rows, answers, mapping):
    import op_own_cross as op

    needs, named, marks, outcomes, people, pairs = concern_arrays(rows, answers, mapping)
    result = op.run(
        marks,
        outcomes,
        pairs,
        np.arange(len(people)),
        B=2000,
        seed=23,
    )
    return {
        "card": "TP94g",
        "counts": {
            "writers": len(people),
            "usableByConcern": dict(
                zip(named, np.isfinite(outcomes).sum(axis=0).tolist())
            ),
        },
        "control": {"uniqueWriterWave": True, "mapPin": lane.pin(MAPPING)},
        "readingOrder": needs,
        "outcomeOrder": named,
        "tables": {
            "result": result,
            "verdicts": {
                n: op.verdict(result, p, "above") for n, p in zip(named, pairs)
            },
        },
        "limit": "These are one-wave associations between reader marks and the writer’s current worries. Only unambiguous item meanings received a need label.",
    }


def chosen_emotions(week, check):
    root = verify_stage(WAVES, check)
    key = (week / "sources" / (WAVES + ".salt")).read_bytes()
    if len(key) != 32:
        raise ValueError("Worry Waves source key differs")
    columns = ["chosen_emotion_wave" + str(j) for j in (1, 2, 3)]
    result = {}
    for row in take(
        root / "raw/real_world_worry_waves_dataset.csv",
        {"id", "prolific_id", *columns}.__contains__,
        {"tables": {}},
    ):
        person = row["prolific_id"]
        if not present(person) or person.casefold() == "removed":
            if not present(row["id"]):
                raise ValueError("Missing released writer key")
            person = "release:" + row["id"]
        writer = hmac.new(key, person.encode(), hashlib.sha256).hexdigest()
        for wave, col in enumerate(columns, 1):
            label = row[col].strip().lower()
            if (writer, wave) in result or (present(label) and label not in OUTCOMES):
                raise ValueError("Unregistered or duplicated chosen emotion")
            result[writer, wave] = label if present(label) else None
    return result


def independent_ranks(values, weights):
    _, group = np.unique(values, return_inverse=True)
    counts = np.bincount(group, weights=weights)
    mid = np.cumsum(counts) - (counts - 1) / 2
    return mid[group]


def manual_correlation(x, y, weights):
    a = independent_ranks(x, weights)
    b = independent_ranks(y, weights)
    if weights.sum() == 0:
        return np.nan
    a -= np.average(a, weights=weights)
    b -= np.average(b, weights=weights)
    den = np.sqrt(np.dot(weights, a * a) * np.dot(weights, b * b))
    return np.dot(weights, a * b) / den if den else np.nan


def paired(values, who, check, draws=2000):
    """Rerank both predictions on a common roster on every whole-person draw."""
    keep = np.isfinite(values).all(1)
    v = values[keep]
    people, idx = np.unique(who[keep], return_inverse=True)
    result = {"rows": len(v), "writers": len(people)}
    if len(people) < 2 or any(len(np.unique(col)) < 2 for col in v.T):
        return dict(
            result,
            estimate=None,
            interval=None,
            validDraws=0,
            reason="Insufficient paired variation",
        )
    from op_keys_carry import _wcorr, _wranks

    def single(w):
        a = manual_correlation(v[:, 0], v[:, 1], w)
        return a if v.shape[1] == 2 else manual_correlation(v[:, 0], v[:, 2], w) - a

    point = single(np.ones(len(v)))
    direct = spearmanr(v[:, 0], v[:, 1]).statistic
    if v.shape[1] == 3:
        direct = spearmanr(v[:, 0], v[:, 2]).statistic - direct
    if not np.isclose(point, direct, atol=1e-10):
        raise ValueError("The independent point estimates differ")
    rng = np.random.default_rng(23)
    samples = []
    for offset in range(0, draws, 24):
        check()
        n = min(24, draws - offset)
        counts = rng.multinomial(
            len(people), np.full(len(people), 1 / len(people)), size=n
        )
        w = counts[:, idx].astype(float)
        ranks = [_wranks(col, w) for col in v.T]
        with np.errstate(invalid="ignore", divide="ignore"):
            first = _wcorr(ranks[0], ranks[1], w)
            delta = first if v.shape[1] == 2 else _wcorr(ranks[0], ranks[2], w) - first
        independent = [single(weights) for weights in w]
        if not np.allclose(delta, independent, atol=1e-10, equal_nan=True):
            raise ValueError("Independent whole-writer resamples differ")
        samples.extend(delta[np.isfinite(delta)])
    return dict(
        result,
        estimate=float(point),
        interval=np.quantile(samples, [0.025, 0.975]).tolist() if samples else None,
        validDraws=len(samples),
    )


def choice_table(values, names, expected):
    exact = possible = tied = used = 0
    for v, truth in zip(values, expected, strict=True):
        if truth is None or not np.isfinite(v).all():
            continue
        winners = np.flatnonzero(v == v.max())
        labels = set().union(*(names[i] for i in winners))
        used += 1
        tied += int(len(winners) > 1 or len(labels) > 1)
        possible += int(truth in labels)
        exact += int(len(winners) == 1 and labels == {truth})
    # A second implementation compares the best compatible column with every rival.
    reference = [0, 0, 0, 0]
    for scores, label in zip(values, expected, strict=True):
        if label is None or not all(map(np.isfinite, scores)):
            continue
        pairs = sorted(
            zip(scores, names, strict=True), key=lambda pair: pair[0], reverse=True
        )
        leaders = [labels for score, labels in pairs if score == pairs[0][0]]
        reference[0] += 1
        reference[1] += len(leaders) == 1 and leaders[0] == {label}
        reference[2] += any(label in labels for labels in leaders)
        reference[3] += len(leaders) > 1 or any(len(labels) > 1 for labels in leaders)
    if reference != [used, exact, possible, tied]:
        raise ValueError("Independent chosen-emotion counts differ")
    return {
        "used": used,
        "uniqueHits": exact,
        "possibleHits": possible,
        "ambiguousWinners": tied,
        "uniqueHitRate": exact / used if used else None,
        "possibleHitRate": possible / used if used else None,
    }


def direct_table(week, check):
    rows, d = frozen(week, WAVES, ("x", "ten", "worry"), check)
    reports = [row for row in rows if row["kind"] in ("long", "short")]
    _, (who, _, form), truth, obs, _ = per_text(rows, d)
    choices = chosen_emotions(week, check)
    declared = [choices[r["writer"], r["wave"]] for r in reports]
    matrix = {}
    for role, job in (("W", "G21"), ("B", "Q40"), ("C", "Q40")):
        subset = [
            r for r in reports if role != "C" or (r["kind"] == "long" and r["complete"])
        ]
        values = load_answers(
            week / "jobs" / job / WAVES, subset, role + "-direct", separate=role == "C"
        )
        merged = {r["id"]: value for r, value in zip(subset, values, strict=True)}
        matrix[role] = np.array(
            [
                [
                    np.nan if merged.get(r["id"]) is None else merged[r["id"]][k]
                    for k in SCALES
                ]
                for r in reports
            ]
        )
    frozen_all = d["ten"][
        [i for i, r in enumerate(rows) if r["kind"] in ("long", "short")]
    ]
    tables = {}
    for length, mask in (("long", form == 0), ("short", form == 1)):
        scores = {}
        chosen = {}
        labels = [v for v, keep in zip(declared, mask, strict=True) if keep]
        for name, a in matrix.items():
            chosen[name] = choice_table(a[mask], [{k} for k in SCALES], labels)
            chosen[name + "AmongEightOffered"] = choice_table(
                a[mask, 1:], [{k} for k in OUTCOMES], labels
            )
        ten = frozen_all[mask]
        sd = ten.std(axis=0)
        if not (sd > 0).any():
            raise ValueError("All frozen channels are constant")
        # Constant channels have no standardized rank. Unmapped winning channels count as misses.
        keep = sd > 0
        standardized = (ten[:, keep] - ten[:, keep].mean(0)) / sd[keep]
        mapped = [
            {k for k in OUTCOMES if MATCH.get(k) == name}
            for name, ok in zip(CHANNELS, keep, strict=True)
            if ok
        ]
        chosen["frozen"] = choice_table(standardized, mapped, labels)
        for j, k in enumerate(SCALES):
            columns = {role: a[mask, j] for role, a in matrix.items()}
            if k in MATCH:
                columns["frozen"] = obs[mask, NAMES.index(MATCH[k])]
            quantity = {}
            for role, col in columns.items():
                quantity[role] = paired(
                    np.column_stack((truth[mask, j], col)), who[mask], check
                )
            for left, right in (
                ("frozen", "W"),
                ("W", "B"),
                ("B", "C"),
                ("frozen", "B"),
            ):
                if left in columns:
                    quantity[right + "Minus" + left] = paired(
                        np.column_stack(
                            (truth[mask, j], columns[left], columns[right])
                        ),
                        who[mask],
                        check,
                    )
            scores[k] = quantity
        tables[length] = {"correlations": scores, "chosenEmotion": chosen}
    return {
        "card": "TP94f",
        "counts": {
            "long": int(sum(form == 0)),
            "short": int(sum(form == 1)),
            "writers": len(np.unique(who)),
        },
        "control": {"orderedInputs": True, "independentRankAndResampleChecks": True},
        "tables": tables,
        "limit": "Worry was outside the eight chosen-emotion options. Several emotions share FEAR; unmatched channels and reader ties are retained. C read only long texts. Short-text comparisons with C are unavailable.",
    }


def measure(week, name, check):
    if name == "TP94g":
        rows = staged(week, WAVES)
        answers = load_answers(week / "jobs/Q39" / WAVES, rows, "B-need")
        return concern_table(rows, answers, lane.read(MAPPING)["items"])
    if name == "TP94f":
        return direct_table(week, check)
    raise ValueError("Unregistered Worry Waves follow-up")
