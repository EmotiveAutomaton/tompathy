"""Bind forum labels locally and run TP125(a) on anonymous cluster-count patterns."""

from collections import Counter

import word_table_lane as lane
from rapid_gpu import require_pin
from w39_leg40 import write

GO_INTAKE = "7d521e3a7e83ac940cc1f2d94be4c175f65a28389e35a253a34ff33bb0d15f5f"


def prepare(week, check):
    import numpy as np
    from tompathy_engine.eval.readers.affect_data import go_comments

    root = week.parent / "readers/data/go-emotions"
    require_pin(root / "intake.json", GO_INTAKE)
    path = week / "copies/TP125-counts.json"
    if path.exists():
        if lane.read(path)["intakePin"] != GO_INTAKE:
            raise ValueError("Earlier forum count table differs")
        return path
    check()
    raw, truth, names, receipt = go_comments(root)
    included = raw["source_split"].ne("unreleased").to_numpy()
    keep = raw.loc[included]
    fields = ("caring", "sadness", "admiration", "gratitude")
    values = {s: truth[included, names.index(s)] for s in fields}
    # Give known authors one cluster each; independent anonymous comments have no linkable author.
    people = np.where(
        keep.writer_known, "writer/" + keep.writer, "comment/" + keep.id
    ).astype(str)
    _, group = np.unique(people, return_inverse=True)
    code = values["caring"] + 2 * values["sadness"] + 4 * values["admiration"]
    bins = np.zeros((int(group.max()) + 1, 8), dtype=np.int64)
    np.add.at(bins, (group, code), 1)
    histogram = Counter(tuple(int(v) for v in row) for row in bins)
    counts = {s: int(v.sum()) for s, v in values.items()}
    counts.update(
        released=len(keep),
        unknownAuthorComments=int((~keep.writer_known).sum()),
        clusters=len(bins),
        rawComments=len(raw),
    )
    check()
    write(
        path,
        {
            "intakePin": receipt["intakePin"],
            "counts": counts,
            "profiles": [[list(row), n] for row, n in sorted(histogram.items())],
        },
    )
    return path


def measure(week, check):
    import numpy as np
    import op_cotravel as op

    path = week / "copies/TP125-counts.json"
    source = lane.read(path)
    if source["intakePin"] != GO_INTAKE:
        raise ValueError("Unbound GoEmotions source")
    counts = source["counts"]
    groups, codes = [], []
    for profile, frequency in source["profiles"]:
        if len(profile) != 8 or min(profile) < 0 or frequency < 1:
            raise ValueError("Invalid anonymous cluster profile")
        values = np.repeat(np.arange(8), profile)
        for _ in range(frequency):
            groups.append(np.full(len(values), len(groups), dtype=int))
            codes.append(values)
    people, code = np.concatenate(groups), np.concatenate(codes)
    labels = [(code >> j) & 1 for j in range(3)]
    if (
        len(groups) != counts["clusters"]
        or len(code) != counts["released"]
        or [int(v.sum()) for v in labels]
        != [counts[k] for k in ("caring", "sadness", "admiration")]
    ):
        raise ValueError("Anonymous profiles do not reproduce source counts")
    check()
    result = op.lift(
        *labels,
        cluster=people,
        B=2000,
        seed=23,
    )
    calls = {
        v: op.verdict(result, v)["word"] for v in ("lift_above_one", "lift_beats_c")
    }
    word = (
        "met"
        if all(v == "met" for v in calls.values())
        else ("missed" if "missed" in calls.values() else "undecided")
    )
    write(
        week / "cards/TP125-forum/result.json",
        {
            "card": "TP125-forum",
            "control": counts["released"] == 54263,
            "counts": counts,
            "lift": result,
            "calls": calls,
            "verdict": word,
            "sourceReceiptPin": source["intakePin"],
            "anonymousCountsPin": lane.pin(path),
            "limit": "These labels record what raters paired on comments. They do not establish the writer’s feeling or identify tears.",
        },
    )
    return 0
