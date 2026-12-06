"""TP147 table B on the released per-fold topic profiles from TP133."""

import math

import numpy as np
import word_table_lane as lane


def association(a, b):
    pairs = [
        (x, y)
        for x, y in zip(a, b, strict=True)
        if x is not None and y is not None and math.isfinite(x) and math.isfinite(y)
    ]
    n = len(pairs)
    if n < 3:
        return n, None
    x, y = np.asarray(pairs).T
    dx, dy = x - x.mean(), y - y.mean()
    denom = np.linalg.norm(dx) * np.linalg.norm(dy)
    if denom == 0:
        return n, None
    r = float(dx @ dy / denom)
    if not np.isclose(r, np.corrcoef(x, y)[0, 1], rtol=0, atol=1e-12):
        raise ValueError("Independent topic correlation calculations disagree")
    return n, r


def atlases(week, check):
    from rapid_gpu import require_pin

    root = week.parent.parent / "docs/exchange/r40"
    pins, rows = {}, []
    for name, block in (("waves", 11), ("support", 11), ("coso", 13)):
        check()
        path = root / f"block-{block:02}/results/TP133-{name}.json"
        package = lane.read(path)
        require_pin(root / f"block-{block:02}/armed.json", package["armPin"])
        data = package["aggregate"]
        levels = data["levels"]
        if package["unit"] != "TP133-" + name or len(set(levels)) != 7:
            raise ValueError("Unexpected atlas or labels")
        pins[name] = lane.pin(path)
        folds = sorted({r["fold"] for r in data["rows"]})
        for fold in folds:
            cells = [r for r in data["rows"] if r["fold"] == fold]
            if len({r["topic"] for r in cells}) != len(cells):
                raise ValueError("Repeated topic in an atlas fold")
            for reader in ("B", "W"):
                profiles = [r["profiles"][reader]["balance"] for r in cells]
                money = [p[levels.index("money")] for p in profiles]
                for i, level in enumerate(levels):
                    if level != "money":
                        n, value = association(money, [p[i] for p in profiles])
                        rows.append(
                            {
                                "source": name,
                                "reader": reader,
                                "fold": fold,
                                "need": level,
                                "topics": n,
                                "correlation": value,
                            }
                        )
    return {
        "atlasPins": pins,
        "rows": rows,
        "profile": "TP133's signed balance of gain and loss marks. Pearson correlation across topics within each source, reader and fold.",
        "limit": "Fold topic labels are local to their fit. Topics and marks are model outputs. This table contains no personal income or independent respect rating.",
    }
