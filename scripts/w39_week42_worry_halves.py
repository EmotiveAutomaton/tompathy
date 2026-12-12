"""Check the kept worry-score leads on the two original writer halves."""

import os
import sys
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_source import SCALES
from w39_waves import NAMES
from w39_week42_blocks import writer_halves
from w39_week42_cards import qualified
from w39_week42_lead import claim_word
from w39_week42_wave_pairs import centered_by_writer, crossfit_wave_adjustment, prepare

PARENTS = {"TP163-TP94a": "983d1276cb3704822d499b57c5b6384c1a098ed427557c00b079342ce45bc3bb",
           "TP163-TP94b": "288110e61a4833e3b0f6f27c64934f4595047d2d155d716af8efbc735c7ca4e5"}


def fit(week, name, check):
    parent_id = name.removeprefix("TP168-")
    path = week / "cards" / parent_id / "result.json"
    require_pin(path, PARENTS[parent_id])
    previous = lane.read(path)
    _, cal, x, y, plain, people, agreement, pins = prepare(week, parent_id, check)
    pair = previous["pairs"]["worry-worry"]
    if pair["word"] != "kept" or pins != previous["pins"] or agreement != previous["agreement"]:
        raise ValueError("This writer-half test requires the original kept worry forecast")
    op = qualified(week, "lead")
    half = writer_halves(list(people))
    _, idx = np.unique(np.repeat(people, 3), return_inverse=True)
    writer_folds = np.empty(len(people), int)
    writer_folds[np.random.default_rng([0, 0]).permutation(len(people))] = np.arange(len(people)) % 5
    folds = writer_folds[idx].reshape(-1, 3)
    target = y[:, :, SCALES.index("worry")]
    reading = x[:, :, NAMES.index("worry")]
    change = parent_id.endswith("94b")
    output = {}
    for h in (0, 1):
        keep = half == h
        groups = np.repeat(people[keep], 3)
        wave = np.tile(np.arange(3), keep.sum())
        f = folds[keep].ravel()
        variables = [a[keep] for a in (target, reading, *plain)]
        good = np.isfinite(variables[0]) & np.isfinite(variables[1])
        if not good.all() or len(set(groups)) != 576:
            raise ValueError("Original worry outcome or three-wave roster differs")
        if change:
            variables = [centered_by_writer(z, good).ravel() for z in variables]
        else:
            variables = [crossfit_wave_adjustment(z.ravel(), wave, f) for z in variables]
        yy, xx, length, pleasant = variables
        forms = {}
        for label, mat, rel in (("length", length[:, None], [1.]),
                                ("registered", np.column_stack((length, pleasant)), [1., agreement["pearson"]])):
            check()
            dest = week / "cards" / name / f"half-{h}-{label}.json"
            binding = {"half": h, "form": label, "pins": pins, "parent": PARENTS[parent_id]}
            if dest.exists():
                saved = lane.read(dest)
                if saved["binding"] != binding:
                    raise ValueError("Worry half checkpoint belongs to different inputs")
                value = saved["result"]
            else:
                value = op.run(yy, xx, mat, group=groups, folds=f, rel_b=rel, score_names=["worry"])
                lane.write(dest, {"binding": binding, "result": value})
            forms[label] = value
        output[str(h)] = {"writers": int(keep.sum()), "personWaves": len(yy), "forms": forms,
                          "rule": claim_word(op, forms["registered"], forms["length"], cal)}
    points = [h["forms"]["registered"]["mean"]["lead_corrected"]["est"] for h in output.values()]
    return {"unit": name, "parentPin": PARENTS[parent_id], "pins": pins, "halves": output, "change": change,
            "oppositeCorrectedLeadSigns": points[0] * points[1] < 0,
            "method": "Split whole writers by the registered hash and keep all three waves together. Each half uses the parent's folds, two-reader agreement and margins. The wave adjustment is fitted on the half's training writers.",
            "limit": "The two halves come from the same UK pandemic-era population."}


def measure(week, name, check):
    from w39_cpu import guarded_child

    out = week / "cards" / name / "operator-result.json"
    if not out.exists() and guarded_child([sys.executable, "-B", str(Path(__file__).resolve()), str(week), name], check):
        raise RuntimeError("Worry half test stopped before its aggregate")
    d = lane.read(out)
    if d["unit"] != name or d["parentPin"] != PARENTS[name.removeprefix("TP168-")]:
        raise ValueError("Worry half receipt has another parent")
    return d


if __name__ == "__main__":
    from w39_lock import check
    from w39_week42 import use_operators

    wk, name = Path(sys.argv[1]), sys.argv[2]
    use_operators(wk)
    lane.write(wk / "cards" / name / "operator-result.json",
               fit(wk, name, lambda: check(wk, Path(os.environ["W39_BLOCK_DIR"]))))
