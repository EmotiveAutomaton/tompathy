"""Time-only vocal events, preserving the old speech projection."""

from collections import defaultdict
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

import r44_meetings as meeting
import word_table_lane as lane

HOST = "B"
NEEDS = ("TP262-deep", "TP261-bind")


def runs(events):
    groups = []
    for a, b, who in sorted(set(events)):
        if groups and a <= groups[-1][1] + 2:
            groups[-1][1] = max(groups[-1][1], b)
            groups[-1][2].add(who)
        else:
            groups.append([a, b, {who}])
    return [(a, b, sorted(s)) for a, b, s in groups]


def event(node):
    if node.tag.split("}")[-1] != "vocalsound":
        return None
    if not any(
        "laugh" in str(node.get(a, "")).lower() for a in ("type", "description")
    ):
        return None
    return meeting.times({a: node.get(a) for a in ("starttime", "endtime")})


def fixture():
    nodes = ElementTree.fromstring(
        '<doc><vocalsound type="laugh" starttime="1" endtime="2"/><vocalsound description="laughter" starttime="4" endtime="5"/><vocalsound type="cough"/><nonvocalsound description="laugh" starttime="1" endtime="2"/></doc>'
    )
    assert [event(s) for s in nodes] == [(1.0, 2.0), (4.0, 5.0), None, None]
    assert runs([(1, 2, "a"), (4, 5, "b"), (1, 2, "a"), (7.01, 8, "a")]) == [
        (1, 5, ["a", "b"]),
        (7.01, 8, ["a"]),
    ]


def source(tag, table, check):
    manifest = meeting.DOC / "SPARK_ENGINE_INPUTS.json"
    assert lane.pin(manifest) == meeting.PINS
    info = next(
        q for q in lane.read(manifest)["inputs"] if q["slug"] == tag + "-live-talk"
    )
    folder = Path(info["path"])
    assert (
        info["verified"] and lane.pin(folder / "STAGED.json") == info["marker_sha256"]
    )
    f = next(z for z in info["manifest"]["files"] if z["path"].endswith(".zip"))
    archive = folder / f["path"]
    assert lane.pin(archive) == f["sha256"]
    speakers = defaultdict(set)
    found = defaultdict(list)
    dropped = 0
    with ZipFile(archive) as z:
        names = z.namelist()
        if tag == "ami":
            for row in ElementTree.fromstring(z.read("speaker_keys.xml")).iter(
                "speaker"
            ):
                speakers[row.get("observation"), row.get("nxt_agent")].add(
                    row.get("global_name")
                )
        else:
            for i, name in enumerate(
                sorted(n for n in names if n.endswith((".segs.xml", ".segments.xml")))
            ):
                if i % 20 == 0:
                    check()
                session, channel = Path(name).name.split(".")[:2]
                for segment in ElementTree.fromstring(z.read(name)).iter("segment"):
                    if segment.get("participant"):
                        speakers[session, channel].add(segment.get("participant"))
        for i, name in enumerate(sorted(n for n in names if n.endswith(".words.xml"))):
            if i % 10 == 0:
                check()
            session, channel = Path(name).name.split(".")[:2]
            k = meeting.key(tag + ":" + session)
            if k not in table:
                continue
            linked = speakers[session, channel]
            s = next(iter(linked)) if len(linked) == 1 else None
            who = meeting.key(tag + ":" + s) if s else None
            allowed = {x[2] for x in table[k]}
            for node in ElementTree.fromstring(z.read(name)):
                time = event(node)
                if time is None:
                    continue
                if who not in allowed:
                    dropped += 1
                    continue
                found[k].append((*time, who))
    data = {k: runs(x) for k, x in found.items()}
    ids = {v for x in found.values() for _, _, v in x}
    meta = {
        "source": f["sha256"],
        "components": len(set(meeting.grouped(table).values())),
        "floor": len(ids) >= 11,
    }
    if len(ids) >= 11:
        meta.update(
            speakers=len(ids),
            events=sum(len(set(v)) for v in found.values()),
            bouts=sum(map(len, data.values())),
            meetings=len(data),
        )
    return data, meta, dropped


def run(w, root, check):
    fixture()
    prev = root.parents[1] / "r44/dec22a"
    assert (
        lane.pin(prev / "results/TP246-bind.json")
        == lane.read(root / "results/TP261-bind.json")["result"]["meetingPin"]
    )
    sessions = meeting.load(prev)
    result = {}
    local = {}
    for tag in ("ami", "icsi"):
        x, meta, missing = source(tag, sessions[tag], check)
        result[tag] = meta
        local[tag] = {"data": x, "unlinked": missing}
    p = root / "262-bouts.json"
    assert not p.exists()
    lane.write(p, local)
    return {
        "eligible": any(a["floor"] and a["components"] >= 11 for a in result.values()),
        "coverage": result,
        "pin": lane.pin(p),
    }
