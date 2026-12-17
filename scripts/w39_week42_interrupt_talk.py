"""Amendment II. In-place aggregate queries against the existing TP79 and TP108 holdings."""
import hashlib
import json
import time
import zipfile
from pathlib import Path


def counts(parent, person, conv, blank, held, flags, covered, tags):
    """The incoming message is the child in TP79's answers design."""
    import numpy as np

    child = np.flatnonzero((parent >= 0) & held)
    before = parent[child]
    keep = ((conv[child] == conv[before]) & (person[child] != person[before])
            & ~blank[child] & ~blank[before])
    child, before = child[keep], before[keep]
    grand = parent[before]
    back = (grand >= 0) & (person[child] == person[grand.clip(min=0)])
    answered = np.zeros(len(parent), dtype=bool)
    answered[before[back]] = True
    cell = 2 * flags[child].astype(int) + flags[before].astype(int)
    return dict(edges=len(child), appraisals=int(covered[child].sum()), tags=int(tags[child].sum()),
                senderByAddressee=np.bincount(cell, minlength=4).reshape(2, 2).tolist(),
                answers=int(assigned := answered[child].sum()),
                answerShare=float(assigned / len(child)) if len(child) else None)


def talk(w, check):
    import numpy as np
    import word_table_lane as lane
    from day_archive_jobs import AREA, FILES, WIKI, opaque
    from rapid_gpu import require_pin
    from w39_standing_inputs import Q33_RECEIPT
    from w39_talk_order import SALT_PIN
    from w39_week41_gpu import talk_reader_key
    from w39_week42_lead import answer_panel
    from w39_leg40_gpu import hash_ids

    source = AREA / WIKI
    require_pin(source, FILES[WIKI])
    day = w.parent / "day-20261128"
    salt = day / "archive/Q33-private-salt"
    require_pin(salt, SALT_PIN)
    secret = salt.read_bytes()
    old = day / "archive-b/jobs/Q33"
    require_pin(old / "receipt.json", Q33_RECEIPT)
    frozen = lane.read(old / "receipt.json")
    q61 = w / "jobs/Q61"
    tags = lane.read(q61 / "done.json")
    if tags["sourceReceiptPin"] != Q33_RECEIPT or not tags["originalTagsReproduced"]:
        raise ValueError("Need vectors lost their original tag verification")
    early, ep = answer_panel(w, "Q80", 58960)
    rest, rp = answer_panel(w, "Q81", 131408)
    ratings = early | rest
    roster = w / "week42/rosters/talk-full.json"
    if len(ratings) != 190368 or hash_ids(ratings) != lane.read(roster)["orderPin"]:
        raise ValueError("Appraisal roster changed")
    ids, prev, rooms, people, blank, flags, covered, tagged = [], [], [], [], [], [], [], []
    times = 0
    hits = 0
    with zipfile.ZipFile(source) as z, z.open("wiki-corpus/utterances.jsonl") as lines:
        for file, digest in sorted(tags["batches"].items()):
            if len(ids) % 2000 == 0:
                check()
            if file != f"from-{len(ids):06d}.npz":
                raise ValueError("Non-contiguous saved panel")
            part, base = q61 / "batches" / file, old / "frozen" / file
            require_pin(part, digest)
            require_pin(base, frozen["artifacts"]["frozen/" + file])
            with np.load(part, allow_pickle=False) as new, np.load(base, allow_pickle=False) as ref:
                keys = ref["id"].tolist()
                if keys != new["id"].tolist() or ref["tags"].shape != (len(keys), 19):
                    raise ValueError("Unmatched tag batch")
                tagged.extend(np.isfinite(ref["tags"]).all(axis=1))
                prev.extend(ref["reply"].tolist())
                rooms.extend(ref["conversation"].tolist())
                people.extend(ref["speaker"].tolist())
                flags.extend(ref["admin"].tolist())
                blank.extend(ref["blank"].tolist())
            for key in keys:
                row = json.loads(next(lines))
                if opaque(secret, "message", row["id"]) != key:
                    raise ValueError("Incoming message order changed")
                ids.append(key)
                reader = talk_reader_key(row["id"])
                hits += reader in ratings
                covered.append(reader in ratings and all(x is not None for x in ratings[reader]))
                times += row.get("timestamp") not in (None, "")
        if next(lines, None) is not None or hits != len(ratings) or len(set(ids)) != 391294:
            raise ValueError("Incomplete message binding")
    index = {key: i for i, key in enumerate(ids)}
    parent = np.asarray([index[x] if x else -1 for x in prev])
    ordered = sorted(set(rooms), key=lambda k: hashlib.sha256(("TP79:23:" + k).encode()).digest())
    if len(ordered) != 125292:
        raise ValueError("Unexpected conversation count")
    evaluation = set(ordered[len(ordered)//2:])
    result = counts(parent, np.asarray(people), np.asarray(rooms), np.asarray(blank, bool),
                    np.array([key in evaluation for key in rooms]), np.asarray(flags, bool),
                    np.asarray(covered), np.asarray(tagged))
    if result["edges"] != 90905:
        raise ValueError("TP79 edge count differs")
    return dict(result, messages=len(ids), withTimestamp=times, timeField="timestamp" if times else None,
                pins=dict(archive=FILES[WIKI], Q33=Q33_RECEIPT, Q61=lane.pin(q61 / "done.json"),
                          Q80=ep, Q81=rp, roster=lane.pin(roster)))


def event_census(w):
    import numpy as np
    import word_table_lane as lane
    from rapid_gpu import require_pin
    from w39_event import RATINGS
    from w39_week42_r44_bind import EVENTS

    source = w / "copies/events.npz"
    require_pin(source, EVENTS)
    with np.load(source, allow_pickle=False) as z:
        y, writers, names = z["Y"], z["writer"], z["emotion"]
    if y.shape != (6600, 22) or not np.isfinite(y).all():
        raise ValueError("Unexpected event source")
    rows = {}
    for key in ("effort", "urgency", "attention", "not_consider", "accept_conseq"):
        col = y[:, RATINGS.index(key)]
        if not np.isin(col, range(1, 6)).all():
            raise ValueError("Unregistered levels")
        rows[key] = [int((col == n).sum()) for n in range(1, 6)]
    groups = {}
    labels = ("anger", "sadness", "fear")
    for key, label in zip(writers, names, strict=True):
        if label in labels:
            groups.setdefault(key, [0, 0, 0])[labels.index(label)] += 1
    n = np.asarray(list(groups.values()))
    return dict(events=6600, writers=int(((n > 0).sum(axis=1) >= 2).sum()),
                distinctFeelingPairs=int(sum(((n[:, i] > 0) & (n[:, j] > 0)).sum()
                                              for i, j in ((0, 1), (0, 2), (1, 2)))),
                eventPairs=int(sum(a*b + a*c + b*c for a, b, c in groups.values())),
                levels=rows, shares={k: [a/6600 for a in v] for k, v in rows.items()},
                sourcePin=EVENTS, readerSources=lane.read(w / "copies/events.json")["readerSources"])


def present(w):
    import word_table_lane as lane
    from day_archive_jobs import AREA, WIKI

    paths = [w / "copies/events.npz", w.parent / "person-teacher/cb/isear.csv",
             w.parent / "readers/data/casino/data/casino.json", AREA / WIKI]
    files = {path.name: lane.pin(path) if path.is_file() else None for path in paths}
    receipts = {}
    for key in ("Q33", "Q61", "Q62", "Q75", "G46", "Q77", "G47", "G51", "G53", "G58",
                "Q79", "Q80", "Q81", "Q82", "Q83"):
        path = w / "jobs" / key / "done.json"
        if key == "Q33":
            path = w.parent / "day-20261128/archive-b/jobs/Q33/receipt.json"
        if path.is_file():
            receipts[key] = lane.pin(path)
        elif (w / "week42/inputs/appraisals" / key).is_dir():
            fileset = sorted((w / "week42/inputs/appraisals" / key).glob("*/manifest.json"))
            if fileset:
                receipts[key] = [lane.pin(x) for x in fileset]
    return dict(files=files, tables=receipts)


def run_query(w, pin):
    """Interactive CPU-only queries on the existing snapshot, with the original admission gates."""
    import os
    import sys

    q = json.loads((w / "week42/blocks/108/spark_cpu.json").read_bytes())
    snap = Path(q["cwd"])
    sys.path[:0] = q["environment"]["PYTHONPATH"].split(":")
    os.chdir(snap)
    os.umask(0o077)
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    if os.getpriority(os.PRIO_PROCESS, 0) < 10:
        os.setpriority(os.PRIO_PROCESS, 0, 10)
    import day_topic_spark as host
    import word_table_lane as lane
    from w39_lock import END, check

    host.END = END
    if END != 1797868800 or any(lane.pin(snap/k) != v for k, v in q["code"].items()):
        raise ValueError("Original CPU snapshot changed")
    root = w / "week42/interrupt-20261216"
    root.mkdir(exist_ok=True)
    owner = lane.identity()
    with lane.lease(host.LOCK):
        check(w, root)
        host.guard(root)
        if host.available() < 14 or host.c_resident():
            raise lane.Busy("Admission")
        with lane.core.Guard(root, 0, deadline=time.monotonic()+END-time.time()) as thermal:
            last = 0

            def guard():
                nonlocal last
                check(w, root)
                host.guard(root)
                thermal.check()
                if time.monotonic()-last > 3:
                    last = time.monotonic()
                    if host.available() < 8 or host.c_resident():
                        raise lane.Busy("Memory floor")

            for unit, fn in [("TP197-bind-B", lambda: dict(present(w), events=event_census(w))),
                             ("TP199-bind", lambda: talk(w, guard))]:
                guard()
                path = root / (unit + ".json")
                if not path.exists():
                    started = time.time()
                    result = fn()
                    guard()
                    lane.write(path, dict(unit=unit, queryPin=pin, started=started,
                                          ended=time.time(), owner=owner, result=result))
                elif lane.read(path)["queryPin"] != pin:
                    raise ValueError("Preserve previous query")
    lane.write(root / ("release-" + str(owner["pid"]) + ".json"), dict(owner=owner, at=time.time()))
    return owner

