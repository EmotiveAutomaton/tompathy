"""TP108(a) observed speaker table. The rotated comparison has its own prerequisite."""

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from scipy.special import logit
from w39_episodes import GROUPS, group_scores


def centered_speakers(values, speakers, conversations):
    _pair, row = np.unique(
        np.column_stack((conversations, speakers)), axis=0, return_inverse=True
    )
    row = row.ravel()
    counts = np.bincount(row)
    conv_counts = np.bincount(conversations)
    other = conv_counts[conversations] - counts[row]
    use = other > 0
    eligible = np.bincount(speakers[use], minlength=speakers.max() + 1)
    readings = np.full((len(eligible), values.shape[1]), np.nan)
    for j, col in enumerate(values.T):
        sums = np.bincount(row, weights=col)
        totals = np.bincount(conversations, weights=col)
        residual = col[use] - (totals[conversations[use]] - sums[row[use]]) / other[use]
        valid = eligible > 0
        readings[valid, j] = (
            np.bincount(speakers[use], weights=residual, minlength=len(eligible))[valid]
            / eligible[valid]
        )
    return readings, eligible


def measure(week, card, check):
    import op_own_cross as op

    if card != "TP108a-observed":
        raise ValueError("Unregistered standing table")
    folder = week / "copies/TP108"
    receipt = lane.read(folder / "inputs.json")
    require_pin(folder / "observed.npz", receipt["arrayPin"])
    with np.load(folder / "observed.npz", allow_pickle=False) as d:
        sp, cv, admin, edits, length, tags = (
            d[k]
            for k in ("speaker", "conversation", "admin", "edits", "length", "tags")
        )
    if np.any((tags <= 0) | (tags >= 1)):
        raise ValueError("Cannot invert a saturated original tag probability")
    groups, eligible = centered_speakers(group_scores(logit(tags)), sp, cv)
    n = len(eligible)
    counts = np.bincount(sp, minlength=n)
    flagged = np.bincount(sp, weights=admin, minlength=n)
    flag = np.where(flagged == 0, 0.0, np.where(flagged == counts, 1.0, np.nan))
    lo = np.full(n, np.iinfo(np.int64).max, dtype=np.int64)
    hi = np.full(n, -1, dtype=np.int64)
    np.minimum.at(lo, sp, edits)
    np.maximum.at(hi, sp, edits)
    if np.any(lo != hi):
        raise ValueError("Speaker-level edit count varies within speaker")
    log_edits = np.full(n, np.nan)
    log_edits[lo >= 0] = np.log1p(lo[lo >= 0])
    cov = np.column_stack((np.log(counts), np.bincount(sp, weights=length) / counts))
    targets = np.column_stack((flag, log_edits))
    people = np.arange(n)
    ix = GROUPS.index("Respect")
    check()
    all_cells = op.run(
        groups,
        targets,
        [(ix, 0), (ix, 1)],
        people,
        person_level=True,
        covariates=cov,
        B=2000,
        seed=23,
    )
    check()
    selected = op.run(
        groups[:, [ix, GROUPS.index("Belonging")]],
        targets,
        [(0, 0), (0, 1)],
        people,
        person_level=True,
        covariates=cov,
        B=2000,
        seed=23,
    )
    return {
        "card": card,
        "counts": {
            **receipt["counts"],
            "mixedAdministratorSpeakers": int(np.isnan(flag).sum()),
            "missingEditsSpeakers": int(np.isnan(log_edits).sum()),
            "noOtherSpeaker": int((eligible == 0).sum()),
            "includedMessages": int(eligible.sum()),
        },
        "control": {"sourceBound": True, "groupCount": groups.shape[1]},
        "tables": {
            "groups": list(GROUPS),
            "targets": ["administrator", "log1pEdits"],
            "allCells": all_cells,
            "respectMinusBelonging": selected,
        },
        "disposition": "Descriptive observed arm. The registered above verdict requires a separate 200-rotation band.",
        "limit": "Administrators with changing status are excluded from the flag comparison. Each speaker is averaged over messages having another speaker in the conversation. Site role and edit count may reflect register.",
    }
