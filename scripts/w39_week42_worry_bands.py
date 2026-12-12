"""Direction controls for frozen worry scores in repeated surveys and recalled stories."""

import os
import sys
from pathlib import Path

import numpy as np
import week_spark as fit
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_nulls import heads
from w39_frozen import REG
from w39_leg40_vectors import save_batch
from w39_source import SCALES, WAVES
from w39_waves import NAMES, frozen, per_text, structure, two_text_mean
from w39_week41_trait_rotations import cpu_encoder
from w39_week42_event_shuffles import OPERATOR_PIN
from w39_week42_loss_bands import band_row
from w39_week42_parent_pairs import PARENTS as EVENT_PARENTS
from w39_week42_wave_pairs import PARENTS as WAVE_PARENTS

WAVE_OPERATOR = "0c720172aa7806164ff04c30981505875ebe0e600ea7177e0d72e5fd989229ff"
PARENTS = {
    "TP164-TP94a": WAVE_PARENTS["TP163-TP94a"],
    "TP164-TP94b": WAVE_PARENTS["TP163-TP94b"],
    "TP164-TP104a": ("TP104a", EVENT_PARENTS["TP163-TP104a"]),
}


def projected_scores(week, group, rows, originals, source_pin, check):
    """Recover each missing worry-encoder vector once and verify its original scalar."""
    require_pin(fit.ROOT / "registration.json", REG)
    pins = lane.read(fit.ROOT / "registration.json")["models"]
    encoder = fit.MODELS / "worry"
    for name, pin in pins.items():
        if name == "worry.npz" or name.startswith("worry/"):
            check()
            require_pin(fit.MODELS / name, pin)
    with np.load(fit.MODELS / "worry.npz", allow_pickle=False) as model:
        w = model["weights"].reshape(1, -1)
        b = model["bias"].reshape(1)
    folder = week / "week42/rotation-inputs" / group
    folder.mkdir(parents=True, exist_ok=True)
    pieces = []
    encode = None
    max_error = 0.0
    for start in range(0, len(rows), 100):
        check()
        batch = rows[start:start + 100]
        ids = [r["id"] for r in batch]
        path = folder / f"from-{start:05}.npz"
        if not path.exists():
            if encode is None:
                encode = cpu_encoder(encoder, check)
            x = encode([r["text"] for r in batch])
            save_batch(path, id=np.asarray(ids), x=x, model=np.asarray(REG), source=np.asarray(source_pin))
        with np.load(path, allow_pickle=False) as saved:
            if saved["source"].item() != source_pin or saved["model"].item() != REG or saved["id"].tolist() != ids:
                raise ValueError("The private worry-vector batch has a different source")
            x = saved["x"]
        observed = (x @ w.T + b).ravel()
        gap = float(np.max(np.abs(observed - originals[start:start + len(batch)])))
        if not np.isfinite(gap) or gap > 1e-4:
            raise ValueError("Worry vectors failed the original scalar replay")
        max_error = max(gap, max_error)
        pieces.append(x)
    x = np.vstack(pieces)
    rotations = []
    seed_name = "TP94" if group == WAVES else "TP104"
    for i in range(200):
        check()
        rotations.append(heads(w, seed_name, "rot", i)[0])
    return np.asarray(rotations) @ x.T + b.item(), max_error


def point_band(op, saved, readings, rotated, target, covariates=None):
    valid = np.flatnonzero(np.isfinite(readings) & np.isfinite(target))
    original = float(op._band_rho(readings[None, :], target, covariates, valid)[0])
    distribution = op._band_rho(rotated, target, covariates, valid)
    if len(valid) != saved["n"] or len(distribution) != 200 or not np.isfinite(distribution).all():
        raise ValueError("Incomplete worry correlation or direction control")
    lo, hi = np.percentile(distribution, [2.5, 97.5])
    return {**band_row(saved["own"], lo, hi), "replayed": original, "count": len(valid),
            "lower95": saved["own_lo"], "upper95": saved["own_hi"]}


def original_band(cell):
    if cell["n_rot"] != 200:
        raise ValueError("The original channel band used a different number of rotations")
    return {**band_row(cell["own"], cell["band_lo"], cell["band_hi"]), "count": cell["n"],
            "lower95": cell["own_lo"], "upper95": cell["own_hi"]}


def wave_bands(week, unit, parent, check):
    import op_own_cross as own
    import op_waves as changes

    rows, data = frozen(week, WAVES, ("ten", "worry"), check)
    data["x"] = np.empty((len(rows), 0))
    people, idx, ratings, observed, _ = per_text(rows, data)
    a, y = structure(len(people), idx, ratings, observed)
    selected = [r for r in rows if r["kind"] in ("long", "short")]
    score = observed[:, NAMES.index("worry")]
    frozen_pin = lane.pin(week / "jobs/Q37" / WAVES / "done.json")
    if len(selected) != 6693 or len(people) != 1152 or parent["sourcePins"]["frozen"] != frozen_pin:
        raise ValueError("The long/short writer panel differs from the parent")
    projected, error = projected_scores(week, WAVES, selected, score, frozen_pin, check)
    cube = np.full((200, len(people), 3, 2), np.nan)
    cube[(slice(None), *idx)] = projected
    read = a[..., NAMES.index("worry")]
    target = y[..., SCALES.index("worry")]
    bands = {}
    if unit.endswith("94a"):
        for group, table in parent["tables"].items():
            for cell in table["result"]["pairs"]:
                key = table["readings"][cell["j"]] + "/" + table["ratings"][cell["q"]]
                if group == "worryScalar":
                    cov = np.tile(np.eye(3)[:, 1:], (len(people), 1))
                    bands[key] = point_band(own, cell, two_text_mean(read, 2).ravel(),
                                            two_text_mean(cube, 3).reshape(200, -1), target.ravel(), cov)
                else:
                    bands[key] = original_band(cell)
    else:
        wide = changes._prep(read, target)
        own_change = float(changes._blocks(wide, read, target, .6, W=np.ones((1, len(people))))["change"][0])
        controls = []
        for offset in range(0, 200, 8):
            check()
            controls.extend(changes._blocks(wide, cube[offset:offset + 8], target, .6, batch=True)["change"])
        if len(controls) != 200 or not np.isfinite(controls).all():
            raise ValueError("Incomplete within-writer worry rotation band")
        lo, hi = np.percentile(controls, [2.5, 97.5])
        for group, table in parent["tables"].items():
            for pair, quantities in table["result"]["pairs"].items():
                j, q = map(int, pair.split(","))
                key = group + "/" + table["readings"][j] + "/" + table["ratings"][q]
                cell = quantities["change"]
                if group.startswith("scalar"):
                    value = {**band_row(cell["estimate"], lo, hi), "replayed": own_change}
                else:
                    if table["result"]["n_rot"] != 200:
                        raise ValueError("A within-writer channel band is missing")
                    value = band_row(cell["estimate"], cell["band_lo"], cell["band_hi"])
                bands[key] = {**value, "count": cell["n_rows"], "lower95": cell["ci_lo"], "upper95": cell["ci_hi"]}
    return bands, error, {"frozen": frozen_pin, "roster": parent["sourcePins"]["roster"]}, len(people), len(selected)


def story_bands(week, parent, check):
    import op_own_cross as own
    from w39_story import panel

    rows, ratings, names, _, score, *_ = panel(week, check)
    frozen_pin = lane.pin(week / "jobs/Q37s/done.json")
    if len(rows) != 2779 or len({r["writer"] for r in rows}) != 2662:
        raise ValueError("The source differs from the original recalled-story census")
    projected, error = projected_scores(week, "recalled-stories", rows, score, frozen_pin, check)
    tables = parent["tables"]
    bands = {
        "FEAR/stress": original_band(tables["channel"]["pairs"][0]),
        "SADNESS/return-frequency": original_band(tables["sadnessFrequency"]["pairs"][0]),
        "worry/stress": point_band(own, tables["worry"]["pairs"][0], score, projected, ratings[:, names.index("stressful")]),
    }
    return bands, error, {"frozen": frozen_pin}, 2662, 2779


def run(week, unit, check):
    import op_own_cross as own
    import op_waves as changes

    name, parent_pin = PARENTS[unit]
    path = week / "cards" / name / "result.json"
    require_pin(path, parent_pin)
    require_pin(Path(own.__file__), OPERATOR_PIN)
    require_pin(Path(changes.__file__), WAVE_OPERATOR)
    parent = lane.read(path)
    if name == "TP104a":
        bands, error, bindings, writers, texts = story_bands(week, parent, check)
    else:
        bands, error, bindings, writers, texts = wave_bands(week, unit, parent, check)
    for cell in bands.values():
        if "replayed" in cell:
            cell["replayDifference"] = cell["replayed"] - cell["parent"]
    return {"unit": unit, "pins": {"parent": parent_pin, "models": REG, "crossOperator": OPERATOR_PIN,
                                    "waveOperator": WAVE_OPERATOR, **bindings},
            "bands": bands, "rotations": 200, "texts": texts, "writers": writers,
            "maximumAbsoluteScalarReplayError": error, "limit": parent["limit"],
            "method": "Retain the original channel bands and writer intervals. Recover the separate worry encoder's vectors on CPU, check all original worry scores, rotate its head 200 times using the parent's seeded rotations, and recompute the registered statistic on the original rows."}


def measure(week, unit, check):
    from w39_cpu import guarded_child

    dest = week / "cards" / unit / "operator-result.json"
    if not dest.exists() and guarded_child([sys.executable, "-B", str(Path(__file__).resolve()), str(week), unit], check):
        raise RuntimeError("The source-bound worry control stopped before its aggregate")
    data = lane.read(dest)
    if data["unit"] != unit or data["pins"]["parent"] != PARENTS[unit][1] or data["rotations"] != 200:
        raise ValueError("Worry-band result belongs to a different parent")
    return data


if __name__ == "__main__":
    from w39_lock import check
    from w39_week42 import use_operators

    wk, name = Path(sys.argv[1]), sys.argv[2]
    use_operators(wk)
    lane.write(wk / "cards" / name / "operator-result.json",
               run(wk, name, lambda: check(wk, Path(os.environ["W39_BLOCK_DIR"]))))
