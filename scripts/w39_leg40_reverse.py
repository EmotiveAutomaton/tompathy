"""TP134 event-to-chat direction, preserving the original forward calls."""

import hashlib
from pathlib import Path

import numpy as np
import word_table_lane as lane
from day_need import NEEDS
from w39_key_events import load_panels
from w39_leg40 import write
from w39_leg40_matrix import as_keys


def measure(week, check):
    import op_factored as op

    (chat, events), counts = load_panels(week, False, False, False, check)
    baseline = week / "cards/TP115-events/result.json"
    signs = week / "cards/TP116/result.json"
    earlier = lane.read(baseline)["tables"]
    source_signs = lane.read(signs)["tables"]
    out = week / "cards/TP134-reverse"
    table = {}
    levels = list(range(list(NEEDS).index("none")))
    ekeys, ckeys = as_keys(events), as_keys(chat)
    for j, label in enumerate(events["labels"]):
        for role, a in ekeys.items():
            check()
            key = role + "/" + label
            path = out / "cells" / (role + "-" + label + ".json")
            if not path.exists():
                result = op.run(
                    events["y"][:, j],
                    a,
                    chat["y"][:, chat["labels"].index(label)],
                    ckeys[role],
                    chat["writer"],
                    levels,
                    B=2000,
                    seed=23,
                )
                cell = {
                    k: v
                    for k, v in result.items()
                    if k.startswith(("skill_", "diff_", "n_", "df_"))
                    or k in ("void", "reason")
                }
                verdicts = {}
                for kind, old in earlier[key]["verdicts"].items():
                    reverse = op.verdict(
                        result, kind, m=0.0039 if kind == "prod_about_as_well" else None
                    )["word"]
                    verdicts[kind] = {
                        "forward": old["word"],
                        "reverse": reverse,
                        "bothMet": old["word"] == reverse == "met",
                    }
                cell.update(
                    verdicts=verdicts,
                    smallerMargin=op.verdict(result, "prod_about_as_well", m=0.0013)[
                        "word"
                    ],
                )
                write(path, cell)
            table[key] = lane.read(path)
            write(
                out / "progress.json",
                {"cells": len(table), "total": len(ekeys) * len(events["labels"])},
            )
    sketch = {
        role: {
            kind: {
                "chat": source_signs["chat/" + role]["verdicts"][kind]["word"],
                "events": source_signs["events/" + role]["verdicts"][kind]["word"],
            }
            for kind in source_signs["chat/" + role]["verdicts"]
        }
        for role in ckeys
    }
    write(
        out / "result.json",
        {
            "card": "TP134-reverse",
            "counts": counts,
            "tables": table,
            "sketch": sketch,
            "priorMatrixPin": lane.pin(baseline),
            "priorSketchPin": lane.pin(signs),
            "operatorPin": lane.pin(Path(op.__file__)),
            "scope": "Use the original .0039 paired-source margin for like-for-like comparisons and also report the stricter .0013 margin because no separate chat margin was registered. TP116 estimates signs separately within each source. Its saved signs are reused.",
            "limit": "A directional difference can reflect the size or elicitation of the fit source. Story-only fits are a separate part of this card.",
        },
    )
    return 0


def story_halves(writers):
    unique = np.unique(writers)
    order = sorted(
        unique,
        key=lambda key: hashlib.sha256(("TP134:story:" + str(key)).encode()).digest(),
    )
    first = np.isin(writers, order[::2])
    if not first.any() or first.all() or set(writers[first]) & set(writers[~first]):
        raise ValueError("Story halves are not writer-disjoint")
    return first


def stories(week, check):
    import op_factored as factored
    import op_sign_match as sign
    from w39_leg40_matrix import sketch
    from w39_story_keys import held_panel

    panel, counts = held_panel(week, check, include_scores=True)
    who = panel["writer"]
    half = story_halves(who)
    levels = list(range(list(NEEDS).index("none")))
    out = week / "cards/TP134-stories"
    tables, sketches = {}, {}
    tests = (
        "prod_about_as_well",
        "free_beats_prod",
        "free_beats_add",
        "prod_beats_add",
    )
    labels = panel["labels"]
    valence = {
        k: 1 if k in ("SEEKING", "PLAY", "CARE", "LUST", "PRIDE") else -1
        for k in labels
    }
    for role, marks in as_keys(panel).items():
        check()
        sig = out / "cells" / f"sketch-{role}.json"
        if not sig.is_file():
            result = sign.run(
                {k: panel["scores"][:, j] for j, k in enumerate(labels)},
                marks,
                levels,
                sketch(labels),
                labels,
                who,
                valence=valence,
                n_shuffle=1000,
                B=2000,
                seed=23,
            )
            write(
                sig,
                {
                    "cells": result["n_scorable"],
                    "share": result["match_share"],
                    "writers": result["n_writers"],
                    "calls": {
                        k: sign.verdict(result, k)["word"]
                        for k in (
                            "sketch_beats_shuffles",
                            "sketch_beats_within_valence",
                        )
                    },
                },
            )
        sketches[role] = lane.read(sig)
        for j, ch in enumerate(labels):
            key = f"{role}/{ch}"
            tables[key] = {}
            for direction, train in (("AtoB", half), ("BtoA", ~half)):
                check()
                path = out / "cells" / f"{direction}-{role}-{ch}.json"
                if not path.exists():
                    got = factored.run(
                        panel["y"][train, j],
                        {k: v[train] for k, v in marks.items()},
                        panel["y"][~train, j],
                        {k: v[~train] for k, v in marks.items()},
                        who[~train],
                        levels,
                        B=2000,
                        seed=23,
                    )
                    numbers = {
                        k: v
                        for k, v in got.items()
                        if k.startswith(("skill_", "diff_", "n_"))
                        or k in ("void", "reason")
                    }
                    numbers["calls"] = {
                        k: factored.verdict(
                            got, k, m=0.0013 if k == "prod_about_as_well" else None
                        )["word"]
                        for k in tests
                    }
                    write(path, numbers)
                tables[key][direction] = lane.read(path)
            write(
                out / "progress.json",
                {"channelReaderCells": len(tables), "total": len(labels) * 3},
            )
    write(
        out / "result.json",
        {
            "card": "TP134-stories",
            "source": "Recalled Hippocorpus story sentences with the registered changed-sentence marks.",
            "counts": counts,
            "writersA": len(np.unique(who[half])),
            "writersB": len(np.unique(who[~half])),
            "matrix": tables,
            "sketch": sketches,
            "operators": [
                lane.pin(Path(factored.__file__)),
                lane.pin(Path(sign.__file__)),
            ],
            "scope": "Alternating SHA-256 order of the frozen writer roster indices defines balanced, disjoint halves. The fitted matrix is evaluated in each direction. The fixed sketch has no training direction and is evaluated once on all usable marked sentences.",
            "limit": "These are changed sentences selected by a reader from recalled stories. Opposite directions reuse the same two writer groups and do not supply independent replications.",
        },
    )
    return 0
