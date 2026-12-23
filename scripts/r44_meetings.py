"""Time alignment for the AMI and ICSI projections. No cross-origin ordering."""

import hashlib
import math
import re
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import word_table_lane as lane
from r44_lock import seed

AREA = Path("/home/agent/.local/share/sounding-line-archive")
DOC = AREA / "20261221-r45/documentation"
PINS = "fac95ac0ccaefa98eb9705604143fb37f6d46528228884de9c58124731fafd4c"
NO = r"^(?:well |but |actually )?(?:no\b|not\b|never\b|i (?:disagree|don.t (?:agree|think))|that.s (?:not|wrong)|hold on\b|wait\b|but\b)"
PROPOSE = r"\b(?:let.s|we (?:should|could|need to|can|will)|why don.t we|how about|i (?:propose|suggest)|the (?:plan|decision) is|so we.re going to)\b"
YES = r"^(?:mm+ ?h?m+|uh huh|yeah|yes|okay|ok|right|sure|agreed|yep|fine|exactly)(?: (?:yeah|ok|right|okay))?$"
TOKEN = r"[a-z]+(?:'[a-z]+)?"
RULE = hashlib.sha256(repr((NO, PROPOSE, YES, TOKEN, 120)).encode()).hexdigest()


def key(x):
    return hashlib.sha256(("dec22a:" + x).encode()).hexdigest()[:24]


def attrs(e):
    return {k.split("}")[-1]: v for k, v in e.attrib.items()}


def times(d, a="starttime", b="endtime"):
    try:
        x, y = float(d[a]), float(d[b])
    except (ValueError, TypeError, KeyError):
        return None
    if math.isfinite(x + y) and 0 <= x < y:
        return x, y


def duration(q):
    total = last = 0
    for x, y in sorted(q):
        total += max(0, y - max(x, last))
        last = max(last, y)
    return total


def projection(tag, check):
    m = DOC / "SPARK_ENGINE_INPUTS.json"
    assert lane.pin(m) == PINS
    f = next(d for d in lane.read(m)["inputs"] if d["slug"] == tag + "-live-talk")
    folder = Path(f["path"])
    assert f["verified"] and lane.pin(folder / "STAGED.json") == f["marker_sha256"]
    file = next(v for v in f["manifest"]["files"] if v["path"].endswith(".zip"))
    src = folder / file["path"]
    assert lane.pin(src) == file["sha256"]
    stat = Counter()
    with zipfile.ZipFile(src) as z:
        words = {Path(q).name: q for q in z.namelist() if q.endswith(".words.xml")}
        segs = sorted(
            q for q in z.namelist() if q.endswith((".segments.xml", ".segs.xml"))
        )
        names = {}
        if tag == "ami":
            for row in ET.fromstring(z.read("speaker_keys.xml")).iter("speaker"):
                k = attrs(row)
                names[k["observation"], k["nxt_agent"]] = k["global_name"]
        meetings = defaultdict(list)
        for p, path in enumerate(segs):
            if p % 9 == 0:
                check()
            cache = {}
            meet, role = Path(path).name.split(".")[:2]
            for seg in ET.fromstring(z.read(path)).iter("segment"):
                stat["segments"] += 1
                d = attrs(seg)
                clock = (
                    times(d, "transcriber_start", "transcriber_end")
                    if tag == "ami"
                    else times(d)
                )
                if clock is None:
                    stat["badSegmentTime"] += 1
                    continue
                who = names.get((meet, role)) if tag == "ami" else d.get("participant")
                if not who:
                    stat["unmapped"] += 1
                    continue
                links = [
                    attrs(k).get("href", "")
                    for k in seg
                    if k.tag.split("}")[-1] == "child"
                ]
                tokens = []
                valid = []
                laugh = 0
                bad = not links
                for h in links:
                    name, _, ids = h.partition("#")
                    name = Path(name).name
                    ref = re.fullmatch(r"id\(([^)]*)\)(?:\.\.id\(([^)]*)\))?", ids)
                    if name not in words or not ref or not name.startswith(meet + "."):
                        bad = True
                        break
                    if name not in cache:
                        rows = list(ET.fromstring(z.read(words[name])))
                        cache[name] = (
                            {attrs(r).get("id"): j for j, r in enumerate(rows)},
                            rows,
                        )
                    idx, rows = cache[name]
                    lo, hi = ref.groups()
                    if (
                        lo not in idx
                        or (hi or lo) not in idx
                        or idx[lo] > idx[hi or lo]
                    ):
                        bad = True
                        break
                    for el in rows[idx[lo] : idx[hi or lo] + 1]:
                        typ = el.tag.split("}")[-1]
                        meta = attrs(el)
                        if (
                            typ == "vocalsound"
                            and "laugh" in str(meta.get("description", "")).lower()
                        ):
                            laugh = 1
                        if typ != "w":
                            continue
                        t = times(meta)
                        if t is None:
                            stat["badWordTime"] += 1
                            continue
                        text = (el.text or "").strip().lower()
                        if not re.search("[a-z]", text):
                            continue
                        tokens.append(text)
                        valid.append(t)
                if bad:
                    stat["unresolved"] += 1
                    continue
                if not tokens:
                    stat["empty"] += 1
                    continue
                a, b = clock
                text = " ".join(tokens)
                pace = len(tokens) / duration(valid)
                meetings[key(tag + ":" + meet)].append(
                    (a, b, key(tag + ":" + who), len(tokens), pace, text, laugh)
                )
                stat["words"] += len(tokens)
    out = {k: sorted(v, key=lambda r: r[:3]) for k, v in meetings.items()}
    return out, dict(
        stat, meetings=len(out), turns=sum(map(len, out.values())), pin=file["sha256"]
    )


def challenge(i, k):
    return (int(k[0] < i[1]), int(bool(re.search(NO, k[5]))))


def triples(x):
    total = max(z[1] for z in x)
    for j in range(1, len(x) - 1):
        i, k = x[j - 1 : j + 1]
        if i[2] == k[2] or i[0] >= k[0] or k[0] - i[1] > 120:
            continue
        ov, neg = challenge(i, k)
        z = x[j + 1]
        if z[2] != i[2] or z[0] <= k[0] or z[0] - k[1] > 120:
            continue
        yield (j, ov, neg, min(3, int(k[0] * 4 / total)))


def checkpoints(x):
    end = max(t[1] for t in x)
    if len({t[2] for t in x}) < 4:
        return
    # Observe a full 15 second response window before making the forecast.
    present = set()
    for j, t in enumerate(x):
        present.add(t[2])
        cut = t[1] + 15
        if cut >= 2 * end / 3:
            break
        if t[3] < 4 or not re.search(PROPOSE, t[5]):
            continue
        after = []
        for nxt in x[j + 1 :]:
            if nxt[0] > cut:
                break
            if nxt[1] <= cut:
                after.append(nxt)
        for u in sorted(present - {t[2]}):
            if all(r[3] <= 3 and re.fullmatch(YES, r[5]) for r in after if r[2] == u):
                yield j, u


def grouped(corp):
    parent = {}

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    own = {}
    for m, x in corp.items():
        parent[m] = m
        for u in {r[2] for r in x}:
            parent[find(m)] = find(own.setdefault(u, m))
    return {m: find(m) for m in corp}


def load(root):
    fn = root / "segments.json"
    assert (
        lane.pin(fn) == lane.read(root / "results/TP246-bind.json")["result"]["cache"]
    )
    return lane.read(fn)


def bind(w, root, unit, check):
    if unit == "TP246-bind":
        panels = {}
        stats = {}
        for tag in ("ami", "icsi"):
            panels[tag], stats[tag] = projection(tag, check)
            cnt = defaultdict(Counter)
            for x in panels[tag].values():
                for j, a, b, _ in triples(x):
                    cnt[x[j - 1][2]][int(a or b)] += 1
            ok = [u for u in cnt if min(cnt[u][0], cnt[u][1]) >= 3]
            stats[tag].update(
                speakers=len({s[2] for x in panels[tag].values() for s in x}),
                eligibleSpeakers=len(ok),
                triples=sum(sum(t.values()) for t in cnt.values()),
                challenged=sum(cnt[u][1] for u in ok),
                routine=sum(cnt[u][0] for u in ok),
            )
        fname = root / "segments.json"
        assert not fname.exists()
        lane.write(fname, panels)
        return {
            "sources": stats,
            "rule": RULE,
            "cache": lane.pin(fname),
            "eligible": sum(x["eligibleSpeakers"] for x in stats.values()) >= 80,
        }
    panels = load(root)
    if unit == "TP249-smorgasbord-bind":
        from r44_text import mixture

        out = mixture(w, root, check)
        for tag, corp in panels.items():
            durations = [max(t[1] for t in x) for x in corp.values()]
            out[tag] = {
                "meetings": len(corp),
                "minutes": sum(durations) / 60,
                "inRange": sum(2700 <= d <= 5400 for d in durations),
                "windows": sum(
                    len({int(t[0] // 30) for t in x}) for x in corp.values()
                ),
                "groups": len(set(grouped(corp).values())),
            }
        return out
    sizes = {}
    folds = {}
    loads = [0] * 5
    for tag, corp in panels.items():
        counts = {m: len(list(checkpoints(x))) for m, x in corp.items()}
        groups = grouped(corp)
        by = Counter()
        for m, n in counts.items():
            by[groups[m]] += n
        for g in sorted(by, key=lambda g: (-by[g], seed("TP250" + g))):
            f = min(range(5), key=loads.__getitem__)
            loads[f] += by[g]
            folds[g] = f
        sizes[tag] = {
            "meetings": len(corp),
            "fourPlus": sum(len({r[2] for r in x}) >= 4 for x in corp.values()),
            "withCases": sum(n > 0 for n in counts.values()),
            "cases": sum(counts.values()),
            "components": len(by),
            "heldFolds": len({folds[groups[m]] for m, n in counts.items() if n}),
        }
    lane.write(root / "meeting-folds.json", folds)
    return {
        "sources": sizes,
        "folds": sum(n > 0 for n in loads),
        "eligible": min(loads) > 0
        and min(v["withCases"] for v in sizes.values()) >= 11,
        "foldPin": lane.pin(root / "meeting-folds.json"),
        "rule": RULE,
    }


def fixture():
    a = (0, 2, "X", 4, 2, "we should do this", 0)
    b = (1, 4, "Y", 3, 1, "yes", 0)
    assert challenge(a, b) == (1, 0)
    assert list(triples([a, b, (5, 6, *a[2:])])) == [(1, 1, 0, 0)]
    assert duration([(0, 2), (1, 3)]) == 3
    assert times({"starttime": 1, "endtime": -1}) is None
    assert len(set(grouped({"a": [a], "b": [b], "c": [a, b]}).values())) == 1
