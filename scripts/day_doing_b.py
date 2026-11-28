"""TP83 independent build B. Fit centered report rows with cluster multiplicity weights."""

import numpy as np


def calculate(data, source, check):
    x = data["x"]
    _, singular, basis = np.linalg.svd(data["tagWeights"], full_matrices=False)
    present = (
        singular > singular[0] * max(data["tagWeights"].shape) * np.finfo(float).eps
    )
    direction = data["prideWeight"].copy()
    direction -= (basis[present] @ direction) @ basis[present]
    projected = x @ direction
    row_count = len(projected)
    selected = np.ones(row_count, dtype=bool)
    good = (
        ["pride", "joy", "relief", "trust"]
        if source == "envent"
        else ["proud", "joyful", "relieved", "trusting"]
    )
    variants = [
        ("all", selected, projected, data["rose"]),
        ("positive", np.isin(data["word"], good), projected, data["rose"]),
        (
            "plainTags",
            selected,
            data["plain"],
            np.sum(data["standingTags"], axis=1) / 6,
        ),
    ]
    if source == "envent":
        variants.append(("outsideFit", ~data["fitted"], projected, data["rose"]))
    outputs = {}
    for label, active, dependent, standing in variants:
        include = active & np.isfinite(standing) & np.isfinite(data["own"])
        words, codes = np.unique(data["word"][include], return_inverse=True)
        who = data["writer"][include]
        scores = dependent[include].copy()
        for j in range(len(words)):
            group = codes == j
            scores[group] -= np.mean(scores[group])
        scores /= np.sqrt(np.mean(scores**2))
        responsibility = data["own"][include]
        marker = standing[include]
        own = (responsibility - np.mean(responsibility)) / np.std(responsibility)
        position = (marker - np.mean(marker)) / np.std(marker)
        reg = np.column_stack((own, position, own * position))
        moments = np.column_stack((reg, scores))
        is_cells = label == "all"
        nw = len(words)
        cols = ["own", "standing", "interaction"]
        if is_cells:
            cols += ["lowOther", "lowRose", "highOther", "highRose"]
            cell_rows = responsibility != 3
            cell_id = (
                4 * codes + 2 * (responsibility >= 4).astype(int) + (marker == 1)
            )[cell_rows]
        observations = np.full((len(data["draws"]) + 1, len(cols)), np.nan)
        excluded = []
        for i in range(len(observations)):
            if i % 25 == 0:
                check()
            mult = (
                np.ones(len(who))
                if i == 0
                else np.bincount(
                    data["draws"][i - 1], minlength=int(data["writer"].max()) + 1
                )[who]
            )
            sizes = np.bincount(codes, weights=mult, minlength=nw)
            byword = np.column_stack(
                [
                    np.bincount(codes, weights=mult * col, minlength=nw)
                    for col in moments.T
                ]
            )
            centered = moments - (byword / np.maximum(1, sizes[:, None]))[codes]
            weighted = np.sqrt(mult[:, None]) * centered
            coef, _, rank, _ = np.linalg.lstsq(
                weighted[:, :3], weighted[:, 3], rcond=None
            )
            if rank == 3:
                observations[i, :3] = coef
            if is_cells:
                counts = np.bincount(
                    cell_id, weights=mult[cell_rows], minlength=4 * nw
                ).reshape(nw, 4)
                totals = np.bincount(
                    cell_id, weights=(mult * scores)[cell_rows], minlength=4 * nw
                ).reshape(nw, 4)
                ok = np.min(counts, axis=1) > 0
                if i == 0:
                    excluded = [str(w) for w in words[~ok]]
                if ok.any():
                    n = counts[ok].sum(1)
                    observations[i, 3:] = (n @ (totals[ok] / counts[ok])) / n.sum()
        estimates = {}
        for j, name in enumerate(cols):
            trials = observations[1:, j]
            trials = trials[np.isfinite(trials)]
            point = observations[0, j]
            estimates[name] = {
                "value": float(point) if np.isfinite(point) else None,
                "interval": np.percentile(trials, [2.5, 97.5]).tolist()
                if len(trials)
                else [None, None],
                "validDraws": len(trials),
            }
        outputs[label] = {
            "reports": int(include.sum()),
            "writers": len(np.unique(who)),
            "feelings": words.tolist(),
            "omittedCellFeelings": excluded,
            "estimates": estimates,
        }
    if source == "envent":
        est = outputs["outsideFit"]["estimates"]
        low, high = est["own"]["interval"]
        lower = est["standing"]["interval"][0]
        pos = low is not None and low > 0
        outputs["verdict"] = {
            "ownPositive": pos,
            "ownInsideMargin": low is not None and -0.05 < low and high < 0.05,
            "bothPositiveDescriptive": pos and lower is not None and lower > 0,
        }
    return outputs
