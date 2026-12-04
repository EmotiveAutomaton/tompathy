"""Compare matched Hippocorpus tellings in place, using Q30's original sentence readings."""

import csv
import hashlib
from collections import defaultdict

import numpy as np
import week_spark as fit
import word_table_lane as lane
from day_archive_jobs import AREA, STORIES, opaque
from day_story_openness import encoder
from day_story_order import REG as Q30_REG
from day_story_order import SOURCE
from rapid_gpu import require_pin
from scipy.special import expit
from tompathy_engine.eval.readers.tp31_teacher import sentences
from w39_cards import CHANNELS
from w39_frozen import REG
from w39_leg40 import write
from w39_leg40_sources import RELEASES, STAGE


def load_texts(path, category):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if any(r["memType"] != category for r in rows):
        raise ValueError("Unexpected memory category")
    return rows


def pairs(first, second):
    def index(rows):
        grouped = defaultdict(list)
        for i, row in enumerate(rows):
            if row["recAgnPairId"].strip() and row["story"].strip():
                grouped[row["recAgnPairId"].strip()].append(i)
        return grouped

    a, b = index(first), index(second)
    return [
        (a[k][0], b[k][0])
        for k in sorted(a.keys() & b.keys())
        if len(a[k]) == len(b[k]) == 1
    ]


def measure(week, check):
    proof_path = week / "cards/TP123-retold-intake/result.json"
    proof = lane.read(proof_path)
    archive = week.parent / "day-20261128/archive-b/jobs/Q30"
    require_pin(archive / "receipt.json", SOURCE)
    rec = lane.read(archive / "receipt.json")
    if not proof["checked"] or rec["result"]["sourcePin"] != proof["sourceRecalledPin"]:
        raise ValueError("Recalled source differs from Q30")
    original = AREA / STORIES
    release = STAGE / RELEASES["TP123-retold-intake"]
    retold = release / "hcV3-stories-retold.csv"
    require_pin(release / "STAGED.json", proof["markerPin"])
    require_pin(retold, proof["files"][retold.name])
    require_pin(original, proof["sourceRecalledPin"])
    first, second = load_texts(original, "recalled"), load_texts(retold, "retold")
    matches = pairs(first, second)
    if len(matches) != proof["oneToOneKeys"]:
        raise ValueError("One-to-one pair count differs")
    matched = [
        (a, b)
        for a, b in matches
        if first[a]["WorkerId"].strip()
        and first[a]["WorkerId"] == second[b]["WorkerId"]
    ]
    if not matched:
        raise ValueError("No pair has a verified common writer")
    require_pin(archive / "stories.json", rec["artifacts"]["stories.json"])
    roster = lane.read(archive / "stories.json")
    salt = (archive.parent.parent / "Q30-private-salt").read_bytes()
    pieces = []
    for row, saved in zip(first, roster, strict=True):
        text = sentences(row["story"])
        if (
            opaque(salt, "story", row["AssignmentId"]),
            opaque(salt, "writer", row["WorkerId"]),
            len(text),
        ) != (saved["id"], saved["writer"], saved["n"]):
            raise ValueError("Original story, writer or sentence roster differs")
        pieces.extend(
            (hashlib.sha256(f"{saved['id']}:{j}".encode()).hexdigest(), s)
            for j, s in enumerate(text)
        )

    model_reg = fit.ROOT / "registration.json"
    require_pin(model_reg, REG)
    files = lane.read(model_reg)["models"]
    base_files = {p: h for p, h in files.items() if p.startswith("base/")}
    if not base_files:
        raise ValueError("No pinned base encoder")
    for p, h in base_files.items():
        check()
        require_pin(fit.MODELS / p, h)
    cfg_path = archive.parent.parent / "spark.json"
    require_pin(cfg_path, Q30_REG)
    cfg = lane.read(cfg_path)
    if cfg["weekRegistration"] != REG:
        raise ValueError("Q30 and the registered channel head differ")
    channel_pin = files["channels.npz"]
    pride_pin = cfg["pridePin"]
    require_pin(fit.MODELS / "channels.npz", channel_pin)
    pride = fit.ROOT / "jobs/Q21/pride.npz"
    require_pin(pride, pride_pin)
    with (
        np.load(fit.MODELS / "channels.npz", allow_pickle=False) as h,
        np.load(pride, allow_pickle=False) as p,
    ):
        active = np.r_[np.arange(9)[h["active"]], 9]
        weights = np.column_stack((h["parameters"][:-1], p["theta"].ravel()[:-1]))
        bias = np.r_[h["parameters"][-1], p["theta"].ravel()[-1]]

    saved_scores = []
    cache = {}
    for i in range(0, len(pieces), 100):
        check()
        name = f"frozen/from-{i:06d}.npz"
        require_pin(archive / name, rec["artifacts"][name])
        with np.load(archive / name, allow_pickle=False) as items:
            group = pieces[i : i + 100]
            if items["id"].tolist() != [ident for ident, _ in group]:
                raise ValueError("Original sentence order differs")
            scores = items["ten"][:, active]
            if (
                not np.isfinite(scores).all()
                or np.max(
                    np.abs(expit(items["x"].astype(float) @ weights + bias) - scores)
                )
                > 1e-5
            ):
                raise ValueError("Original frozen channel readings differ")
            saved_scores.extend(scores)
            for (_, text), values in zip(group, scores, strict=True):
                cache.setdefault(text, values)
    offsets = np.r_[0, np.cumsum([r["n"] for r in roster])]
    old = [
        np.mean(saved_scores[offsets[a] : offsets[a + 1]], axis=0) for a, _ in matched
    ]
    out = week / "cards/TP123-retell"
    encode = None
    new, used, scored = [], 0, 0
    for i in range(0, len(matched), 16):
        check()
        unit = matched[i : i + 16]
        section = [sentences(second[b]["story"]) for _, b in unit]
        if not all(section):
            raise ValueError("An eligible retelling contains no sentences")
        source_pin = hashlib.sha256(
            repr(
                [
                    (
                        roster[a]["id"],
                        [hashlib.sha256(t.encode()).hexdigest() for t in ts],
                    )
                    for (a, _), ts in zip(unit, section, strict=True)
                ]
            ).encode()
        ).hexdigest()
        dst = out / "batches" / f"{i:05}.json"
        if not dst.exists():
            missing = list(
                dict.fromkeys(t for ts in section for t in ts if t not in cache)
            )
            new_values = {}
            if missing:
                if encode is None:
                    encode = encoder(fit.MODELS / "base")
                predictions = expit(
                    encode(missing, check).astype(float) @ weights + bias
                )
                new_values = dict(zip(missing, predictions, strict=True))
            means = [
                np.mean(
                    [cache[t] if t in cache else new_values[t] for t in ts], axis=0
                ).tolist()
                for ts in section
            ]
            write(
                dst,
                {
                    "binding": source_pin,
                    "means": means,
                    "reused": sum(t in cache for ts in section for t in ts),
                    "computed": len(missing),
                },
            )
        batch = lane.read(dst)
        arr = np.asarray(batch["means"])
        if (
            batch["binding"] != source_pin
            or arr.shape != (len(unit), len(active))
            or not np.isfinite(arr).all()
            or np.any((arr < 0) | (arr > 1))
        ):
            raise ValueError("Retelling batch binding or range differs")
        new.extend(arr)
        used += batch["reused"]
        scored += batch["computed"]
        write(out / "progress.json", {"pairs": len(new), "total": len(matched)})
    new, old = np.asarray(new), np.asarray(old)
    who = np.unique([roster[a]["writer"] for a, _ in matched], return_inverse=True)[1]
    dif = new - old
    counts = np.bincount(who)
    totals = np.zeros((len(counts), dif.shape[1]))
    np.add.at(totals, who, dif)
    rng = np.random.default_rng(23)
    boot = []
    for _ in range(2000):
        draw = rng.integers(0, len(counts), size=len(counts))
        boot.append(totals[draw].sum(0) / counts[draw].sum())
    lo, hi = np.quantile(boot, [0.025, 0.975], axis=0)
    table = {
        CHANNELS[j]: {
            "first": float(old[:, i].mean()),
            "second": float(new[:, i].mean()),
            "delta": float(dif[:, i].mean()),
            "lo": float(lo[i]),
            "hi": float(hi[i]),
        }
        for i, j in enumerate(active)
    }
    write(
        out / "result.json",
        {
            "card": "TP123-retell",
            "paired": len(matched),
            "oneToOne": len(matches),
            "writers": len(counts),
            "distinctWriterExcluded": len(matches) - len(matched),
            "originalSentencesVerified": len(pieces),
            "reusedRetellingSentences": used,
            "newSentenceCalculations": scored,
            "writerDraws": 2000,
            "rows": table,
            "inactive": [CHANNELS[j] for j in range(10) if j not in active],
            "firstSourcePin": proof["sourceRecalledPin"],
            "secondSourcePin": proof["files"][retold.name],
            "q30Pin": SOURCE,
            "sourceGatePin": lane.pin(proof_path),
            "headPins": [channel_pin, pride_pin],
            "limit": "A paired change in a frozen text reading describes how the same writer told the episode again. It cannot establish how their experience or memory changed.",
        },
    )
    return 0
