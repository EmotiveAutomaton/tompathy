"""Matched pre-bout negative control. Use the saved speaker and event windows only."""

import word_table_lane as lane
from r45_tp262_carry import summarize

HOST = "B"
NEEDS = ("TP262-carry",)


def matched(rows):
    common = []
    for row in rows:
        assert len(row) == 12
        if row[-1] is None:
            continue
        before, after = row[-1], row[-2]
        assert len(before) == len(after) == 3
        aligned = [
            [
                v if v is not None and peer is not None else None
                for v, peer in zip(a, b, strict=True)
            ]
            for a, b in ((after, before), (before, after))
        ]
        common.append([*row[:-2], *aligned])
    return common


def fixture():
    rows = [
        [0] * 10 + [[0.4, None, 0.2], [0.1, 0.3, 0.6]],
        [1] * 10 + [[0.1, 0.1, 0.1], None],
    ]
    assert matched(rows) == [[0] * 10 + [[0.4, None, 0.2], [0.1, None, 0.6]]]
    assert rows[0][-1][1] == 0.3


def run(w, root, check):
    fixture()
    parent = lane.read(root / "results/TP262-carry.json")["result"]
    p = root / "262-windows.json"
    assert lane.pin(p) == parent["privatePin"]
    answer = {}
    for corpus, rows in lane.read(p).items():
        check()
        if not parent["arms"][corpus]["eligible"]:
            continue
        data = matched(rows)
        before = summarize(corpus, data, placebo=True)
        after = summarize(corpus, data)
        paired = {}
        for field, a in after.items():
            b = before[field]
            if not (
                parent["arms"][corpus]["results"][field]["eligible"]
                and a["eligible"]
                and b["eligible"]
            ):
                continue
            assert all(
                a[k] == b[k] for k in ("n", "clusters", "speakers", "meetings", "bouts")
            )
            paired[field] = {"before": b, "after": a}
        if paired:
            answer[corpus] = paired
    return {
        "eligible": bool(answer),
        "paired": answer,
        "parentPin": parent["privatePin"],
        "draws": 2000,
    }
