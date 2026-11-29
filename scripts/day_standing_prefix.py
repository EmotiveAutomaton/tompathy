"""Prepare the original DU chat roster and independently reproduce B/W agreement."""

import numpy as np
from day_doing_inputs import HANDOFF
from day_standing_prefix_check import agreement
from rapid_head_check import bound, pin
from rapid_marks import CHOICES
from rapid_standing_agreement import prepare
from word_table_lane import write


def run(out, check):
    from day_cpu import DAY

    handoff = bound(DAY / "standing-chat-handoff.json", HANDOFF)
    result = prepare(out, check, handoff=handoff)
    if (result["card"], result["counts"], result["fields"]) != (
        "TP77-standing-chat-prefix",
        {"ed": 24850},
        list(CHOICES),
    ):
        raise ValueError("Different DU chat panel")
    with np.load(
        bound(out / "aligned.npz", result["privateAlignmentPin"]), allow_pickle=False
    ) as z:
        a, b, persons = z["B"], z["W"], z["persons"]
        if (len(set(z["ids"])), len(np.unique(persons)), int((b[:, 0] >= 0).sum())) != (
            24850,
            810,
            22016,
        ) or not np.all(z["sources"] == "ed"):
            raise ValueError(
                "Original DU chat identifiers, writers or W coverage differ"
            )
    fields = result["fields"]
    other = {
        field: agreement(a[:, j], b[:, j], persons, CHOICES[field], check)
        for j, field in enumerate(fields)
    }
    j = fields.index("standing")
    both = (a[:, j] == CHOICES["standing"].index("rose")) & (
        b[:, j] == CHOICES["standing"].index("rose")
    )
    earned = fields.index("earned")
    other["earnedAmongJointRises"] = agreement(
        a[both, earned], b[both, earned], persons[both], CHOICES["earned"][:2], check
    )
    source = {
        k: result[k]
        for k in (
            "counts",
            "readerReceipts",
            "protocols",
            "privateAlignmentPin",
            "nativeReturnPin",
            "fields",
            "nextOrdinal",
        )
    }
    source["privateTablePin"] = pin(out / "table.json")
    builds = [result["tables"]["ed"], other]
    write(out / "input.json", source)
    for key, data in zip(("a", "b"), builds, strict=True):
        write(out / f"build-{key}.json", data)
    return source, builds
