"""TP140. Reciprocal liking and points with dialogue-local roles and fixed pre-talk priorities."""

import gzip
import itertools
import json
from collections import Counter
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_leg40_negotiation import LIKING

ROLES = ("mturk_agent_1", "mturk_agent_2")
RANKS = ("High", "Medium", "Low")


def outcomes(week):
    p = week.parent / "readers/data/casino/data/casino.json"
    previous = lane.read(week / "cards/TP129-binding/result.json")
    require_pin(p, previous["sourcePin"])
    reasons = lane.read(week / "week41/inputs/Q65.json")
    if reasons["source"] != previous["sourcePin"] or reasons["rows"] != 6180:
        raise ValueError("Negotiation reasons differ from original release")
    points, likes, agreement = [], [], []
    for d in lane.read(p):
        people = [d["participant_info"][r] for r in ROLES]
        priorities = [
            [person["value2issue"][rank] for rank in RANKS] for person in people
        ]
        if {frozenset(row) for row in priorities} != {
            frozenset(("Food", "Water", "Firewood"))
        }:
            raise ValueError("Invalid assigned priority permutation")
        agreement.append(sum(x == y for x, y in zip(*priorities)))
        points.append([person["outcomes"]["points_scored"] for person in people])
        likes.append(
            [
                1 + LIKING.index(person["outcomes"]["opponent_likeness"])
                for person in people
            ]
        )
    x, y = np.asarray(points, float), np.asarray(likes, float)
    if (
        x.shape != (1030, 2)
        or not np.isfinite([x, y]).all()
        or not set(agreement) <= {0, 1, 3}
    ):
        raise ValueError("Missing dialogue outcomes")
    return (
        x,
        y,
        np.asarray(agreement),
        {
            "sourcePin": previous["sourcePin"],
            "reasonManifestPin": lane.pin(week / "week41/inputs/Q65.json"),
            "dialogues": len(x),
            "roles": x.size,
            "reasons": reasons["rows"],
            "priorityAgreementCounts": dict(Counter(agreement)),
        },
    )


def opening_vectors(week, check):
    folder = week / "leg40/inputs/Q62-source"
    done = lane.read(folder / "done.json")
    manifest = week / "leg40/inputs/q62-turns.json"
    require_pin(manifest, done["inputPin"])
    meta = lane.read(manifest)
    turns = manifest.parent / meta["file"]
    require_pin(turns, meta["sha256"])
    seen = np.zeros((1030, 2), int)
    first = np.zeros((1030, 2, 384))
    play = np.zeros((1030, 2))
    with gzip.open(turns, "rt", encoding="utf8") as f:
        rows = map(json.loads, f)
        for file, stamp in sorted(done["batches"].items()):
            check()
            p = folder / file
            require_pin(p, stamp)
            with np.load(p, allow_pickle=False) as d:
                ids = d["who"]
                want = np.asarray([row[:2] for row in itertools.islice(rows, len(ids))])
                if not np.array_equal(ids, want):
                    raise ValueError("Turn order differs from the original Q62 roster")
                for (i, j), x, score in zip(ids, d["x"], d["ten"][:, 1], strict=True):
                    if seen[i, j] < 2:
                        first[i, j] += x
                    play[i, j] += score
                    seen[i, j] += 1
        if next(rows, None) is not None or seen.sum() != 11919 or np.any(seen == 0):
            raise ValueError("Incomplete roles in Q62")
    first /= np.minimum(seen, 2)[:, :, None]
    first[seen < 2] = np.nan
    return (
        first,
        play / seen,
        int(np.sum(np.all(seen >= 2, axis=1))),
        lane.pin(folder / "done.json"),
    )


def measure(week, name, check):
    import op_dyad as op

    test = lane.read(week / "week41/selftests/dyad.json")
    require_pin(Path(op.__file__), test["sha256"])
    if not test["passed"]:
        raise ValueError("Dyad operator selftest failed")
    points, likes, agreement, record = outcomes(week)
    if name == "TP140-binding":
        return dict(
            record,
            fields=["value2reason", "value2issue"],
            outcomeSource="TP129 verified liking and points",
            limit="Each role is unique within a dialogue. Cross-dialogue identity is unavailable.",
        )
    if name == "TP140-gap":
        close = likes.ravel() / likes.std()
        gap = ((points[:, ::-1] - points) / points.std()).ravel()
        result = op.gap(
            np.arange(2060),
            close,
            gap,
            center=False,
            cluster=np.repeat(np.arange(1030), 2),
            m=0.101,
            seed=41,
        )
        kinds = ("falls_both_ways", "rises_with_gap", "flat")
    elif name == "TP140-likeness-openings":
        features, play, n, qpin = opening_vectors(week, check)
        record.update(
            completeFirstTwoForBoth=n, missingFirstTwoForEither=1030 - n, sourceQ62=qpin
        )
        controls = [
            np.column_stack((play[:, 1 - j], points[:, j], points[:, 1 - j], agreement))
            for j in (0, 1)
        ]
        result = op.likeness(
            features[:, 0],
            features[:, 1],
            likes[:, 0],
            likes[:, 1],
            *controls,
            m=0.107,
            seed=41,
        )
        kinds = ("likeness_adds",)
    else:
        raise ValueError("Unavailable negotiation table")
    check()
    return dict(
        record,
        operatorPin=test["sha256"],
        result=result,
        verdicts={k: op.verdict(result, k) for k in kinds},
        limit="Dialogue-level associations in assigned camping bargains; the gap design compares different dyads.",
    )
