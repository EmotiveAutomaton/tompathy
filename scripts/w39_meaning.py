"""TP99 compares registered definition vectors with correlations of saved head readings."""

import gzip
import json
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from scipy.special import expit
from scipy.stats import rankdata
from tompathy_engine.packs.trigger import TAGS
from w39_cards import CHANNELS
from w39_carry import load

Q20 = "d7520ece843c5805b26be7b746c452eedc09b71940b263ed241251bed33bcaef"


def opening_scores(check):
    import week_spark as fit
    from rapid_q24b import ROSTER, ROSTER_PIN
    from w39_frozen import Q21

    root = fit.ROOT / "jobs/Q20"
    require_pin(root / "receipt.json", Q20)
    rec = lane.read(root / "receipt.json")
    require_pin(ROSTER, ROSTER_PIN)
    with gzip.open(ROSTER, "rt") as f:
        keys = [key for group in map(json.loads, f) for _, key in group]
    lookup = {key: j for j, key in enumerate(dict.fromkeys(keys))}
    scores = np.empty((len(lookup), 29))
    seen = set()
    pride = fit.ROOT / "jobs/Q21"
    require_pin(pride / "receipt.json", Q21)
    require_pin(
        pride / "pride.npz", lane.read(pride / "receipt.json")["outputs"]["pride.npz"]
    )
    with np.load(pride / "pride.npz", allow_pickle=False) as d:
        theta = d["theta"].ravel()
    for filename, expected in sorted(rec["vectors"].items()):
        check()
        vp = root / "vectors" / filename
        hp = root / ("scores-" + filename)
        require_pin(vp, expected)
        require_pin(hp, rec["outputs"][hp.name])
        with (
            np.load(vp, allow_pickle=False) as vectors,
            np.load(hp, allow_pickle=False) as data,
        ):
            indices = [
                (i, lookup[k])
                for i, k in enumerate(data["ids"].astype(str))
                if k in lookup
            ]
            if not indices:
                continue
            ix, rows = np.array(indices, dtype=int).T
            if any(j in seen for j in rows) or len(set(rows)) != len(rows):
                raise ValueError("Duplicate saved opening score")
            seen.update(rows)
            x = vectors["x"][ix].astype(float)
            scores[rows] = np.column_stack(
                (
                    data["channels"][ix],
                    expit(x @ theta[:-1] + theta[-1]),
                    data["tags"][ix],
                )
            )
    if len(seen) != len(lookup):
        raise ValueError("Missing saved opening prediction")
    return scores[[lookup[i] for i in keys]]


def compare(data, labels, vectors, defs):
    import op_mantel as op

    if data.shape[1] != len(labels) or not np.isfinite(data).all():
        raise ValueError("Incomplete head table")
    constant = [labels[i] for i in np.flatnonzero(np.ptp(data, axis=0) == 0)]
    missing = [k for k in defs if k not in labels]
    if missing or constant:
        return {
            "rows": len(data),
            "void": True,
            "missing": missing,
            "constant": constant,
            "reason": "At least one of the 29 registered rank correlations is undefined.",
        }
    ranks = rankdata(data, axis=0)
    B = np.corrcoef(ranks.T)
    entries = {}
    for name, emb in vectors.items():
        x = np.array([emb[k] for k in labels], float)
        n = np.linalg.norm(x, axis=1)
        if not np.isfinite(x).all() or np.any(n == 0):
            raise ValueError("Nonfinite or empty definition vector")
        normalized = x / n[:, None]
        A = normalized @ normalized.T
        if (
            not np.allclose(np.diag(A), 1)
            or not np.allclose(A, A.T)
            or not np.allclose(np.diag(B), 1)
        ):
            raise ValueError("Similarity control failed")
        r = op.run(
            A,
            B,
            [int(k not in CHANNELS) for k in labels],
            [defs[k]["valence"] for k in labels],
            seed=23,
        )
        entries[name] = {
            "result": r,
            "plain": op.verdict(r, hi=0.5, lo=0.2),
            "valenceHeld": op.verdict(r, hi=0.30, lo=0.2, key="rho_beyond_valence"),
        }
    return {"rows": len(data), "embedders": entries}


def run(week, check):
    defsfile = Path(__file__).with_name("w39_definitions.json")
    defs = lane.read(defsfile)["definitions"]
    labels = list(CHANNELS) + ["acceptance" if k == "belonging" else k for k in TAGS]
    if set(defs) != set(labels) or len(labels) != 29:
        raise ValueError("Label registry differs")
    job = week / "jobs/Q38-embeddings"
    rec = lane.read(job / "definitions-done.json")
    if rec["definitionPin"] != lane.pin(defsfile):
        raise ValueError("Definitions differ from embedded wording")
    for name, h in rec["files"].items():
        if Path(name).name != name:
            raise ValueError("Unexpected embedding member")
        require_pin(job / "embeddings" / name, h)
    base = lane.read(job / "embeddings/base-vectors.json")
    vectors = {
        "B": {
            k: lane.read(job / "embeddings" / (k + ".json"))["vector"] for k in labels
        },
        "base": dict(zip(base["labels"], base["vectors"], strict=True)),
    }
    folder, src = load(week)
    tables = {}
    for panel in ("ed", "envent"):
        check()
        with np.load(folder / (panel + "-mark.npz"), allow_pickle=False) as d:
            fields = src["panels"][panel]["channels"] + labels[10:]
            # Omitted tag biases and the logistic link preserve all within-tag ranks.
            data = np.column_stack((d["scores"], d["x"] @ d["tags"].T))
        tables[panel] = compare(data, fields, vectors, defs)
    tables["blogOpenings"] = compare(opening_scores(check), labels, vectors, defs)
    return {
        "card": "TP99",
        "counts": {k: v["rows"] for k, v in tables.items()},
        "control": {"labels": 29, "definitionPin": lane.pin(defsfile)},
        "tables": tables,
        "limit": "Reader B carries the registered comparison. Both outputs are functions of words; similarity can also reflect shared valence.",
    }
