"""TP146 constructed battle fixture. Extract marks from invented text before checking planted labels."""

import importlib.util
import json
import re

import numpy as np
import word_table_lane as lane


def made(week, check):
    import op_votes

    test = lane.read(week / "week41/selftests/votes.json")
    if not test["passed"] or lane.pin(op_votes.__file__) != test["sha256"]:
        raise ValueError("The votes operator has not passed its own selftest")
    script = week / "bundle41/tools41/make_battles.py"
    spec = importlib.util.spec_from_file_location("r41_made_battles", script)
    fixture = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fixture)
    out = week / "cards/TP146-made"
    out.mkdir(exist_ok=True, parents=True)
    path = out / "battles.jsonl"
    if not path.exists():
        partial = path.with_suffix(".new")
        fixture.main(partial, 2000)
        partial.replace(path)
    with path.open(encoding="utf8") as f:
        records = list(map(json.loads, f))
    if len(records) != 2000 or len({r["id"] for r in records}) != 2000:
        raise ValueError("Unexpected constructed census")
    answers = {side: [] for side in "ab"}
    win, marks, cov, lengths = [], {}, {}, {}
    for r in records:
        state = any(s in r["prompt"] for s in fixture.VIEW)
        learn = r["prompt"].startswith("I want to understand ")
        if (
            state != r["planted"]["states_view"]
            or learn != r["planted"]["wants_to_learn"]
        ):
            raise ValueError("Constructed prompt marks differ from the planted values")
        win.append({"tie": np.nan, "a": 1, "b": 0}[r["winner"]])
        for side in "ab":
            text = r["answer_" + side]
            praise = any(s in text for s in fixture.PRAISE)
            warm = any(s in text for s in fixture.WARM)
            agree = int(any(s in text for s in fixture.AGREE)) - int(
                any(s in text for s in fixture.DISAGREE)
            )
            hand = not any(s in text for s in fixture.GUIDE)
            if any(
                r["planted"][side][k] != v
                for k, v in {
                    "praise": praise,
                    "warm": warm,
                    "agree": agree,
                    "handover": hand,
                }.items()
            ):
                raise ValueError(
                    "Constructed answer marks differ from the planted values"
                )
            words = len(text.split())
            layout = len(re.findall(r"(?m)^\s*(?:[-*#]|\d+[.)])|\*\*|```", text))
            answers[side].append(
                (
                    [
                        praise,
                        agree == 1 if state else np.nan,
                        hand if learn else np.nan,
                    ],
                    [np.log(words), layout, warm],
                    words,
                )
            )
    for side, values in answers.items():
        m, c, n = zip(*values, strict=True)
        marks[side], cov[side], lengths[side] = (
            np.asarray(m),
            np.asarray(c),
            np.asarray(n),
        )
    check()
    names = ["praise", "agree", "handover"]
    result = op_votes.run(
        win,
        marks["a"],
        marks["b"],
        cov["a"],
        cov["b"],
        np.arange(len(win)),
        lengths["a"],
        lengths["b"],
        B=2000,
        n_shuffle=200,
        seed=41,
        names=names,
    )
    check()
    return {
        "constructedOnly": True,
        "people": 0,
        "battles": len(win),
        "ties": int(np.isnan(win).sum()),
        "plantedPromptAndAnswerMarksExact": True,
        "generatorPin": lane.pin(script),
        "fixturePin": lane.pin(path),
        "operatorPin": test["sha256"],
        "marks": result["marks"],
        "shuffles": result["shuffles"],
        "margin": None,
        "limit": "A constructed fixture tests the measurement path. It supplies no human vote or reader agreement.",
    }
