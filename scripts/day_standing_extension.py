"""Join only the two additional sources to the already prepared DU chat standing roster."""

from pathlib import Path

import numpy as np
from day_cpu import DAY
from day_doing_inputs import HANDOFF
from day_gpu import verified as gpu_exit
from day_land_ceilings import verified
from day_standing_coverage import PREFIX, REG
from day_standing_prefix_check import agreement as independent
from rapid_cpu_dispatch import ROOT
from rapid_head_check import bound, pin, read
from rapid_land import PUBLIC
from rapid_marks import CHOICES, digest
from rapid_standing_agreement import authors, decode, table
from rapid_standing_return import REG as ORIGINAL
from word_table_lane import write

G12R = "86eb2432af1b6983148d9e4b0f7f68039b82401ecc6c73c051fdbf20b9833221"
CUT = 24850


def tail(folder, source_hash, path_for, width, first, last, ids, check):
    rows = []
    for start in range(first - first % width, last, width):
        if not rows or start % 256 == 0:
            check()
        name = f"from-{start:06d}.json"
        batch = read(bound(folder / name, source_hash[path_for(name)]))
        if [r["id"] for r in batch] != ids[start : start + width]:
            raise ValueError("Standing ordinal or submitted report differs")
        for i, row in enumerate(batch, start):
            if first <= i < last:
                rows.append(decode(row))
    if len(rows) != last - first:
        raise ValueError("Standing suffix length differs")
    return np.asarray(rows, np.int8)


def run(out, check):
    h, prior, _ = verified("DU-standing-inputs")
    handoff = read(bound(DAY / "standing-chat-handoff.json", HANDOFF))
    cfg = read(bound(ROOT / "registration.json", ORIGINAL))
    ids, people, sources, unknown = authors(
        read(bound(ROOT / "inputs/inputs.json", cfg["inputManifest"]))
    )
    bbind, wbind = handoff["B"], handoff["W"]
    bp = Path(bbind["mirror"])
    br = read(bound(bp / "receipt.json", bbind["sourceReceiptPin"]))
    wd = DAY / "jobs/G12r"
    gpu_exit(wd, REG)
    wr = read(bound(wd / "receipt.json", G12R))
    original = read(bound(wd / "W-prefix.json", PREFIX))
    coverage = read(PUBLIC / "readers-g12r-standing-coverage-2026-11.json")
    if (
        coverage["sourceReceiptPin"] != G12R
        or coverage["originalPrefixPin"] != PREFIX
        or coverage["inputPin"] != digest("\n".join(ids))
        or original["nextOrdinal"] != 27214
        or original["valid"]
        != wbind["sources"]["ed"]["valid"] + wbind["sources"]["envent"]["valid"]
        or wbind["nextOrdinal"] != 27214
        or prior["source"]["readerReceipts"]["B"] != bbind["sourceReceiptPin"]
        or prior["source"]["readerReceipts"]["W"] != wbind["sourceReceiptPin"]
    ):
        raise ValueError("Different original or resumed standing roster")
    bproto = read(bound(bp / "B/protocol.json", br["result"]["protocolPin"]))
    wproto = read(bound(wd / "W/protocol.json", original["protocolPin"]))
    old = Path(wbind["mirror"]) / "W"
    bound(old / "protocol.json", original["protocolPin"])
    if (
        bproto["inputPin"] != coverage["inputPin"]
        or wproto["inputPin"] != coverage["inputPin"]
        or wproto["width"] != 1
        or bproto["width"] not in (1, 2, 4)
    ):
        raise ValueError("Different original standing protocols")
    first = DAY / "DU-standing-inputs-a"
    with np.load(
        bound(first / "aligned.npz", prior["source"]["privateAlignmentPin"]),
        allow_pickle=False,
    ) as f:
        if not np.array_equal(f["ids"], ids[:CUT]) or not np.array_equal(
            f["persons"], people[:CUT]
        ):
            raise ValueError("Original chat rows or writers changed")
        b0, w0 = f["B"], f["W"]
    boundary = original["nextOrdinal"]
    b = np.vstack(
        (
            b0,
            tail(
                bp / "B",
                br["artifacts"],
                lambda k: "B/" + k,
                bproto["width"],
                CUT,
                len(ids),
                ids,
                check,
            ),
        )
    )
    w = np.vstack(
        (
            w0,
            tail(old, original["files"], lambda k: k, 1, CUT, boundary, ids, check),
            tail(
                wd / "W",
                wr["artifacts"],
                lambda k: "W/" + k,
                1,
                boundary,
                len(ids),
                ids,
                check,
            ),
        )
    )
    for k, stats in coverage["panels"].items():
        group = sources == k
        if (int(group.sum()), int(np.count_nonzero(w[group, 0] >= 0))) != (
            stats["rows"],
            stats["valid"],
        ):
            raise ValueError("W source coverage differs from released measurements")
    if int(np.count_nonzero(b[:, 0] >= 0)) != br["result"]["valid"]:
        raise ValueError("B coverage differs from its released census")
    aligned = out / "aligned.npz"
    with aligned.open("xb") as f:
        np.savez_compressed(
            f, ids=np.asarray(ids), sources=sources, persons=people, B=b, W=w
        )
    source = {
        "BReceipt": bbind["sourceReceiptPin"],
        "WReceipt": G12R,
        "originalWPrefix": PREFIX,
        "retainedChatReceipt": h,
        "inputPin": coverage["inputPin"],
        "privateAlignmentPin": pin(aligned),
        "fields": list(CHOICES),
        "unknownForumWritersAsSingleComments": unknown,
        "counts": {k: stats["rows"] for k, stats in coverage["panels"].items()},
        "draws": 2000,
    }
    write(out / "input.json", source)
    builds = []
    for tag, fn in (("a", table), ("b", independent)):
        result = {}
        for k in ("envent", "go", "all"):
            mask = np.ones(len(ids), bool) if k == "all" else sources == k
            part = {
                field: fn(b[mask, j], w[mask, j], people[mask], levels, check)
                for j, (field, levels) in enumerate(CHOICES.items())
            }
            rise = list(CHOICES).index("standing")
            earned = list(CHOICES).index("earned")
            both = (
                mask
                & (b[:, rise] == CHOICES["standing"].index("rose"))
                & (w[:, rise] == CHOICES["standing"].index("rose"))
            )
            part["earnedAmongJointRises"] = fn(
                b[both, earned],
                w[both, earned],
                people[both],
                CHOICES["earned"][:2],
                check,
            )
            result[k] = part
        write(out / f"build-{tag}.json", result)
        builds.append(result)
    return source, builds
