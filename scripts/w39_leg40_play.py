"""TP122 selects PLAY's strongest rating on one half and tests only that rating on the other."""

import hashlib
from collections import OrderedDict

import numpy as np
import week_spark as fit
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_nulls import heads
from scipy.special import expit
from scipy.stats import spearmanr
from w39_atlas import support_items, wave_concern_items
from w39_cards import CHANNELS
from w39_episodes import number
from w39_frozen import REG
from w39_leg40 import write
from w39_source import SCALES, WAVES
from w39_waves import frozen
from w39_worry_followup import MAPPING


def target_table(source, rows):
    panels = OrderedDict()
    n = len(rows)
    if source == WAVES:
        ix = np.array([r["kind"] in ("short", "long") for r in rows])
        panels["TP109-waves-scales"] = (
            ix,
            list(SCALES),
            [
                [number(r["measures"].get(k), 9) for k in SCALES]
                for r, keep in zip(rows, ix, strict=True)
                if keep
            ],
        )
        ix = np.array([r["kind"] in ("short", "long") and r["wave"] == 3 for r in rows])
        names = sorted(lane.read(MAPPING)["items"])
        panels["TP109-wave-concern-items"] = (
            ix,
            names,
            wave_concern_items(
                [r for r, keep in zip(rows, ix, strict=True) if keep], names
            ),
        )
        ix = np.array([r["kind"] == "event" for r in rows])
        y = []
        for r, keep in zip(rows, ix, strict=True):
            if keep:
                try:
                    val = float(r["impact"])
                except (ValueError, TypeError):
                    val = np.nan
                if np.isfinite(val) and not -10 <= val <= 10:
                    raise ValueError("Event impact outside released scale")
                y.append([val])
        panels["TP109-wave-event-impact"] = (ix, ["event impact"], y)
    else:
        ns, items = support_items(rows)
        panels["TP109-support-items"] = (np.ones(n, bool), ns, items)
        sat, fr = [
            np.array(
                [
                    [
                        np.mean(
                            [
                                number(r["measures"].get(group + key + str(i)))
                                for i in (1, 2, 3)
                            ]
                        )
                        for group in "acr"
                    ]
                    for r in rows
                ]
            )
            for key in ("s", "f")
        ]
        names = [
            k + "/" + a
            for k in ("satisfaction", "frustration", "balance")
            for a in ("autonomy", "competence", "relatedness")
        ]
        panels["TP109-support-balances"] = (
            np.ones(n, bool),
            names,
            np.column_stack((sat, fr, sat - fr)),
        )
    y = {}
    for key, (ix, names, vals) in panels.items():
        for j, name in enumerate(names):
            a = np.full(n, np.nan)
            a[ix] = np.array(vals, float)[:, j]
            y[key + "/" + name] = a
    return panels, y


def measure(week, source, check):
    import op_own_cross as own

    slug = "waves" if source == WAVES else "support"
    name = "TP122-" + slug
    rows, d = frozen(week, source, ("x", "ten"), check)
    writer = np.asarray([r["writer"] for r in rows])
    people = sorted(
        set(writer),
        key=lambda p: hashlib.sha256(("TP122:23:" + str(p)).encode()).digest(),
    )
    train = np.isin(writer, people[: len(people) // 2])
    panels, y = target_table(source, rows)
    play = d["ten"][:, list(CHANNELS).index("PLAY")]
    all_cells = {}
    split_cells = {}
    for k in panels:
        prior = lane.read(week / "cards" / k / "result.json")["tables"]
        tag = prior["readings"].index("PLAY")
        for cell in prior["frozen"]["cells"]:
            if cell["j"] == tag:
                key = k + "/" + prior["ratings"][cell["q"]]
                all_cells[key] = cell["rho"]
                present = train & np.isfinite(y[key])
                z = float(spearmanr(play[present], y[key][present]).statistic)
                split_cells[key] = z if np.isfinite(z) else None

    def winner(cells):
        return min(
            (k for k, v in cells.items() if v is not None),
            key=lambda k: (-abs(cells[k]), k),
        )

    top = winner(split_cells)
    prev = winner(all_cells)
    # Keep discovery direction descriptive; the registered one-score rule uses the original sign.
    sign = 1 if split_cells[top] >= 0 else -1
    test = (~train) & np.isfinite(y[top])
    require_pin(fit.ROOT / "registration.json", REG)
    require_pin(
        fit.MODELS / "channels.npz",
        lane.read(fit.ROOT / "registration.json")["models"]["channels.npz"],
    )
    j = list(CHANNELS).index("PLAY")
    with np.load(fit.MODELS / "channels.npz", allow_pickle=False) as f:
        targets = np.arange(9)[f["active"]]
        pos = np.flatnonzero(targets == j).item()
        weight = f["parameters"][:-1, pos]
        bias = f["parameters"][-1, pos]
    if not np.allclose(expit(d["x"] @ weight + bias), play, atol=1e-5):
        raise ValueError("Stored PLAY probabilities disagree with original head")
    x = d["x"][test]
    rot = np.empty((200, len(x), 1))
    for i in range(200):
        check()
        rot[i, :, 0] = expit(x @ heads(weight[None, :], "TP122", "rot", i)[0] + bias)
    result = own.run(
        play[test, None],
        y[top][test, None],
        [(0, 0)],
        writer[test],
        R_rot=rot,
        B=2000,
        seed=23,
    )
    c = result["pairs"][0]
    word = (
        "void"
        if any(c[k] is None for k in ("own", "own_lo", "own_hi", "band_hi"))
        else "met"
        if c["own_lo"] > 0 and c["own"] > c["band_hi"]
        else "missed"
        if c["own_hi"] < c["band_hi"]
        else "undecided"
    )
    write(
        week / "cards" / name / "result.json",
        {
            "card": name,
            "source": source,
            "writers": len(people),
            "selected": top,
            "earlierAtlasTop": prev,
            "discovery": split_cells,
            "discoverySign": sign,
            "heldOut": c,
            "heldOutWriters": len(np.unique(writer[test])),
            "rawHeldOutCorrelation": c["own"],
            "verdict": word,
            "limit": "A cell selected among many ratings and confirmed once measures what PLAY follows in this source.",
        },
    )
    return 0
