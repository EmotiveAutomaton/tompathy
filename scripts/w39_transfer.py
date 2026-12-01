"""TP107(d), matched out-of-source targets for the supplied taught-head operator."""

import csv
import os

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_cards import event_inputs
from w39_episodes import number
from w39_event import GEN
from w39_source import SCALES, SUPPORT, WAVES
from w39_waves import frozen, per_text

TARGETS = ("anxious", "calm")
LIMIT = (
    "Crowd-enVENT's anxious and calm fields are 1–7 personality self-descriptions. "
    "The release averages answers across participations for some writers. "
    "Their transfer correlations cannot validate a feeling during a particular event. "
    "The need-support mood items refer to the recalled episode."
)


def prepare(week, check):
    """Export two explicitly commissioned numeric targets keyed to existing opaque study IDs."""
    folder = week / "copies"
    original = (
        week.parent / "readers/data/crowd-enVent2023/corpus/crowd-enVent_generation.tsv"
    )
    require_pin(original, GEN)
    meta = lane.read(folder / "events.json")
    require_pin(folder / "events.npz", meta["pin"])
    with np.load(folder / "events.npz", allow_pickle=False) as event:
        ids = event["id"]
    values = []
    with original.open(encoding="utf-8-sig", newline="") as stream:
        for i, (entry, ident) in enumerate(
            zip(
                csv.DictReader(stream, delimiter="\t", quoting=csv.QUOTE_NONE),
                ids,
                strict=True,
            )
        ):
            if i % 128 == 0:
                check()
            if lane.string_pin("R37:23:envent:" + entry["text_id"]) != ident:
                raise ValueError("Event target identity or order differs")
            row = [
                float(entry[k]) if entry[k] not in ("", "NA") else np.nan
                for k in TARGETS
            ]
            if any(not (np.isnan(v) or 1 <= v <= 7) for v in row):
                raise ValueError("Self-description outside the provider scale")
            values.append(row)
    if len(values) != 6600:
        raise ValueError("Incomplete event target panel")
    path = folder / "event-targets.npz"
    tmp = path.with_suffix(".partial")
    with tmp.open("wb") as stream:
        np.savez_compressed(stream, id=ids, values=values)
    os.replace(tmp, path)
    lane.write(
        folder / "event-targets.json",
        {
            "file": path.name,
            "pin": lane.pin(path),
            "generation": GEN,
            "originalRoster": meta["pin"],
            "targets": TARGETS,
            "rows": len(ids),
            "limit": LIMIT,
        },
    )


def measure(week, card, check):
    import op_taught as taught

    if card != "TP107d":
        raise ValueError("Unregistered transfer")
    if (
        lane.read(week / "cards/TP107a/result.json")["control"]["happinessControl"]
        != "passed"
    ):
        raise ValueError("The registered held-out happiness control is unavailable")
    rows, data = frozen(week, WAVES, ("x", "ten", "worry"), check)
    _, (writers, waves, _), train_y, _, train_x = per_text(rows, data)
    event, features, _ = event_inputs(week)
    path = week / "copies/event-targets.npz"
    receipt = lane.read(path.with_suffix(".json"))
    if (
        receipt["generation"] != GEN
        or tuple(receipt["targets"]) != TARGETS
        or receipt["originalRoster"] != lane.read(week / "copies/events.json")["pin"]
    ):
        raise ValueError("Transfer target binding differs")
    require_pin(path, receipt["pin"])
    with np.load(path, allow_pickle=False) as target:
        lookup = {ident: i for i, ident in enumerate(target["id"])}
        if len(lookup) != 6600 or set(lookup) != set(event["id"]):
            raise ValueError("Event transfer rosters differ")
        event_y = target["values"][[lookup[ident] for ident in event["id"]]]
    support, support_x = frozen(week, SUPPORT, ("x",), check)
    subset = [
        i for i, r in enumerate(support) if float(r["measures"]["study"]) in (3, 6)
    ]
    if len(subset) != 396:
        raise ValueError("The mood-rated studies differ")
    items = (
        ("depressed", "unhappy"),
        ("angry", "frustrated"),
        ("happy", "joyful", "pleased", "enjoyment"),
    )
    support_y = np.array(
        [
            [
                np.mean([number(support[i]["measures"].get(k)) for k in ks])
                for ks in items
            ]
            for i in subset
        ]
    )
    tables = {}
    panels = (
        ("events", ("anxiety", "relaxation"), features["x"], event_y, event["writer"]),
        (
            "needSupport",
            ("sadness", "anger", "happiness"),
            support_x["x"][subset],
            support_y,
            [support[i]["writer"] for i in subset],
        ),
    )
    for name, ratings, test_x, test_y, who in panels:
        check()
        result = taught.transfer(
            train_x,
            train_y[:, [SCALES.index(k) for k in ratings]],
            writers,
            test_x,
            test_y,
            np.unique(who, return_inverse=True)[1],
            strata_train=waves,
            n_perm=200,
            B=2000,
            seed=23,
        )
        tables[name] = {
            "ratings": ratings,
            "result": result,
            "verdicts": {
                k: taught.verdict(result, i, "readable") for i, k in enumerate(ratings)
            },
        }
    return {
        "card": card,
        "counts": {
            "trainingTexts": len(train_x),
            "trainingWriters": len(np.unique(writers)),
            "eventReports": len(event_y),
            "eventWriters": len(set(event["writer"])),
            "moodReports": len(subset),
        },
        "tables": tables,
        "control": {
            "writerDisjointTrainingControl": "TP107a",
            "orderedEventTargets": True,
        },
        "sourcePins": {"eventTargets": lane.pin(path.with_suffix(".json"))},
        "limit": LIMIT,
    }
