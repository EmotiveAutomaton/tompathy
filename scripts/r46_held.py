"""Apply the already fitted response models on Spark. No refit or vote imputation."""

import numpy as np
import r46_gpu as gpu
import r46_reconcile as reconcile
import word_table_lane as lane
from r46_lock import IDENTITY
from r46_utility import predict

# Cheng's same prompt occurs in both studies. Always use the first-response fit.
SOURCES = {
    "community": ({268}, {"community"}, {"voteShare"}),
    "prism": ({268}, {"values guided", "controversy guided", "factual"}, {"score"}),
    "S2": ({268, 269}, {"S2"}, {"repair", "trust"}),
    "S3": ({268, 269}, {"S3"}, {"repair", "trust"}),
    "AnnoMI": ({269}, {"AnnoMI"}, {"changeMinusSustain"}),
}


def check_releases(root, block, receipts):
    """The next counted plan supplies pins from both independent release audits."""
    out = root / block
    if out.parent != root or set(receipts) != {
        "Q105",
        "G86",
        "TP268-human",
        "TP269-human",
    }:
        raise ValueError("Missing audited block or receipt")
    plan = reconcile.terminal(root, out)
    gpu.validate(root, plan["gatePins"])
    for unit, pin in receipts.items():
        file = root / "results" / (unit + ".json")
        if lane.pin(file) != pin:
            raise ValueError("Changed source receipt")
        row = lane.read(file)
        assert row["unit"] == unit and row["identity"] == IDENTITY
        result = row["result"]
        if unit in ("Q105", "G86"):
            assert (
                row["block"] == block and result["eligible"] and result["releasedModel"]
            )
            assert result["prompts"] == 2831
        else:
            parent = root / row["block"]
            assert lane.read(parent / "released.json")["owner"] == row["owner"]
            assert lane.pin(parent / "plan.json") == row["plan"]
            assert not result["generated"] and not result["primary"]
            if unit == "TP269-human":
                assert result["sharedCheng"] == receipts["TP268-human"]


def project(bank, keys, complete, x):
    """Return a private row map and two forecasts for each complete, linked menu."""
    if len(keys) != len(set(keys)):
        raise ValueError("Duplicate case")
    if complete.shape != (len(keys),) or complete.dtype != bool:
        raise ValueError("Explicit menu completeness is required")
    groups = bank["groups"]
    fold = bank["fold"]
    if (
        groups.shape != fold.shape
        or fold.ndim != 1
        or fold.dtype.kind not in "iu"
        or set(fold) != set(range(5))
        or groups.dtype.kind not in "iu"
        or np.any(groups < 0)
    ):
        raise ValueError("Invalid fitted partition")
    folds = {}
    for group, held in zip(groups, fold, strict=True):
        if folds.setdefault(group, held) != held:
            raise ValueError("Group occurs in more than one fold")
    linked = dict(zip(bank["ids"], bank["target_groups"], strict=True))
    if len(linked) != len(bank["ids"]) or not set(linked.values()) <= folds.keys():
        raise ValueError("Ambiguous link or unknown group")
    if not set(linked) <= set(keys):
        raise ValueError("Scoring roster dropped linked cases")

    group = np.array([linked.get(key, -1) for key in keys], dtype=np.int64)
    split = np.array([folds.get(k, -1) for k in group], dtype=np.int64)
    keep = complete & (split >= 0)
    if x.ndim != 3 or x.shape[0] != len(keys) or x.shape[-1] != 770 or not x.shape[1]:
        raise ValueError("Wrong menu design")
    if not np.isfinite(x[complete]).all():
        raise ValueError("Missing features on a complete menu")
    for col in (slice(0, 1), slice(2, 386)):
        if not np.all(x[complete, :, col] == x[complete, :1, col]):
            raise ValueError("Prompt varies across candidate policies")
    weights, scales = bank["weights"], bank["scaling"]
    assert weights.shape == (5, 771, 2) and np.isfinite(weights).all()
    assert not np.any(weights[:, 387:, 0])
    assert (
        scales.shape == (5, 2)
        and np.isfinite(scales).all()
        and np.all(scales[:, 1] > 0)
    )
    raw = np.full((*x.shape[:2], 2), np.nan)
    standardized = np.full_like(raw, np.nan)
    for i, (center, sd) in enumerate(scales):
        test = keep & (split == i)
        if test.any():
            raw[test] = predict(x[test], weights[i])
            standardized[test] = (raw[test] - center) / sd
    assert np.isfinite(standardized[keep]).all()
    return {
        "group": group,
        "fold": split,
        "eligible": keep,
        "raw": raw,
        "z": standardized,
    }


def score(root, block, receipts, study, cohort, field, roster, policies, complete, x):
    """Strict source/target dispatch. Missing targets are unavailable, not zero."""
    check_releases(root, block, receipts)
    studies, sources, targets = SOURCES[cohort]
    if study not in studies or field not in targets:
        raise ValueError("Invalid study and outcome pairing")
    expected = tuple(gpu.TURN if study == 268 else gpu.SAFE)
    if tuple(policies) != expected or x.shape[1] != len(expected):
        raise ValueError("Unexpected policy order")
    keys = [
        r["id"] for n, r, _ in gpu.roster(root) if n == study and r["source"] in sources
    ]
    if list(roster) != keys or not keys:
        raise ValueError("Candidate rows are not in the original study order")
    unit = "TP269-human" if cohort == "AnnoMI" else "TP268-human"
    natural = gpu.load(root, unit)["cohorts"][cohort]
    if "held" in natural:
        return {"held": natural["held"]}
    target = natural["targets"][field]
    if "held" in target:
        return {"held": target["held"]}
    path = root / "natural" / cohort / (field + ".npz")
    if lane.pin(path) != target["pin"]:
        raise ValueError("Changed response model")
    with np.load(path, allow_pickle=False) as bank:
        return project(bank, keys, complete, x)
