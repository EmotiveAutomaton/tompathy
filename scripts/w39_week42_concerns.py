"""Length and valence comparisons and whole-writer controls for the Wave 3 concerns."""

import os
import sys
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from scipy.stats import spearmanr
from w39_rosters import staged
from w39_source import WAVES
from w39_week42_cards import qualified
from w39_week42_event_shuffles import OPERATOR_PIN, donors
from w39_week42_lead import answer_panel, claim_word, margins, sample_writers
from w39_week42_parent_pairs import signed
from w39_week42_wave_pairs import CALIBRATION
from w39_worry_followup import MAPPING, concern_arrays, load_answers

PARENT = "3d1d86506894bd5cb254a995e5b10e6f488961383c7f368795a6aa5748957fb4"


def inputs(week):
    path = week / "cards/TP94g/result.json"
    require_pin(path, PARENT)
    parent = lane.read(path)
    rows = staged(week, WAVES)
    source = week / "jobs/Q39" / WAVES
    answers = load_answers(source, rows, "B-need")
    require_pin(MAPPING, parent["control"]["mapPin"])
    needs, names, x, y, people, pairs = concern_arrays(
        rows, answers, lane.read(MAPPING)["items"]
    )
    records = [r for r in rows if r["wave"] == 3 and r["kind"] == "long"]
    if people != [r["writer"] for r in records] or len(set(people)) != 1152:
        raise ValueError("Concern rows differ from the original 1,152 Wave 3 writers")
    if needs != parent["readingOrder"] or names != parent["outcomeOrder"]:
        raise ValueError("The original need or outcome columns changed")
    expected = parent["tables"]["result"]["pairs"]
    replay = {}
    for (j, k), old in zip(pairs, expected, strict=True):
        value = float(spearmanr(x[:, j], y[:, k], nan_policy="omit").statistic)
        replay[names[k]] = {
            "observed": value,
            "parent": old["own"],
            "matches": bool(np.isclose(value, old["own"], atol=1e-8, rtol=0)),
        }
    pins = {
        "parent": PARENT,
        "needAnswers": lane.pin(source / "done.json"),
        "mapping": lane.pin(MAPPING),
        "source": lane.pin(week / "sources" / (WAVES + ".json")),
    }
    return parent, names, x, y, people, pairs, records, replay, pins


def appraisals(week, records, check):
    path = week / "cards/TP163-cal-waves/result.json"
    require_pin(path, CALIBRATION)
    cal = lane.read(path)["sources"]["waves"]
    w, wp = answer_panel(week, "G54", 6693)
    b, bp = answer_panel(week, "Q79", 8536)
    sampled, _, sample_pin = sample_writers(week, "waves", check)
    sample = set(sampled)
    if (
        cal["sourcePins"]["G54"],
        cal["sourcePins"]["Q79"],
        cal["sourcePins"]["sample"],
    ) != (wp, bp, sample_pin):
        raise ValueError("The original two-reader calibration differs")
    ids = [r["id"] for r in records]
    first = signed(np.asarray([w[k] for k in ids], float))
    selected = [i for i, k in enumerate(ids) if k in sample]
    second = signed(np.asarray([b[ids[i]] for i in selected], float))
    other = first[selected]
    ok = np.isfinite(other) & np.isfinite(second)
    agree = float(np.corrcoef(other[ok], second[ok])[0, 1]) if ok.sum() > 1 else None
    sizes = np.array([len(r["text"].split()) for r in records])
    if min(sizes) <= 0:
        raise ValueError("Empty third-wave long narrative")
    return (
        np.column_stack((np.log(sizes), first)),
        cal,
        {"writers": int(ok.sum()), "pearson": agree},
        {
            "calibration": CALIBRATION,
            "readerW": wp,
            "readerB": bp,
            "sample": sample_pin,
        },
    )


def run(week, unit, check):
    parent, names, x, y, people, pairs, records, replay, pins = inputs(week)
    directory = week / "cards" / unit
    if unit == "TP164-TP94g":
        import op_own_cross as op

        require_pin(Path(op.__file__), OPERATOR_PIN)
        pins["operator"] = OPERATOR_PIN
        counts = dict.fromkeys(names, 0)
        for draw in range(200):
            check()
            path = directory / f"{draw:03}.json"
            binding = {"pins": pins, "draw": draw}
            if path.exists():
                saved = lane.read(path)
                if saved["binding"] != binding:
                    raise ValueError("The saved concern shuffle has different inputs")
                words = saved["words"]
            else:
                order = donors(np.zeros(len(people), int), draw, unit=unit)
                z = op.run(x[order], y, pairs, np.arange(len(people)), B=2000, seed=23)
                words = {
                    label: op.verdict(z, pair, "above")["verdict"]
                    for label, pair in zip(names, pairs, strict=True)
                }
                lane.write(path, {"binding": binding, "words": words})
            if set(words) != set(names) or any(
                w not in {"met", "missed", "undecided", "void"} for w in words.values()
            ):
                raise ValueError("Incomplete original-rule shuffle")
            for k, word in words.items():
                counts[k] += word == "met"
            lane.write(
                directory / "progress.json",
                {"at": lane.now(), "completeShuffles": draw + 1, "totalShuffles": 200},
            )
        return {
            "unit": unit,
            "pins": pins,
            "writers": len(people),
            "replay": replay,
            "original": parent["tables"]["verdicts"],
            "shuffles": 200,
            "rows": {
                k: {"met": n, "share": n / 200, "void": n > 20}
                for k, n in counts.items()
            },
            "method": "Each writer donated her full vector of marks to another writer. The original three cross comparisons and 2,000 writer resamples were retained in every draw.",
        }
    op = qualified(week, "lead")
    plain, cal, agr, extra = appraisals(week, records, check)
    pins.update(extra, operator=lane.pin(week / "bundle42/ops/op_lead.py"))
    eligible = (
        agr["writers"] >= 100 and agr["pearson"] is not None and 0 < agr["pearson"] <= 1
    )
    c = cal if eligible else {"state": "correction unavailable"}
    output = {}
    for label, (j, k) in zip(names, pairs, strict=True):
        forms = {}
        for form, data, rel in (
            ("length", plain[:, :1], [1.0]),
            ("signed", plain, [1.0, agr["pearson"]] if eligible else None),
        ):
            check()
            path = directory / (label + "-" + form + ".json")
            binding = {"pins": pins, "pair": label, "form": form}
            if path.exists():
                rec = lane.read(path)
                if rec["binding"] != binding:
                    raise ValueError("Different inputs in saved concern contrast")
                z = rec["result"]
            else:
                z = op.run(
                    y[:, k],
                    x[:, j],
                    data,
                    group=np.asarray(people),
                    rel_b=rel,
                    score_names=[label],
                )
                lane.write(path, {"binding": binding, "result": z})
            forms[form] = z
        rule = claim_word(op, forms["signed"], forms["length"], c)
        primary = label in ("body", "money")
        output[label] = {
            "role": "primary" if primary else "descriptive",
            "forms": forms,
            "rule": rule,
            "word": rule["forClaim"] if primary else "descriptive",
            "replay": replay[label],
        }
    return {
        "unit": unit,
        "writers": len(people),
        "texts": len(records),
        "pins": pins,
        "agreement": agr,
        "pairs": output,
        "margins": margins(c)[:2],
        "method": "One third-wave long narrative and its reported concerns per writer. The held-out plain comparison uses the length and signed pleasantness of that same narrative. Acceptance is the export label for belonging.",
    }


def measure(week, name, check):
    from w39_cpu import guarded_child

    out = week / "cards" / name / "operator-result.json"
    cmd = [sys.executable, "-B", str(Path(__file__).resolve()), str(week), name]
    if not out.exists() and guarded_child(cmd, check):
        raise RuntimeError("The concern comparison stopped before its aggregate")
    saved = lane.read(out)
    if saved["unit"] != name or saved["pins"]["parent"] != PARENT:
        raise ValueError("The saved concern result has another parent")
    return saved


if __name__ == "__main__":
    from w39_lock import check
    from w39_week42 import use_operators

    wk, unit = Path(sys.argv[1]), sys.argv[2]
    use_operators(wk)
    lane.write(
        wk / "cards" / unit / "operator-result.json",
        run(wk, unit, lambda: check(wk, Path(os.environ["W39_BLOCK_DIR"]))),
    )
