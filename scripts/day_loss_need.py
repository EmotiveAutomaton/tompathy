"""TP84 tag form. Pool within-word group contrasts with whole-writer weights."""

import numpy as np
from tompathy_engine.packs.trigger import TAG_MAP_V2, TAGS


def leading(scores):
    ranks = np.argsort(scores, axis=1, kind="stable")
    top = ranks[:, -1]
    gap = scores[np.arange(len(top)), top] - scores[np.arange(len(top)), ranks[:, -2]]
    return np.where(gap < 0.25, scores.shape[1], top)


def table(d, check):
    tags = d["tags"]
    x = d["x"].astype(float)
    if "needLabels" in d:
        groups, group = d["needLabels"], d["needCodes"]
    else:
        z = x @ tags.T
        z = (z - z.mean(0)) / z.std(0)
        groups = sorted(set(TAG_MAP_V2.values()))
        group = leading(
            np.stack(
                [
                    z[
                        :, [i for i, t in enumerate(TAGS) if TAG_MAP_V2.get(t) == g]
                    ].mean(1)
                    for g in groups
                ],
                axis=1,
            )
        )
    _, s, vt = np.linalg.svd(tags, full_matrices=False)
    basis = vt[s > s[0] * max(tags.shape) * np.finfo(float).eps]
    residual = d["sad"] - basis.T @ (basis @ d["sad"])
    if np.linalg.norm(residual) <= 1e-12 * np.linalg.norm(d["sad"]):
        residual = np.zeros_like(residual)
    outcomes = {"perpendicular": x @ residual, "plain": d["plain"]}
    if "intensity" in d:
        outcomes["intensity"] = d["intensity"]
    who, word = d["who"], d["word"]
    nw, n, p = int(word.max()) + 1, int(who.max()) + 1, len(groups)
    counts = np.bincount(group, minlength=p + 1)
    result = {
        "leaders": dict(zip([*groups, "mixed"], counts.tolist(), strict=True)),
        "outcomes": {},
    }
    for name, y in outcomes.items():
        valid = np.isfinite(y)
        moments = np.zeros((n, nw, p + 1, 3))
        np.add.at(
            moments,
            (who[valid], word[valid], group[valid]),
            np.column_stack([np.ones(valid.sum()), y[valid], y[valid] ** 2]),
        )

        def estimates(weights, moments=moments):
            mats = (weights @ moments.reshape(n, -1)).reshape(-1, nw, p + 1, 3)
            c, s, ss = np.moveaxis(mats, -1, 0)
            pop = c.sum(2)
            with np.errstate(invalid="ignore", divide="ignore"):
                sd = np.sqrt(np.maximum(ss.sum(2) / pop - (s.sum(2) / pop) ** 2, 0))
                side = c[:, :, :p]
                other = side.sum(2, keepdims=True) - side
                y1 = s[:, :, :p]
                y0 = y1.sum(2, keepdims=True) - y1
                eff = (y1 / side - y0 / other) / sd[:, :, None]
                out = (eff * pop[:, :, None]).sum(1) / pop.sum(1)[:, None]
            out[~np.isfinite(out)] = np.nan
            return out

        values = [estimates(np.ones((1, n)))]
        for i in range(0, len(d["draws"]), 32):
            check()
            values.append(
                estimates(
                    np.stack(
                        [
                            np.bincount(draw, minlength=n)
                            for draw in d["draws"][i : i + 32]
                        ]
                    )
                )
            )
        cols = {}
        for g, vector in zip(groups, np.concatenate(values).T, strict=True):
            boot = vector[1:][np.isfinite(vector[1:])]
            cols[g] = {
                "difference": float(vector[0]) if np.isfinite(vector[0]) else None,
                "interval": np.quantile(boot, [0.025, 0.975]).tolist()
                if len(boot)
                else [None, None],
                "validDraws": len(boot),
            }
            if "needLabels" in d:
                cols[g]["standardError"] = (
                    float(np.std(boot, ddof=1)) if len(boot) > 1 else None
                )
        result["outcomes"][name] = {"validReports": int(valid.sum()), "groups": cols}
    return result


def run(out, check):
    from day_loss_need_check import table as second
    from day_loss_need_inputs import panels
    from word_table_lane import write

    src, data = panels(check)
    write(out / "input.json", src)
    builds = []
    for k, fn in (("a", table), ("b", second)):
        result = {}
        for panel, inputs in data.items():
            result[panel] = fn(inputs, check)
            write(out / f"{panel}-{k}-table.json", result[panel])
        write(out / f"build-{k}.json", result)
        builds.append(result)
    return src, builds
