"""Self-relative, delayed floor and verbal-uptake comparisons on meeting components."""

import re
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from math import log1p

import numpy as np
import r44_meetings as meeting
import word_table_lane as lane
from r45_conversation import contrast

HOST = "B"
NEEDS = ("TP262-bouts", "TP262-deep")
PROPOSE = re.compile(meeting.PROPOSE)
YES = re.compile(meeting.YES)


def clean(turns, bouts):
    # Inclusive boundary margins for separating later non-laughter speech.
    starts = [a - 30 for a, _, _ in bouts]
    ends = [b + 30 for _, b, _ in bouts]
    return [v for v in turns if bisect_right(starts, v[1]) == bisect_left(ends, v[0])]


def measure(turns, clock, lo, hi):
    x = [
        q for q in turns[bisect_left(clock, lo) : bisect_left(clock, hi)] if q[1] <= hi
    ]
    people = {q[2] for q in x}
    total = sum(q[3] for q in x)
    if len(people) < 2 or total < 40:
        return None
    words = Counter()
    proposals = Counter()
    accepted = Counter()
    allies = defaultdict(set)
    for j, v in enumerate(x):
        who = v[2]
        words[who] += v[3]
        proposal = bool(PROPOSE.search(v[5]))
        proposals[who] += int(proposal)
        if j + 1 == len(x):
            continue
        u = x[j + 1]
        if u[2] != who and 0 <= u[0] - v[1] <= 10 and YES.fullmatch(u[5]):
            allies[who].add(u[2])
            accepted[who] += int(proposal)

    def get(s):
        return (
            words[s] / total,
            accepted[s] / proposals[s] if proposals[s] else None,
            len(allies[s]) / max(1, len(people - {s})),
        )

    return total, get


def collect(table, bouts, check):
    groups = meeting.grouped(table)
    rows = []
    for j, (k, events) in enumerate(sorted(bouts.items())):
        if j % 5 == 0:
            check()
        assert k in table
        turns = table[k]
        if not turns:
            continue
        clk = [v[0] for v in turns]
        assert clk == sorted(clk)
        end = max(v[1] for v in turns)
        quiet = clean(turns, events)
        qclk = [v[0] for v in quiet]
        for i, (a, b, speakers) in enumerate(events):
            if a - clk[0] < 300 or b + 1200 > end:
                continue
            pre = measure(quiet, qclk, a - 300, a - 30)
            exp = measure(turns, clk, a - 30, b + 30)
            post = measure(quiet, qclk, b + 300, b + 1200)
            if not (pre and exp and post):
                continue
            placebo = (
                measure(quiet, qclk, a - 1500, a - 600) if a - 1500 >= clk[0] else None
            )
            for who in speakers:
                rows.append(
                    [
                        groups[k],
                        k,
                        i,
                        who,
                        int(len(speakers) == 1),
                        log1p(pre[0]),
                        log1p(exp[0]),
                        log1p(a),
                        pre[1](who),
                        exp[1](who),
                        post[1](who),
                        placebo[1](who) if placebo else None,
                    ]
                )
    return rows


def summarize(tag, rows, placebo=False):
    answers = {}
    for field, j in [("share", 0), ("uptake", 1), ("alignment", 2), ("oneSided", 0)]:
        examples = []
        for (
            group,
            k,
            num,
            who,
            single,
            base,
            count,
            age,
            pre,
            during,
            after,
            earlier,
        ) in rows:
            if single and field != "oneSided":
                continue
            target = earlier if placebo else after
            if target is None or None in (target[j], pre[j], during[j]):
                continue
            x = [group, target[j], pre[j], base, count, age, during[j]]
            if field == "oneSided":
                x.append(single)
            examples.append((x, k, num, who, single))

        def sufficient(arm):
            return len({q[0][0] for q in arm}) >= 11 and len({q[3] for q in arm}) >= 11

        if not sufficient(examples) or (
            field == "oneSided"
            and not all(sufficient([q for q in examples if q[-1] == s]) for s in [0, 1])
        ):
            answers[field] = {
                "eligible": False,
                "reason": "insufficient disjoint support",
            }
            continue
        if min(np.std([q[0][z] for q in examples]) for z in (1, -1)) < 1e-8:
            answers[field] = {"eligible": False, "reason": "no measured variation"}
            continue
        # Use the same component split and draw seed in the later placebo analysis.
        result = contrast(
            [q[0] for q in examples], "TP262:carry:" + tag + ":" + field, binary=False
        )
        if result["eligible"]:
            result.update(
                speakers=len({q[3] for q in examples}),
                meetings=len({q[1] for q in examples}),
                bouts=len({(q[1], q[2]) for q in examples}),
            )
        answers[field] = result
    return answers


def fixture():
    x = [
        [float(t), float(t + 1), s, 20, 1.0, msg, 0]
        for t, s, msg in [
            (3, "a", "we should do that"),
            (5, "b", "yeah"),
            (40, "d", "yes"),
            (100, "c", "yes"),
        ]
    ]
    assert clean(x, [(36, 37, ["d"])]) == [x[0], x[3]]
    m = measure(x, [q[0] for q in x], 1, 20)
    assert m[0] == 40 and m[1]("a") == (0.5, 1.0, 1.0) and m[1]("b") == (0.5, None, 0.0)
    assert measure(x, [q[0] for q in x], 1, 5.5) is None
    assert not summarize("no", [])["share"]["eligible"]


def run(w, root, check):
    fixture()
    assert lane.read(root / "results/TP262-deep.json")["result"]["pooled"]["carry"][
        "qualified"
    ]
    p = root / "262-bouts.json"
    meta = lane.read(root / "results/TP262-bouts.json")["result"]
    assert lane.pin(p) == meta["pin"]
    old = root.parents[1] / "r44/dec22a"
    assert (
        lane.pin(old / "results/TP246-bind.json")
        == lane.read(root / "results/TP261-bind.json")["result"]["meetingPin"]
    )
    panels = meeting.load(old)
    events = lane.read(p)
    measures = {}
    private = {}
    for k in ("ami", "icsi"):
        check()
        if meta["coverage"][k]["components"] < 11 or not meta["coverage"][k]["floor"]:
            measures[k] = {
                "eligible": False,
                "reason": "insufficient independent clusters",
            }
            continue
        rows = collect(panels[k], events[k]["data"], check)
        private[k] = rows
        m = summarize(k, rows)
        measures[k] = {"eligible": any(r["eligible"] for r in m.values()), "results": m}
    dest = root / "262-windows.json"
    assert not dest.exists()
    lane.write(dest, private)
    return {
        "eligible": any(z["eligible"] for z in measures.values()),
        "arms": measures,
        "privatePin": lane.pin(dest),
        "draws": 2000,
    }
