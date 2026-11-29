"""Within-author tag cells from pooled opening residuals and per-author scatter."""

import numpy as np
from scipy.special import logit
from tompathy_engine.packs.trigger import TAG_MAP_V2, TAGS


def calculate(d, names, check):
    who = d["writer"]
    occ = d["occurrences"]
    tag = logit(d["probabilities"][occ])
    tag = (tag - tag.mean(0)) / tag.std(0)
    groups = sorted(set(TAG_MAP_V2.values()))
    rows = [
        tag[:, [j for j, t in enumerate(TAGS) if TAG_MAP_V2.get(t) == group]].mean(1)
        for group in groups
    ]
    rows.extend(
        [
            tag[:, TAGS.index("savings")],
            tag[:, [TAGS.index("order"), TAGS.index("serenity")]].mean(1),
        ]
    )
    n = len(names)
    x = np.column_stack([d["channel"][occ], *rows])
    size = np.bincount(who)
    means = np.zeros((len(size), x.shape[1]))
    np.add.at(means, who, x)
    x -= (means / size[:, None])[who]
    idx = np.argsort(who, kind="stable")
    segments = np.split(x[idx], np.cumsum(size)[:-1])
    scatter = np.stack([q.T @ q for q in segments]).reshape(len(size), -1)

    def cells(w):
        m = (w @ scatter).reshape(-1, x.shape[1], x.shape[1])
        sd = np.sqrt(np.maximum(m.diagonal(axis1=1, axis2=2), 0))
        den = sd[:, :, None] * sd[:, None, :]
        r = np.divide(m, den, out=np.full_like(m, np.nan), where=den > 0)
        a = r[:, -2, n + groups.index("N4")]
        b = r[:, -2, -1]
        return np.column_stack(
            (r[:, :n, n : n + len(groups)].reshape(len(m), -1), a, b, a - b)
        )

    point = cells(np.ones((1, len(size))))[0]
    draws = d["draws"]
    dist = []
    for i in range(0, len(draws), 32):
        check()
        dist.extend(
            cells(
                np.stack(
                    [np.bincount(row, minlength=len(size)) for row in draws[i : i + 32]]
                )
            )
        )
    labels = [f"{ch}/{g}" for ch in names for g in groups] + [
        "savings/Respect",
        "savings/order+serenity",
        "savings/difference",
    ]
    table = {}
    for name, p, col in zip(labels, point, np.asarray(dist).T, strict=True):
        valid = col[np.isfinite(col)]
        table[name] = {
            "r": float(p) if np.isfinite(p) else None,
            "validDraws": len(valid),
            "interval": np.quantile(valid, [0.025, 0.975]).tolist()
            if len(valid)
            else [None, None],
        }
    return table


def run(out, check):
    from day_blog_keys_check import independent
    from day_land_ceilings import verified
    from rapid_head_check import bound
    from word_table_lane import write

    prep, receipt, _ = verified("TP82-blog-inputs")
    source = {"preparation": prep, **receipt["source"]}
    with np.load(
        bound(
            out.parent / "TP82-blog-inputs-a/within-author.npz",
            source["privatePanelPin"],
        ),
        allow_pickle=False,
    ) as f:
        d = dict(f)
    names = ["SADNESS" if ch == "PANIC/GRIEF" else ch for ch in source["channels"]]
    write(out / "input.json", source)
    tables = []
    for key, build in (("a", calculate), ("b", independent)):
        check()
        table = build(d, names, check)
        write(out / f"build-{key}.json", table)
        tables.append(table)
    return source, tables
