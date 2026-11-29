"""Event panel intake and bundle-operator cards. Writers leave the intake only as salted keys."""

import csv
import hashlib
import hmac
import json
import os
import secrets
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from scipy.stats import rankdata, spearmanr

FEATURES = tuple(lane.core.FEATURES)
RATINGS = [
    "suddenness",
    "familiarity",
    "predict_event",
    "pleasantness",
    "unpleasantness",
    "goal_relevance",
    "chance_responsblt",
    "self_responsblt",
    "other_responsblt",
    "predict_conseq",
    "goal_support",
    "urgency",
    "self_control",
    "other_control",
    "chance_control",
    "accept_conseq",
    "standards",
    "social_norms",
    "attention",
    "not_consider",
    "effort",
    "intensity",
]
GEN = "3d2536b555ac7005080c2cd35aadb4d570992bca70d2017e4d8939525fa3a86b"
OLD = "63c8c1fd700fa1bcc96df78b0e3e89a583553a250f0cf01ff073c3f2f54479fa"
B = "7c5f8d44e34a0cb34def2fd86987044df80f163d1d97d89cb4de61e428ec08c1"
W = "fbb692c9601c14df2de3226fabf0efa9d3569c81e8522219a31b327114c51678"
PREFIX = "d5535116369279e1994f4ec1b052b6bd64377488f6dc41f69784440700725587"


def prepare(week, check):
    prev = week.parent / "day-20261128"
    prior = prev / "TP77-event-ratings-late-a"
    require_pin(prior / "receipt.json", OLD)
    q28 = Path(lane.read(week.parent / "rapid-20261127/Q28-transfer.json")["mirror"])
    require_pin(q28 / "receipt.json", B)
    bp = lane.read(q28 / "receipt.json")["artifacts"]
    q14 = prev / "jobs/G14r"
    require_pin(q14 / "receipt.json", W)
    wp = lane.read(q14 / "receipt.json")["artifacts"]
    require_pin(q14 / "W-prefix.json", PREFIX)
    head = lane.read(q14 / "W-prefix.json")["files"]
    src = (
        week.parent / "readers/data/crowd-enVent2023/corpus/crowd-enVent_generation.tsv"
    )
    require_pin(src, GEN)
    folder = week / "copies"
    folder.mkdir(parents=True, exist_ok=True)
    salt = folder / "event.salt"
    if not salt.exists():
        with salt.open("xb") as f:
            f.write(secrets.token_bytes(32))
    secret = salt.read_bytes()
    bv, wv, y, who, emotion, event_duration, feeling_duration, ids = (
        [],
        [],
        [],
        [],
        [],
        [],
        [],
        [],
    )
    for role, path in (("B", q28 / "B/protocol.json"), ("W", q14 / "W/protocol.json")):
        if lane.read(path)["schema"]["required"] != list(FEATURES):
            raise ValueError("Appraisal order changed")
    with src.open(encoding="utf8", newline="") as f:
        for i, r in enumerate(
            csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        ):
            if i % 128 == 0:
                check()
            ident = lane.string_pin("R37:23:envent:" + r["text_id"])
            ids.append(ident)
            who.append(
                hmac.new(secret, r["prolific_id"].encode(), hashlib.sha256).hexdigest()
            )
            emotion.append(r["emotion"].lower())
            event_duration.append(r["event_duration"].lower())
            feeling_duration.append(r["emotion_duration"].lower())
            y.append(
                [float(r[k]) if r[k] not in ("", "NA") else np.nan for k in RATINGS]
            )
            name = f"from-{i:06d}.json"
            wf = (
                week.parent / "rapid-20261127/jobs/G14/W" / name
                if i < 928
                else q14 / "W" / name
            )
            for path, h, arrays in (
                (wf, head[name] if i < 928 else wp["W/" + name], wv),
                (q28 / "B" / name, bp["B/" + name], bv),
            ):
                raw = path.read_bytes()
                if hashlib.sha256(raw).hexdigest() != h:
                    raise ValueError("Reader row pin differs")
                (row,) = json.loads(raw)
                if row["id"] != ident or row["values"] != lane.core.valid_features(
                    json.loads(row["response"])
                ):
                    raise ValueError("Reader row order or values differ")
                arrays.append(row["values"])
    if (
        len(set(ids)) != 6600
        or len(set(who)) != 2379
        or lane.string_pin("\n".join(ids))
        != "a61e1a161a62204fff17596fe28caf7e53a3c03abf4040079737ea32b3a6f88d"
    ):
        raise ValueError("Event panel mismatch")
    output = folder / "events.npz"
    temp = folder / "events.partial"
    with temp.open("wb") as f:
        np.savez_compressed(
            f,
            id=ids,
            writer=who,
            emotion=emotion,
            eventDuration=event_duration,
            feelingDuration=feeling_duration,
            Y=y,
            B=bv,
            W=wv,
        )
    os.replace(temp, output)
    kappa = {k: lane.read(prior / ("a-" + k + ".json"))["kappa"] for k in FEATURES}
    lane.write(
        folder / "events.json",
        {
            "pin": lane.pin(output),
            "file": output.name,
            "generation": GEN,
            "writerCount": 2379,
            "readerSources": [B, W],
            "agreementSource": OLD,
            "kappa": kappa,
        },
    )


def measure(week, card, check):
    import op_cell_contrast as contrast
    import op_own_cross as own

    folder = week / "copies"
    receipt = lane.read(folder / "events.json")
    require_pin(folder / "events.npz", receipt["pin"])
    with np.load(folder / "events.npz", allow_pickle=False) as f:
        y, who, b, w = (f[x] for x in ("Y", "writer", "B", "W"))
        emotion, edur, fdur = (
            f[k] for k in ("emotion", "eventDuration", "feelingDuration")
        )
    check()
    if b.shape != (6600, 8) or w.shape != b.shape or y.shape != (6600, 22):
        raise ValueError("Event matrix shapes differ")
    counts = {
        "texts": len(y),
        "writers": len(set(who)),
        "missing": dict(zip(RATINGS, np.isnan(y).sum(axis=0).tolist())),
    }
    if card == "TP95":
        pairs = [(i, RATINGS.index(k)) for i, k in enumerate(FEATURES)]
        controls = {}
        panels = {}
        for role, r, names in (
            ("writer", y, RATINGS),
            ("B", b, FEATURES),
            ("W", w, FEATURES),
        ):
            x1, x2 = (
                r[:, names.index("pleasantness")],
                r[:, names.index("unpleasantness")],
            )
            keep = np.isfinite(x1 + x2)
            controls[role] = float(spearmanr(x1[keep], x2[keep]).statistic)
            if not controls[role] < 0:
                raise ValueError("Binding fault: pleasure/unpleasantness control")
        for role, r in (("B", b), ("W", w)):
            check()
            result = own.run(r, y, pairs, who, B=2000, seed=23)
            result["verdicts"] = {
                k: own.verdict(result, p, "above") for k, p in zip(FEATURES, pairs)
            }
            lookup = {FEATURES[p["j"]]: p for p in result["pairs"]}
            result["leadingChecks"] = {
                k: {
                    slow: lookup[k]["own_lo"] > lookup[slow]["own_hi"]
                    for slow in ("suddenness", "social_norms")
                }
                for k in ("pleasantness", "self_responsblt")
            }
            panels[role] = result
        pass_settings = [
            k
            for i, k in enumerate(FEATURES)
            if all(p["pairs"][i]["own"] >= 0.3 for p in panels.values())
        ]
        return {
            "card": card,
            "counts": counts,
            "control": controls,
            "readers": panels,
            "writerFields": RATINGS,
            "readerFields": FEATURES,
            "agreement": receipt["kappa"],
            "settingsEligible": pass_settings,
            "orientation": {
                "social_norms": "Both scales increase for violation of laws or social norms.",
                "standards": "Both scales increase for conflict with the writer's personal ideals.",
            },
            "limit": "The features are ratings of one reported event. These descriptive correlations do not identify stable personal settings.",
        }
    durations = {
        "i had none": 0,
        "seconds": 1,
        "minutes": 2,
        "hours": 3,
        "days": 4,
        "weeks": 5,
        "months": 6,
        "years": 7,
    }
    value = np.array([durations.get(k, np.nan) for k in fdur])
    neg = np.isin(emotion, ["anger", "disgust", "fear", "guilt", "sadness", "shame"])
    pos = np.isin(emotion, ["joy", "pride", "relief", "trust"])
    keep = np.isfinite(value) & np.isfinite(y[:, -1])
    y_rank = rankdata(value[keep])
    strata = [str(int(a)) + ":" + b for a, b in zip(y[keep, -1], edur[keep])]
    control = float(
        y_rank[fdur[keep] == "hours"].mean() - y_rank[fdur[keep] == "minutes"].mean()
    )
    if not control > 0:
        raise ValueError("Binding fault: duration anchor order")
    outcome = contrast.run(
        y_rank, neg[keep], pos[keep], np.array(strata), who[keep], B=2000, seed=23
    )
    return {
        "card": card,
        "part": "a",
        "counts": {
            **counts,
            "used": int(keep.sum()),
            "missingDuration": int(np.isnan(value).sum()),
        },
        "control": {"hoursMinusMinutesRank": control},
        "contrast": outcome,
        "verdict": contrast.verdict(outcome, "higher"),
        "ranks": {
            e: float(y_rank[emotion[keep] == e].mean())
            for e in sorted(set(emotion[keep]))
        },
        "durationCode": durations,
        "limit": "Both durations and intensity are retrospective ordinal judgments by the same writer.",
    }
