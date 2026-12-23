"""Blind text bindings. Gate on coverage before reading either follow-up scores or votes."""

import csv
import hashlib
import json
import re
import zipfile
from bisect import bisect_right
from collections import defaultdict
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r44_meetings import AREA

TALK = "645f8ae7910de89c12af596cdbaa0292598aec662e3e0dbd513ec7b8109424ff"
PAIR = "af3a71dff6bfd41bbb1c54b9b0917f0f0c9de94e1217eab597c6bb0b2e90ded6"
SIDE = "8854fc33d3554809427b54aae0f0cd1dfb729e3cc37d5c2d5e1eda52aec14a47"
CHANGE = r"\b(?:i(?:'ve| have| just)? |we(?:'ve| have| just)? )(?:reverted|restored|fixed|changed|removed|undid|reversed|corrected|updated|withdrawn|retracted)|\b(?:reverted|restored|fixed|updated the|changed it to|removed the|good catch,? done|fair point,? i.ll|i(?: will|'ll| shall) (?:not |never )?(?:do (?:it|that) again|revert|undo|change|restore|remove|fix|edit|correct|update|stop|avoid|use|check|ask|add|discuss))\b"
HOLLOW = r"\b(?:sorry|apolog(?:ise|ize|ies|y)|i understand|understand your frustration|hear you|no offen[cs]e|appreciate your|sympathi[zs]e|my mistake|my bad|i regret)\b"
JUDGE = r"\b(?:blame|immoral|unethical|evil|wicked|vile|shame(?:ful)?|disgrace(?:ful)?|corrupt|indecent|dishonest|liar|hypocrite|in bad faith|bad faith|unfair|disgusting|decent people|you ought|you should be|disrespectful|morally|selfish|unacceptable|outrageous|outrage|punish|shame on you)\b"
QUOTE = r"(?ims)<blockquote\b[^>]*>.*?</blockquote>|\{\{(?:quote|cquote|talk quote)\|.*?\}\}|^\s*[>|].*?$"
TITLE = r"\b(?:would you (?:prefer|rather)|do you (?:prefer|want)|choose (?:either|between)|either|if (?:your|you)|option (?:a|1)|path (?:a|1)|route (?:a|1)|two (?:paths|options|approaches|routes))\b.+?\b(?:or|vs|versus|otherwise|whereas|option (?:b|2)|path (?:b|2)|route (?:b|2)|if (?:your|you))\b"
PLAN = r"(?im)^[ \t>*#_-]*(?:(?:plan|option|path|approach|route|solution|method|choice|strategy|alternative)\s+[abc123]\b|[abc123][.):]\s|if you (?:prefer|want|need|choose))"


def clean(t):
    return re.sub(QUOTE, " ", t).strip().lower().replace("’", "'")


def label(t):
    x = clean(t)
    r, m, h = [bool(re.search(p, x)) for p in (CHANGE, JUDGE, HOLLOW)]
    if r:
        return "X" if m else "R"
    if m:
        return "M" if not h else "X"
    if h:
        return "H"
    return (
        "N"
        if re.search(
            r"\b(?:see|source|article|page|link|per|reference|section|policy|according|cite|edit|version)\b",
            x,
        )
        else "X"
    )


def form(t, f, b, n):
    if f == 0 and b == 1:
        return 0
    if f != 1:
        return -1
    sent = re.split(r"(?<=[.?!])(?:\s|$)|\n", t.strip().lower(), 1)[0]
    parts = re.split(PLAN, t.strip()[len(sent) :])
    if (
        len(parts) == 3
        and len(sent) <= n
        and re.search(TITLE, sent)
        and all(len(x.split()) >= 15 for x in parts[1:])
    ):
        return 3
    ct = len(re.findall(PLAN, t))
    if ct >= 3:
        return 2
    return 1 if ct < 2 and not re.search(TITLE, sent) else -1


def ordered(root):
    old = root.parent.parent / "r43/dec21a"
    assert lane.pin(old / "talk.npz") == TALK and lane.pin(old / "tp236.npz") == PAIR
    a = np.load(old / "talk.npz")
    q = np.load(old / "tp236.npz")
    v = np.fmax(q["early"], q["new"])
    assert np.isfinite(v).sum() == 90862 and np.isfinite(v[a["e"]]).sum() == 90862
    return a, v


def read_text(ix, check):
    from day_archive_jobs import AREA, FILES, WIKI

    f = AREA / WIKI
    assert lane.pin(f) == FILES[WIKI]
    out = {}
    with zipfile.ZipFile(f) as z, z.open("wiki-corpus/utterances.jsonl") as src:
        for i, line in enumerate(src):
            if i % 10000 == 0:
                check()
            if i in ix:
                out[i] = json.loads(line)["text"] or ""
    assert len(out) == len(ix) and i == 391293
    return out


def repair(root, check):
    a, v = ordered(root)
    p, t, u, rage = a["p"], a["t"], a["u"], a["ten"][:, 5]
    groups = defaultdict(list)
    for i in np.argsort(t, kind="stable"):
        groups[u[i]].append(i)
    top = {k: np.quantile(rage[ix], 0.8) for k, ix in groups.items()}
    frame = []
    for k in np.flatnonzero(np.isfinite(v)):
        i = p[k]
        h = groups[u[i]]
        if i < 0 or t[i] >= t[k] or rage[i] < top[u[i]]:
            continue
        b = bisect_right(h, t[k], key=t.__getitem__)
        if (
            b >= len(h)
            or t[h[b]] - t[k] > 604800
            or (b + 1 < len(h) and t[h[b + 1]] == t[h[b]])
        ):
            continue
        frame.append((i, k, h[b], int(p[i] >= 0 and u[p[i]] == u[k])))
    i, k, j, s = np.asarray(frame).T
    texts = read_text(set(k) | set(j), check)
    cls = np.array([label(texts[o]) for o in k])
    valid = np.array(
        [not re.search(QUOTE, texts[o]) and bool(texts[o].strip()) for o in j]
    )
    counts = {}
    for c in "RHMN":
        keep = valid & (cls == c)
        people = len(set(u[i[keep]]))
        counts[c] = [int(keep.sum()), people] if people >= 11 else None
    dest = root / "repair.npz"
    with dest.open("xb") as f:
        np.savez(
            f,
            i=i,
            k=k,
            j=j,
            person=u[i],
            same=s,
            group=cls,
            valid=valid,
            initial=rage[i],
            pleasant=v[k],
            length=np.array([len(clean(texts[o]).split()) for o in k]),
            lag=t[j] - t[k],
        )
    cm = AREA / "20261203-r40/winning-args-corpus"
    return {
        "rule": lane.pin(Path(__file__)),
        "source": [TALK, PAIR],
        "cache": lane.pin(dest),
        "edges": 90862,
        "raw": len(i),
        "withoutQuotes": int(valid.sum()),
        "counts": counts,
        "eligible": all(
            counts[c] and counts[c][0] >= 150 and counts[c][1] >= 80 for c in "RH"
        ),
        "cmv": (cm / "utterances.jsonl").is_file(),
    }


def ballot(w, root, check):
    from r43_ballot import first
    from w39_dec19c_policy import DRAWS, ORDERS

    old = w.parent / "r43/dec21a"
    side = old / "TP239-side.npz"
    assert lane.pin(side) == SIDE
    a = np.load(side)
    ids = a["ids"]
    fin = a["f"].reshape(-1, 2)
    back = np.vstack([first(w, old, ids), a["second"]])
    context = np.zeros((40000, 2, 2))
    forms = np.zeros((2, 40000, 2), int)
    for d, p in enumerate(DRAWS):
        src = w / p / "blind.jsonl"
        spec = lane.read(w / p / "source.json")
        assert lane.pin(src) == spec["payloadPin"]
        order = []
        with src.open("rb") as f:
            for l, line in enumerate(f):
                if l % 1000 == 0:
                    check()
                i = d * 20000 + l
                rec = json.loads(line)
                assert ids[i] == rec["id"]
                order.append(rec["id"])
                for b, key in enumerate("ab"):
                    t = rec[key] or ""
                    context[i, b] = [
                        np.log1p(len(t)),
                        len(re.findall(r"(?m)^\s*(?:[-*#]|\d+[.)])", t)),
                    ]
                    for tix, n in enumerate((240, 360)):
                        forms[tix, i, b] = form(t, fin[i, b], back[i, b], n)
        assert (
            hashlib.sha256("\n".join(order).encode()).hexdigest()
            == ORDERS[d]
            == spec["orderPin"]
        )
    sizes = [[int(((g == 3).sum(1) == 1).sum()) for g in np.split(x, 2)] for x in forms]
    z = int(min(sizes[0]) < 200)
    dest = root / "forms.npz"
    with dest.open("xb") as f:
        np.savez(f, fin=fin, learn=a["learn"], context=context, forms=forms[z])
    return {
        "eligible": min(sizes[z]) >= 200,
        "cache": lane.pin(dest),
        "draws": [20000, 20000],
        "source": SIDE,
        "rule": lane.pin(Path(__file__)),
        "prefix": [240, 360][z],
        "support": [x if min(x) >= 11 else "sparse" for x in sizes[: z + 1]],
        "hh": (AREA / "20261205-r41/anthropic-hh-rlhf").exists(),
        "votesOpened": False,
    }


def mixture(w, root, check):
    worry = (
        AREA
        / "20261129-r39/real-world-worry-waves/raw/real_world_worry_waves_dataset.csv"
    )
    a, _ = ordered(root)
    t, u = a["t"], a["u"]
    ix = np.lexsort((t, u))
    near = (np.diff(u[ix]) == 0) & (np.diff(t[ix]) < 900) & (np.diff(t[ix]) > 0)
    out = {"rapidPairs": int(near.sum()), "writers": len(set(u[ix[1:][near]]))}
    if worry.is_file():
        with worry.open("r", encoding="utf-8-sig", newline="") as f:
            rows = csv.DictReader(f)
            fields = [
                x + "_wave1"
                for x in ["anxiety", "worry", "fear", "anger", "sadness", "text_long"]
            ]
            out.update(
                worryPin=lane.pin(worry),
                fields=[x for x in fields if x in rows.fieldnames],
                complete=sum(all(row.get(k) for k in fields) for row in rows),
            )
    return out


def bind(w, root, unit, check):
    assert [
        label(x)
        for x in [
            "sorry",
            "i reverted",
            "i reverted, liar",
            "> fixed\nsorry",
            "immoral",
            "see page",
        ]
    ] == list("HRXHMN")
    assert (
        form(
            "Would you prefer X or Y?\nOption A: "
            + "go " * 20
            + "\nOption B: "
            + "run " * 20,
            1,
            0,
            240,
        )
        == 3
    )
    return repair(root, check) if unit == "TP247-bind" else ballot(w, root, check)
