"""Reconstruct the registered Round 42 reader rosters from their original sources."""

import gzip
import hashlib
import json
import os
import zipfile
from collections import Counter, defaultdict

import word_table_lane as lane
from rapid_gpu import require_pin
from w39_leg40_gpu import hash_ids
from w39_rosters import copied, staged, stories
from w39_source import COSO, WAVES
from w39_week41_gpu import filler_rows, talk_reader_key


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def sample(rows, source):
    prefix = "R42:agree:" + source + ":"
    by = defaultdict(list)
    for r in rows:
        by[r["writer"]].append(r)
    if len(by) < 300:
        raise ValueError("Fewer than 300 source writers: " + source)
    writers = sorted(by, key=lambda w: (digest(prefix + w), w))[:300]
    return [
        r
        for w in writers
        for r in sorted(by[w], key=lambda r: (digest(prefix + r["id"]), r["id"]))[:20]
    ]


def transferred(week, name):
    root = week / "week42/inputs"
    meta = lane.read(root / (name + ".json"))
    path = root / (name + ".jsonl.gz")
    require_pin(path, meta["sha256"])
    fields = {"id", "text"} if name in ("stories", "sentences-missing") else {"id"}
    with gzip.open(path, "rt", encoding="utf8") as stream:
        rows = list(map(json.loads, stream))
    ids = [r["id"] for r in rows]
    if (
        any(set(r) != fields for r in rows)
        or len(set(ids)) != len(ids)
        or len(ids) != meta["rows"]
        or hash_ids(ids) != meta["orderPin"]
    ):
        raise ValueError("Private transfer binding differs: " + name)
    return rows


def save_roster(week, name, rows):
    root = week / "week42/rosters"
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    dest = root / (name + ".jsonl.gz")
    ids = [r["id"] for r in rows]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate private roster key")
    if not dest.exists():
        temp = dest.with_suffix(".partial")
        with (
            temp.open("wb") as raw,
            gzip.GzipFile(fileobj=raw, mode="wb", filename="", mtime=0) as stream,
        ):
            for key in ids:
                stream.write((json.dumps({"id": key}) + "\n").encode())
        os.replace(temp, dest)
    with gzip.open(dest, "rt", encoding="utf8") as stream:
        if list(map(json.loads, stream)) != [{"id": x} for x in ids]:
            raise ValueError("Existing roster differs: " + name)
    lane.write(
        root / (name + ".json"),
        {
            "rows": len(ids),
            "sha256": lane.pin(dest),
            "scope": "T3",
            "orderPin": hash_ids(ids),
        },
    )


def forum(week, check):
    from w39_leg40_awards import source_table

    _, direct, _, _, _, unknown, _, _ = source_table(week, check, "TP127-prior")
    group = sorted(
        (ts, key, who, text)
        for items in direct.values()
        for ts, key, who, _, text in items
        if who not in unknown
        and isinstance(text, str)
        and text.strip().lower() not in ("", "[removed]", "[deleted]")
    )
    people = Counter(who for _, _, who, _ in group)
    rows = [
        {"id": digest("Q64:41:" + key), "text": text, "writer": who}
        for _, key, who, text in group
        if people[who] >= 5
    ]
    if len(rows) != 26282 or len({r["writer"] for r in rows}) != 1854:
        raise ValueError("TP141 forum roster mismatch")
    save_roster(week, "forum", rows)
    return rows


def talk(week, check):
    from day_archive_jobs import AREA, FILES, WIKI, opaque
    from w39_standing_inputs import Q33_RECEIPT
    from w39_talk_order import SALT_PIN

    orig = week.parent / "day-20261128/archive-b/jobs/Q33/receipt.json"
    require_pin(orig, Q33_RECEIPT)
    salt = week.parent / "day-20261128/archive/Q33-private-salt"
    require_pin(salt, SALT_PIN)
    secret = salt.read_bytes()
    archive = AREA / WIKI
    require_pin(archive, FILES[WIKI])
    by = defaultdict(list)
    flags = defaultdict(set)
    with zipfile.ZipFile(archive) as z, z.open("wiki-corpus/utterances.jsonl") as f:
        for i, r in enumerate(map(json.loads, f)):
            if i % 4096 == 0:
                check()
            person = opaque(secret, "speaker", r["user"])
            source_id = opaque(secret, "message", r["id"])
            row = {
                "id": talk_reader_key(r["id"]),
                "source_id": source_id,
                "text": r["text"],
                "writer": person,
            }
            by[person].append(row)
            flag = r["meta"]["is-admin"]
            if type(flag) is not bool:
                raise ValueError("Invalid talk-page admin flag")
            flags[person].add(flag)
    groups = {k: v for k, v in by.items() if len(v) >= 20 and len(flags[k]) == 1}
    if len(groups) != 2948 or sum(map(len, groups.values())) != 190368:
        raise ValueError("TP141 talk-page roster mismatch")
    prefix = "R42:talk20:"
    first, rest, overlap = [], [], []
    sampled = set(sorted(groups, key=lambda k: digest("R42:agree:talk:" + k))[:300])
    for person, rows in sorted(groups.items()):
        ordered = sorted(
            rows, key=lambda r: (digest(prefix + r["source_id"]), r["source_id"])
        )
        first.extend(ordered[:20])
        rest.extend(ordered[20:])
        if person in sampled:
            overlap.extend(ordered[:20])
    save_roster(week, "talk-sample", overlap)
    save_roster(week, "talk-full", first + rest)
    return first, rest


def all_turns(week):
    base = week / "leg40/inputs"
    manifest = lane.read(base / "q62-turns.json")
    path = base / "q62-turns.jsonl.gz"
    require_pin(path, manifest["sha256"])
    with gzip.open(path, "rt", encoding="utf8") as data:
        rows = [
            {
                "id": digest(f"R41:turn:{i}"),
                "writer": str(2 * int(dialogue) + int(role)),
                "text": text,
            }
            for i, (dialogue, role, text) in enumerate(map(json.loads, data))
        ]
    if len(rows) != 11919 or len({r["writer"] for r in rows}) != 2060:
        raise ValueError("Incomplete original negotiation roster")
    return rows


def sentence_sample(rows, count=3000):
    ids = [row["id"] for row in rows]
    if len(set(ids)) != len(ids) or not 0 < count <= len(ids):
        raise ValueError("Repeated sentence ID or incomplete sentence roster")
    return sorted(rows, key=lambda row: (digest("R42:agree:sentences:" + row["id"]), row["id"]))[:count]


def blog_order(rows):
    """Reconstruct the original agreement-first order, before the HS priority pass."""
    first = sample(rows, "blogs")
    if len({r["writer"] for r in first}) != 300:
        raise ValueError("Blog agreement sample lacks 300 distinct authors")
    selected = {r["id"] for r in first}
    return first, first + [r for r in rows if r["id"] not in selected]


def prioritize_blogs(rows, roster, saved):
    """Keep the durable prefix, then stably partition the remaining IDs under HS."""
    if [x["id"] for x in rows[:len(saved)]] != saved:
        raise ValueError("Q85 prefix is not the original ordered sample")
    rest = rows[len(saved):]
    return rows[:len(saved)] + sorted(rest, key=lambda row: row["id"] not in roster)


def hs_blogs(week, rows):
    from w39_week41_atlas import Q57

    q = week / "jobs/Q57"
    require_pin(q / "done.json", Q57)
    require_pin(q / "opening-keys.json", lane.read(q / "done.json")["orderPin"])
    roster = {key for key, _ in lane.read(q / "opening-keys.json")}
    priority = [r for r in rows if r["id"] in roster]
    if len(roster) != 138833 or len({r["writer"] for r in priority}) != 852:
        raise ValueError("Q57 second roster differs")
    save_roster(week, "blogs-852", priority)
    original = week / "jobs/Q85"
    src = original / "B-features/rows.jsonl"
    if not src.exists():
        return prioritize_blogs(rows, roster, [])
    require_pin(src, "5d992c77003167c4ae0f3c76b757a3e5f98121ba210e3498b9d0873d8178cf47")
    require_pin(original / "input-binding.json", "fae8c309c76ef1218c8acdebc97f40fe6472e7aa21d7c785471e2a20c9d77ea3")
    proof = lane.read(original / "input-binding.json")
    if (proof["orderPin"] != hash_ids(r["id"] for r in rows)
            or proof["textPin"] != hash_ids(digest(r["text"]) for r in rows)):
        raise ValueError("Original Q85 source binding differs")
    saved = [json.loads(line)["id"] for line in src.read_bytes().splitlines()]
    return prioritize_blogs(rows, roster, saved)


def q85_prefix(week, out, binding, *, initialize=False):
    """Keep the first worker's bytes and binding, allowing only the remaining order to change."""
    original = week / "jobs/Q85/B-features"
    if out != original.parent / "hs/B-features":
        raise ValueError("Unexpected Q85 continuation path")
    protocol = original / "protocol.json"
    src = original / "rows.jsonl"
    require_pin(protocol, "fbb438dcac163f028d0ded85e5717c0e29ca84f80519a567514895b3ddae5e4e")
    require_pin(src, "5d992c77003167c4ae0f3c76b757a3e5f98121ba210e3498b9d0873d8178cf47")
    old = lane.read(protocol)
    if old["inputPin"] != lane.read(original.parent / "input-binding.json")["orderPin"] or dict(
        old, inputPin=binding["inputPin"]
    ) != binding:
        raise ValueError("Q85 instrument changed across handoff")
    data = src.read_bytes()
    proof = {"rows": len(data.splitlines()), "rowsPin": lane.pin(src), "protocolPin": lane.pin(protocol),
             "block": 73, "newProtocolPin": lane.pin(out / "protocol.json")}
    dest, path = out / "rows.jsonl", out / "carry.json"
    if initialize and not dest.exists():
        lane.write(path, proof)
        tmp = dest.with_suffix(".partial")
        tmp.write_bytes(data)
        os.replace(tmp, dest)
    with dest.open("rb") as stream:
        if stream.read(len(data)) != data or lane.read(path) != proof:
            raise ValueError("Q85 carried answers changed")
    return proof


def blog_panel(week, job, check):
    from w39_leg40_gpu import Q45_PIN

    folder = week / ("jobs/Q57" if job == "Q85" else "leg40/inputs")
    meta = lane.read(folder / "filler-order.json")
    path = folder / "filler-order.json.gz"
    require_pin(path, meta["pin"])
    with gzip.open(path, "rt", encoding="utf8") as stream:
        ids = json.load(stream)
    if (meta["source"] != Q45_PIN or len(ids) != 304346 or len(set(ids)) != len(ids)
            or hash_ids(ids) != "e2f334d6730b07d74eb9f83167cdbcecb784daf6d7089a1865eaaa8452c88da9"):
        raise ValueError("G35 opening order differs")
    check()
    if job == "G60":
        from w39_local_blog_need import opening_texts

        rows = opening_texts(week, ids, check)
    else:
        import rapid_q24b as old

        old.check = check
        authors, texts = old.load_inputs()
        lookup = {key: (str(i), h) for i, author in enumerate(authors) for key, h in author}
        rows = [{"id": key, "writer": lookup[key][0], "text": texts[lookup[key][1]]} for key in ids]
    if hash_ids(digest(r["text"]) for r in rows) != "bf23c0664aad68ef717a5cf8c6b700d068de0c3516269663df5f666b628d7cf3":
        raise ValueError("Blog openings differ from the G35 text binding")
    if job == "Q85":
        first, rows = blog_order(rows)
        save_roster(week, "agree-blogs", first)
        rows = hs_blogs(week, rows)
    return rows, len(ids)


def job_rows(week, job, check):
    if job in ("Q85", "G60"):
        return blog_panel(week, job, check)
    if job == "G49":
        return transferred(week, "stories"), 2779
    if job == "G57":
        by = {r["id"]: r for r in copied(week, "Q30-change")}
        extra = transferred(week, "sentences-missing")
        if set(by).intersection(r["id"] for r in extra):
            raise ValueError("Sentence return overlaps previously held text")
        by.update((r["id"], r) for r in extra)
        order = transferred(week, "sentences-order")
        if set(by) != {r["id"] for r in order}:
            raise ValueError("Incomplete restored sentence order")
        return [by[r["id"]] for r in order], 49395
    if job in ("G52", "G53", "G58"):
        labels = {
            "G52": ("forum", "replies", 26282),
            "G53": ("talk-sample", "talk-pages", 6000),
            "G58": ("talk-full", "talk-pages", 190368),
        }
        name, source, count = labels[job]
        order = transferred(week, name)
        hold = {r["id"]: r for r in filler_rows(week, source, check)}
        return [hold[r["id"]] for r in order], count
    if job in ("Q80", "Q81"):
        first, rest = talk(week, check)
        return (first, 58960) if job == "Q80" else (rest, 131408)
    if job == "Q83":
        from w39_week42_gpu import appraisal_inputs

        rows = []
        for original in ("G54", "G55", "G56"):
            check()
            rows.extend(appraisal_inputs(week, original, check))
        _, sentences, _, _ = stories(week)
        selected = sentence_sample(sentences)
        save_roster(week, "agree-sentences", selected)
        return rows + selected, 37486
    if job in ("Q79", "Q82"):
        full, _, _, _ = stories(week)
        panels = [
            ("stories", full),
            ("coso", [r for r in staged(week, COSO) if r["kind"] != "cookie"]),
            ("negotiation", all_turns(week)),
            ("forum", forum(week, check)),
        ]
        if job == "Q82":
            return [r for _, rows in panels for r in rows], 49812
        panels.append(
            (
                "waves",
                [r for r in staged(week, WAVES) if r["kind"] in ("long", "short")],
            )
        )
        selected = []
        for source, rows in panels:
            members = sample(rows, source)
            if len({r["writer"] for r in members}) != 300:
                raise ValueError("Incomplete source agreement sample: " + source)
            save_roster(week, "agree-" + source, members)
            selected.extend(members)
        return selected, len(selected)
    raise ValueError("Reader roster requires its registered dependency: " + job)
