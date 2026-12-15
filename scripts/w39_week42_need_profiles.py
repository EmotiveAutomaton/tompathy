"""TP181 control for TP118's need-support forecasts and matching-need contrasts."""

import importlib.util

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_leg40_topics import source_panel
from w39_source import SUPPORT
from w39_week42_cards import agreement_stats, old_panels
from w39_week42_parent_pairs import signed
from w39_week42_topup_lag import operator

PARENT = "634e011432455ec4e88b5adb755c73789a46225dc147462a5462ed950a84e4c6"
OWN_CROSS = "682011bc03b64b024b517c63313ca43399df751b681371e42de5ca87e461f66e"
PANELS = {
    "B-k16-adjusted": "b27fa7523d29a38002aaff867a906c90ae723da48b0f814d4b6120da87a147d8",
    "W-k16-adjusted": "bfb8d22a2b5441baa5fabe28a8ef1303bea2b7b7e18f792d09bcba6faa907fd4",
    "B-k8-adjusted": "c69017b003092f48bfd981e1685e5df769b8fbdf27da0a084eb3523b9590abf1",
    "W-k8-adjusted": "5286f287b5d010568458d08cbe3e9dc968a31d2f05f6865c7f1db17a437144ef",
}


def ordered(who, *arrays):
    if not np.array_equal(np.sort(who), np.arange(len(who))):
        raise ValueError("Each observed writer must have exactly one report")
    order = np.argsort(who)
    return [np.asarray(x)[order] for x in arrays]


def replay(op, matrix, y, expected):
    for j, column in enumerate(matrix.T):
        for q, target in enumerate(y.T):
            if expected[j][q] is None:
                raise ValueError("Unexpected unavailable original rank correlation")
            valid = np.isfinite(column) & np.isfinite(target)
            if not np.isclose(op._spear(column[valid], target[valid]), expected[j][q], atol=1e-10, rtol=0):
                raise ValueError("Original held-out rank correlation did not reproduce")


def measure(week, check):
    path = week / "cards/TP118-support/result.json"
    require_pin(path, PARENT)
    original = lane.read(path)["tables"]
    op = operator(week)
    own_path = week / "bundle40/ops/op_own_cross.py"
    require_pin(own_path, OWN_CROSS)
    spec = importlib.util.spec_from_file_location("tp118_own_cross", own_path)
    own = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(own)
    rows, _, who, _, y, names, mapping = source_panel(week, SUPPORT, check)
    people, ids, first, second, pins = old_panels(week, "support")
    if (ids.tolist() != [row["id"] for row in rows] or people.tolist() != [row["writer"] for row in rows]
            or len(who) != 1104 or names != ["competence", "relatedness"]):
        raise ValueError("Original target or reader roster differs")
    sizes = np.array([len(row["text"].split()) for row in rows])
    if np.any(sizes < 1):
        raise ValueError("Unexpected empty report")
    y, plain = ordered(who, y, np.column_stack((np.log(sizes), signed(first))))
    agreement = agreement_stats(people, first, second)
    r = agreement["writerPearson"]
    if agreement["writers"] != 1104 or not 0 < r <= 1 or not np.isfinite(plain).all():
        raise ValueError("Incomplete historical comparison")
    forecasts, crosses, saved = {}, {}, {}
    for key, expected_pin in PANELS.items():
        check()
        writer_path = path.parent / "writer-rows" / (key + ".json")
        require_pin(writer_path, expected_pin)
        data = lane.read(writer_path)
        if data["ids"] != list(range(1104)) or data["n_texts"] != [1] * 1104:
            raise ValueError("The original forecast rows do not match the writer order")
        pred, balance = (np.asarray(data[k], dtype=float).T for k in ("pred", "balance"))
        folds = np.asarray(data["fold"])
        orig = original[key]["result"]
        for q, name in enumerate(names):
            replay(op, pred[:, q:q+1], y[:, q:q+1], [[orig["stage1"][name]["skill"]]])
        replay(op, balance, y, [[orig["need"][name]["cells"][str(j)] for name in names]
                                for j in range(balance.shape[1])])
        size = key.split("-")[1]
        if size in saved:
            old_pred, old_folds = saved[size]
            if not np.array_equal(old_pred, pred, equal_nan=True) or not np.array_equal(folds, old_folds):
                raise ValueError("Topic forecasts differ between reader mark panels")
        else:
            saved[size] = pred, folds
            forecasts[size] = {}
            for form, x, rel in [("registered", plain, [1., r]), ("length", plain[:, :1], [1.])]:
                check()
                forecasts[size][form] = op.run(y, None, x, folds=folds, reading_pred=pred, rel_b=rel,
                                               score_names=names, B=2000, n_shuffle=200, seed=0)
                if forecasts[size][form]["void"]:
                    raise ValueError("Held-out prediction comparison is void")
        pairs = [(mapping[name][0], q) for q, name in enumerate(names)]
        crossed = own.run(balance, y, pairs, np.arange(len(y)), covariates=plain, B=2000, seed=23)
        crosses[key] = {"original": orig["need"], "originalWords": original[key]["verdicts"],
                        "adjusted": crossed}
    void = {k: t["result"]["reason"] for k, t in original.items() if t["result"]["void"]}
    if set(void) != {"B-k32-adjusted", "W-k32-adjusted"}:
        raise ValueError("Original unavailable topic resolutions differ")
    return {"parentPin": PARENT, "writerPanelPins": PANELS, "readerPins": pins,
            "operatorPins": {"lead": lane.pin(week / "bundle43/ops/op_lead.py"), "ownCross": OWN_CROSS},
            "writers": len(y), "scores": names, "primary": "k16", "forecasts": forecasts,
            "agreement": agreement, "comparisons": crosses, "originalVoid": void,
            "limit": "Adjusted own-minus-cross rank margins are descriptive. The original shuffled-writer bands apply to the original estimates only. The two outcomes are satisfaction minus frustration."}
