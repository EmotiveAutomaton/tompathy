"""Channel mixture and trajectory controls, only the staged and bound local projections."""

import numpy as np
import word_table_lane as lane
from r44_cal import receipt, standard
from r44_lock import seed
from r44_modes import MODELS, drift, simulate
from scipy.special import softmax


def anxiety(w, root, check):
    from r44_test import interval
    from r44_text import AREA
    from w39_waves import WAVES, frozen

    assert receipt(root, "TP249-smorgasbord-bind")["worryPin"] == lane.pin(
        AREA
        / "20261129-r39/real-world-worry-waves/raw/real_world_worry_waves_dataset.csv"
    )
    rows, data = frozen(w, WAVES, ("ten", "worry"), check)
    idx = np.array([i for i, r in enumerate(rows) if r["kind"] == "long"])
    group = np.unique([rows[i]["writer"] for i in idx], return_inverse=True)[1]
    assert len(set(group)) == 1152
    rating = [
        "worry",
        "anxiety",
        "fear",
        "sadness",
        "anger",
        "happiness",
        "relaxation",
        "disgust",
    ]

    def value(r, k):
        try:
            x = float(r["measures"][k])
            return x if 1 <= x <= 9 else np.nan
        except (TypeError, ValueError):
            return np.nan

    y = np.array([[value(rows[i], k) for k in rating] for i in idx])
    weights = softmax(
        standard(
            np.column_stack(
                [data["ten"][idx][:, [6, 4, 5, 0]], data["worry"][idx].reshape(-1)]
            )
        ),
        axis=1,
    )
    ent = -(weights * np.log(weights.clip(1e-30))).sum(1)
    corner = np.sqrt(np.sum(weights**2, axis=1) + 1 - 2 * weights.max(1))
    v = np.column_stack([ent, corner, weights])
    intensity = np.column_stack([np.maximum(y[:, 0], y[:, 1]), y[:, 2:5]])
    level = intensity.max(1)
    use = (
        np.isfinite(y).all(1)
        & (level >= 6)
        & ((intensity == level[:, None]).sum(1) == 1)
    )
    label = np.argmax(intensity, axis=1)
    # More negative means higher negativity. Use observed scale averages, not text features.
    negative = y[:, [0, 1, 2, 3, 4, 7]].mean(1)
    positive = y[:, [5, 6]].mean(1)
    size = np.log1p([len(rows[i]["text"].split()) for i in idx])
    wave = np.array([int(rows[i]["wave"]) for i in idx])
    cov = np.column_stack(
        [
            label == 0,
            np.ones(len(idx)),
            level,
            negative,
            positive,
            size,
            wave == 2,
            wave == 3,
        ]
    )
    out = {}
    base = use & (label == 0)
    for i, k in enumerate(["anxious", "fear", "sadness", "anger"]):
        arm = use & (label == i)
        if len(set(group[arm])) < 11:
            out[k] = None
            continue
        row = {
            "episodes": int(arm.sum()),
            "writers": len(set(group[arm])),
            "levels": v[arm].mean(0).tolist(),
        }
        if i:
            valid = arm | base
            row["adjusted"] = interval(
                cov[valid], v[valid], group[valid], "TP249-anxiety-" + k
            )
        else:
            people, c = np.unique(group[base], return_inverse=True)
            g = np.random.default_rng(seed("TP249-mixture"))
            counts = np.bincount(c)
            sums = np.column_stack([np.bincount(c, r) for r in weights[base].T])
            draws = g.integers(len(people), size=(2000, len(people)))
            row["weightCI"] = np.quantile(
                sums[draws].sum(1) / counts[draws].sum(1)[:, None],
                [0.025, 0.975],
                axis=0,
            ).T.tolist()
        out[k] = row
    return {
        "arms": out,
        "available": len(idx),
        "retained": int(use.sum()),
        "writers": len(set(group[use])),
        "order": [
            "entropy",
            "distance",
            "fear",
            "sadness",
            "rage",
            "seeking",
            "worryProxy",
        ],
        "sourcePin": lane.pin(w / "jobs/Q37" / WAVES / "done.json"),
    }


def oracle(check):
    # Separate positive control. The unavailable generating state goes into the forecast.
    out = {}
    for m in [4, 8, 12]:
        values = []
        for i in range(20):
            g = np.random.default_rng(seed(f"TP249-oracle:{m}:{i}"))
            state = g.bit_generator.state
            arr, split, _ = simulate(g, str(m), 1.25)
            g.bit_generator.state = state
            plain = simulate(g, "drift", 0)[0]
            delta = arr - plain
            z, _, _, _ = drift(arr, split)
            train = split == 0
            h = np.column_stack(
                [delta[:, 4:-1].reshape(-1, 10), np.ones(delta[:, 4:-1].size // 10)]
            )
            target = z.reshape(-1, 10)
            use = np.repeat(train, z.shape[1])

            def predict(target, h=h, use=use, split=split, z=z):
                b = np.linalg.lstsq(h[use], target[use], rcond=None)[0]
                pred = h @ b
                test = np.repeat(split == 2, z.shape[1])
                return float(
                    np.mean((target[test] - pred[test]) ** 2) / np.var(target[test])
                )

            values.append((predict(arr[:, 5:].reshape(-1, 10)), predict(target)))
        check()
        out[str(m)] = np.mean(values, axis=0).tolist()
    return out


def run(w, root, unit, check):
    gates = receipt(root, "TP249-cal")["models"]
    names = [k for k in MODELS if gates[k]["passNull"]]
    if unit == "TP249-oracle":
        return oracle(check)
    if unit == "TP249-anxiety":
        return anxiety(w, root, check)
    if unit == "TP249-tally":
        return {
            "prototypes": len(names),
            "powered": sum(m["passDose"] for m in gates.values()),
            "rankValidated": sum(m["rankValidated"] for m in gates.values()),
            "evaluated": receipt(root, "TP249-smorgasbord")["evaluated"],
        }
    assert names and unit == "TP249-smorgasbord"
    from r44_live import trajectories

    return trajectories(root, check, names)
