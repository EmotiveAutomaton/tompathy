"""Source-bound TP109 tables for the nine wave ratings and the nine need scores."""

import numpy as np
import week_spark as fit
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_nulls import heads
from scipy.special import expit
from w39_cards import CHANNELS
from w39_episodes import GROUPS, group_scores, number
from w39_frozen import Q21, REG
from w39_source import SCALES, SUPPORT, WAVES, present
from w39_waves import frozen, per_text


def support_items(rows):
    names = [k + str(i) for k in ("as", "cs", "rs", "af", "cf", "rf") for i in (1, 2, 3)]
    names += ["happy", "depressed", "joyful", "worried", "unhappy", "pleased", "frustrated", "enjoyment", "angry"]
    values = np.array([[number(r["measures"].get(k)) for k in names] for r in rows])
    if np.any(np.isfinite(values).sum(axis=0) < 2):
        raise ValueError("An item lacks observed source ratings")
    return names, values


def wave_concern_items(rows, names):
    """Bind each third-wave text to the twelve concern ratings for its writer."""
    columns = ["ccaq_worry_" + name + "_wave3" for name in names]
    seen = {}
    positions = set()
    values = []
    for row in rows:
        key = (row["writer"], row["kind"])
        source = row["concerns"]
        if key in positions or {k for k in source if k.startswith("ccaq_worry_")} != set(columns):
            raise ValueError("Repeated text position or a different worry-item roster")
        positions.add(key)
        items = tuple(float(source[k]) if present(source[k]) else None for k in columns)
        if any(v is not None and v not in range(1, 10) for v in items):
            raise ValueError("Worry rating outside the released 1–9 scale")
        if seen.setdefault(row["writer"], items) != items:
            raise ValueError("Two texts from one wave have different writer ratings")
        values.append(items)
    return np.array(values, dtype=float)


def measure(week, card, check):
    import op_own_cross as own

    source = {"TP109-waves-scales": WAVES, "TP109-wave-event-impact": WAVES,
              "TP109-wave-concern-items": WAVES, "TP109-support-balances": SUPPORT,
              "TP109-support-items": SUPPORT}[card]
    rows, d = frozen(week, source, ("x", "needX", "tagLogits", "ten", "worry"), check)
    if card == "TP109-wave-concern-items":
        mask = np.array([r["kind"] in ("long", "short") and r["wave"] == 3 for r in rows])
        selected = [r for r, use in zip(rows, mask, strict=True) if use]
        from w39_worry_followup import MAPPING

        names = sorted(lane.read(MAPPING)["items"])
        who = np.unique([r["writer"] for r in selected], return_inverse=True)[1]
        if len(names) != 12 or len(selected) != 2236 or len(np.unique(who)) != 1152:
            raise ValueError("Third-wave concern census differs")
        y = wave_concern_items(selected, names)
        d = {k: v[mask] for k, v in d.items()}
    elif card == "TP109-wave-event-impact":
        mask = np.array([r["kind"] == "event" for r in rows])
        events = [r for r in rows if r["kind"] == "event"]
        ratings = []
        for event in events:
            try:
                value = float(event["impact"])
            except (ValueError, TypeError):
                value = np.nan
            if np.isfinite(value) and not -10 <= value <= 10:
                raise ValueError("Impact outside the released scale")
            ratings.append(value)
        y = np.asarray(ratings)[:, None]
        if np.isfinite(y).sum() != 603:
            raise ValueError("Event impact coverage differs from the source card")
        names = ["event impact"]
        who = np.unique([r["writer"] for r in events], return_inverse=True)[1]
        d = {k: v[mask] for k, v in d.items()}
    elif source == WAVES:
        _, (who, _, _), y, _, _ = per_text(rows, d)
        mask = np.array([r["kind"] in ("short", "long") for r in rows])
        d = {k: v[mask] for k, v in d.items()}
        names = SCALES
    elif card == "TP109-support-items":
        who = np.unique([r["writer"] for r in rows], return_inverse=True)[1]
        names, y = support_items(rows)
    else:
        who = np.unique([r["writer"] for r in rows], return_inverse=True)[1]

        def scales(kind):
            return np.array(
                [
                    [
                        np.mean(
                            [
                                number(r["measures"].get(k + kind + str(i)))
                                for i in (1, 2, 3)
                            ]
                        )
                        for k in "acr"
                    ]
                    for r in rows
                ]
            )

        sat, fr = scales("s"), scales("f")
        y = np.column_stack([sat, fr, sat - fr])
        names = [
            k + "/" + n
            for k in ("satisfaction", "frustration", "balance")
            for n in ("autonomy", "competence", "relatedness")
        ]
    require_pin(fit.ROOT / "registration.json", REG)
    pins = lane.read(fit.ROOT / "registration.json")["models"]
    for name in ("tags.npz", "channels.npz"):
        require_pin(fit.MODELS / name, pins[name])
    with np.load(fit.MODELS / "channels.npz") as f:
        if not np.array_equal(np.arange(9)[f["active"]], np.arange(9)):
            raise ValueError("Missing channel direction")
        cw, cb = f["parameters"][:-1].T, f["parameters"][-1]
    q = fit.ROOT / "jobs/Q21"
    require_pin(q / "receipt.json", Q21)
    require_pin(q / "pride.npz", lane.read(q / "receipt.json")["outputs"]["pride.npz"])
    with np.load(q / "pride.npz") as f:
        v = f["theta"].ravel()
    cw, cb = np.vstack([cw, v[:-1]]), np.r_[cb, v[-1]]
    with np.load(fit.MODELS / "tags.npz") as f:
        tw, tb = f["weights"], f["bias"]
    if not np.allclose(
        expit(d["x"] @ cw.T + cb), d["ten"], atol=1e-5
    ) or not np.allclose(d["needX"] @ tw.T + tb, d["tagLogits"], atol=1e-5):
        raise ValueError("Original readings did not reproduce")
    scores = np.column_stack([d["ten"], group_scores(d["tagLogits"])])
    pairs = [(a, b) for a in range(scores.shape[1]) for b in range(y.shape[1])]
    rot = np.empty((1000, *scores.shape), dtype=float)
    for i in range(len(rot)):
        check()
        weights = heads(np.vstack([cw, tw]), "TP109", "rot", i)
        rot[i] = np.column_stack(
            [
                expit(d["x"] @ weights[:10].T + cb),
                group_scores(d["needX"] @ weights[10:].T + tb),
            ]
        )
    result = own.run(scores, y, pairs, who, R_rot=rot, B=2000, seed=23)
    check()
    worry = own.run(
        d["worry"].reshape(-1, 1),
        y,
        [(0, j) for j in range(y.shape[1])],
        who,
        B=2000,
        seed=23,
    )
    return {
        "card": card,
        "counts": {
            "texts": len(y),
            "writers": len(np.unique(who)),
            "validRatings": np.isfinite(y).sum(0).tolist(),
        },
        "control": {"trainedReadingsReproduced": True, "rotations": len(rot)},
        "tables": {
            "readings": [*CHANNELS, *GROUPS],
            "ratings": names,
            "frozen": result,
            "worry": worry,
        },
        "limit": "Partial source atlas. Source-wide false discovery marks await the remaining source ratings. The worry scalar has no rotated head. These cells are descriptive.",
    }
