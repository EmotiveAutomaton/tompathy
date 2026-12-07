"""TP147 money/need comparisons across paired openings and released topic profiles."""

import math

import numpy as np
import word_table_lane as lane


def paired_shares(by_writer, money, check):
    """Resample whole writers, retaining the observed message-weighted denominator."""
    if by_writer.ndim != 3 or by_writer.shape[1:] != (8, 8) or np.any(by_writer < 0):
        raise ValueError("Expected eight valid answer categories per reader")
    population = by_writer[by_writer.sum(axis=(1, 2)) > 0]
    if not len(population):
        raise ValueError("No writers have paired readings")
    draws = np.random.default_rng(41).integers(
        0, len(population), (2000, len(population))
    )
    out = []
    for other in range(7):
        if other == money:
            continue
        check()
        selected = [money, other]
        mixed = population[:, money, other] + population[:, other, money]
        either = (
            population[:, selected, :].sum(axis=(1, 2))
            + population[:, :, selected].sum(axis=(1, 2))
            - population[:, selected, :][:, :, selected].sum(axis=(1, 2))
        )
        denom = either[draws].sum(axis=1)
        if not either.sum() or np.any(denom == 0):
            raise ValueError("A money-pair denominator was empty")
        interval = np.quantile(mixed[draws].sum(axis=1) / denom, [0.025, 0.975])
        out.append(
            {
                "other": other,
                "mixed": int(mixed.sum()),
                "either": int(either.sum()),
                "share": float(mixed.sum() / either.sum()),
                "interval": interval.tolist(),
            }
        )
    return out


def paired(week, check):
    import gzip
    import json

    from day_need import validate
    from rapid_gpu import require_pin
    from w39_leg40_gpu import Q45_PIN
    from w39_leg40_reader_roster import ordered_rows
    from w39_week41_atlas import NEEDS
    from w39_week41_calendar import CAP, lines

    labels = [*NEEDS, "none"]
    file = week / "week41/inputs/q45-need-only.u8"
    manifest = lane.read(file.with_suffix(".json"))
    if (
        manifest["levels"],
        manifest["order"],
        manifest["receipt"],
        manifest["missing"],
    ) != (labels, CAP, Q45_PIN, 255):
        raise ValueError("Reader B code order or source differs")
    require_pin(file, manifest["codePin"])
    codes = np.fromfile(file, dtype=np.uint8)
    cap = week / "copies/blog-order.jsonl.gz"
    require_pin(cap, CAP)
    groups = list(lines(cap))
    roster = [(key, i) for i, group in enumerate(groups) for key in group]
    by_key = {key: (i, int(code)) for (key, i), code in zip(roster, codes, strict=True)}
    if (
        len(by_key) != len(roster)
        or len(codes) != manifest["rows"]
        or not np.isin(codes, [*range(8), 255]).all()
    ):
        raise ValueError("Paired study does not have a unique, valid B roster")
    meta = lane.read(week / "leg40/inputs/filler-order.json")
    order_file = week / "leg40/inputs" / meta["file"]
    require_pin(order_file, meta["pin"])
    with gzip.open(order_file, "rt", encoding="utf8") as stream:
        second = json.load(stream)
    if len(set(second)) != len(second) or set(second) != {
        k for k, (_, b) in by_key.items() if b != 255
    }:
        raise ValueError("Reader W panel and valid capped B roster differ")
    early = [key for key, _ in roster[:30000]]
    first = set(early)
    if not first.issubset(second):
        raise ValueError("Original W roster differs")
    counts = np.zeros((len(groups), 8, 8), dtype=np.int64)
    pins = {}
    missing = 0
    for job, keys in (("G24", early), ("G33", [k for k in second if k not in first])):
        root = week / "jobs" / job
        receipt = root / "done.json"
        pins[job] = lane.pin(receipt)
        rows = ordered_rows(
            root / "W-need", lane.read(receipt)["arms"]["W-need"], check, False
        )
        for key, row in zip(keys, rows, strict=True):
            if row["id"] != key:
                raise ValueError("Paired reader order differs")
            owner, b = by_key[key]
            if row["values"] is None:
                missing += 1
                continue
            if validate(row["values"]) is None:
                raise ValueError("Malformed W need")
            counts[owner, b, labels.index(row["values"]["need"])] += 1
    if int(counts.sum()) + missing != len(second):
        raise ValueError("Pair accounting differs")
    return {
        "labels": ["acceptance" if k == "belonging" else k for k in labels],
        "table": counts.sum(axis=0).tolist(),
        "shares": paired_shares(counts, labels.index("money"), check),
        "paired": int(counts.sum()),
        "writers": int(np.count_nonzero(counts.sum(axis=(1, 2)))),
        "missingW": missing,
        "missingB": int((codes == 255).sum()),
        "draws": 2000,
        "sourcePins": {
            **pins,
            "B": Q45_PIN,
            "Worder": meta["pin"],
            "commonOrder": CAP,
            "Bcodes": manifest["codePin"],
        },
        "limit": "Valid explicit none answers remain in the table. The two readers label text; income and independently rated respect are unavailable.",
    }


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
