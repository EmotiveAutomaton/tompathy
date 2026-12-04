"""Source-bound inputs. All text and row-level outputs stay on private lanes."""

import gzip
import json
import os

import rapid_gpu as gpu
import word_table_lane as lane
from w39_source import COSO, WAVES

Q30_PIN = "50ee468762c6507745ef66e0a99808ad832775f01078096ef88d9a0f8da0f4e1"
Q36_ORDER = "f8e852270fb70890d082036dc0422bd6621445b043b4e8a6ee98dc25808da370"
DAY = "day-20261128"
OLD = "rapid-20261127"


def pilot(week):
    from day_gpu import MANIFEST, need_rows, sample

    old = week.parent / OLD
    gpu.require_pin(old / "inputs/inputs.json", MANIFEST)
    chat, events = need_rows(old, lane.read(old / "inputs/inputs.json"))
    rows = sample(chat, "Q36:23:", 1000) + sample(events, "Q36:23:", 500)
    if gpu.marks.digest("\n".join(r["id"] for r in rows)) != Q36_ORDER:
        raise ValueError("Roster differs from Q36 first pass")
    return rows


def stories(week):
    import day_archive_jobs as arch
    from tompathy_engine.eval.readers.tp31_teacher import sentences

    root = week.parent / DAY / "archive-b"
    q30 = root / "jobs/Q30"
    gpu.require_pin(q30 / "receipt.json", Q30_PIN)
    proof = lane.read(q30 / "receipt.json")
    gpu.require_pin(arch.AREA / arch.STORIES, arch.FILES[arch.STORIES])
    full, parts, writers = arch.stories(
        arch.AREA / arch.STORIES, (root / "Q30-private-salt").read_bytes(), sentences
    )
    if (len(full), len(parts), writers) != (2779, 49395, 2662):
        raise ValueError("Recalled story membership differs")
    gpu.require_pin(q30 / "stories.json", proof["artifacts"]["stories.json"])
    if [(r["id"], r["writer"], r["n"]) for r in full] != [
        (r["id"], r["writer"], r["n"]) for r in lane.read(q30 / "stories.json")
    ]:
        raise ValueError("Original story order differs")
    return full, parts, q30, proof


def marked(week, check):
    _, parts, q30, proof = stories(week)
    pos, rows = 0, []
    for path in sorted((q30 / "sentence").glob("from-*.json")):
        if pos % 100 == 0:
            check()
        gpu.require_pin(path, proof["artifacts"][path.relative_to(q30).as_posix()])
        for r in lane.read(path):
            original = parts[pos]
            if r["id"] != original["id"]:
                raise ValueError("Q30 sentence order differs")
            if r["values"] and r["values"]["change"] is True:
                rows.append({"id": r["id"], "text": original["text"]})
            pos += 1
    if pos != len(parts):
        raise ValueError("Incomplete Q30 sentence ledger")
    return rows


def save_texts(folder, name, rows):
    folder.mkdir(exist_ok=True, parents=True)
    path = folder / (name + ".jsonl.gz")
    tmp = path.with_suffix(".partial")
    with gzip.open(tmp, "wt", encoding="utf8") as f:
        for r in rows:
            f.write(
                json.dumps(
                    {k: r[k] for k in ("id", "text", "kind", "complete") if k in r},
                    ensure_ascii=False,
                )
                + "\n"
            )
    os.replace(tmp, path)
    lane.write(
        folder / (name + ".json"),
        {"rows": len(rows), "file": path.name, "pin": lane.pin(path)},
    )


def copied(week, name):
    folder = week / "copies"
    rec = lane.read(folder / (name + ".json"))
    path = folder / (name + ".jsonl.gz")
    gpu.require_pin(path, rec["pin"])
    with gzip.open(path, "rt", encoding="utf8") as f:
        rows = [json.loads(s) for s in f]
    if len(rows) != rec["rows"] or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Text transfer census differs")
    return rows


def staged(week, name):
    folder = week / "sources"
    proof = lane.read(folder / (name + ".json"))
    path = folder / (name + ".jsonl.gz")
    gpu.require_pin(path, proof["rowsPin"])
    with gzip.open(path, "rt", encoding="utf8") as f:
        return [json.loads(s) for s in f]


def isear_sentences(week):
    from rapid_sentences import ISEAR, split_source
    from tompathy_engine.eval.readers.tp31_teacher import sentences

    source = week.parent / "person-teacher/cb/isear.json"
    old = week.parent / OLD / "Q29-inputs"
    gpu.require_pin(source, ISEAR)
    gpu.require_pin(old / "manifest.json", "0bcffa7b7210a67a9562303a9d8d50ea7c6315b8a263a218e502ae8b52e46453")
    gpu.require_pin(old / "local-parent-joins.json", "04298592cfd6f45b981f50f5c25c3d414eb5e7a727f2c7e8e6848356bcd03b83")
    rows, links, counts = split_source("isear", lane.read(source), sentences)
    if counts != lane.read(old / "manifest.json")["counts"]["isear"] or links != lane.read(old / "local-parent-joins.json")["isear"]:
        raise ValueError("ISEAR sentence roster differs from Q29")
    return rows


def forum_isear_need(week):
    """G26 reads original forum comments and the registered ISEAR sentences."""
    from rapid_sentences import GO

    path = week.parent / OLD / "inputs/go.jsonl.gz"
    gpu.require_pin(path, GO)
    with gzip.open(path, "rt", encoding="utf8") as stream:
        comments = [json.loads(line) for line in stream]
    sentences = isear_sentences(week)
    rows = comments + sentences
    if (len(comments), len(sentences)) != (11571, 21247):
        raise ValueError("G26 source counts differ")
    if any(set(r) != {"id", "text"} or not isinstance(r["text"], str) for r in rows):
        raise ValueError("G26 requires the original ID and text only")
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Repeated G26 ID")
    return rows


def registered_blog_sentences(week, check):
    from rapid_blog_gpu import calendar
    from tompathy_engine.eval.readers.tp31_teacher import sentences

    registration = week.parent / OLD / "Q31-registration.json"
    gpu.require_pin(registration, "6aa593aedf27e353db6751c652a166e0a76955e89185708866f45e0e51e31096")
    original = lane.read(registration)
    select = registration.with_name("Q31-selection.json")
    gpu.require_pin(select, original["selectionPin"])
    directory = (week.parent / "week-20261122/Q20-inputs-a/spark-inputs" if os.name == "nt"
                 else gpu.WEEK / "Q20-inputs")
    _, rows, census = calendar(lane.read(select), directory, sentences, check)
    if census != original["roster"] or len(rows) != 82548:
        raise ValueError("Registered Q31 sentences differ")
    return rows


def changed_g13(week, check):
    prev = week.parent / DAY / "late/jobs/G13r"
    gpu.require_pin(
        week.parent / DAY / "cutoff-verified.json",
        "db39a54ceb4a110c7dad8c90969b0618f81137d280cb665dc5e65a233dc11429",
    )
    gpu.require_pin(
        prev / "sentence/protocol.json",
        "e556a7c8dbe7557d5cfeaba6a08f3070bb658f811a0d15fd2ccf254e946584b7",
    )
    previous_registration = week.parent / DAY / "late/workstation.json"
    gpu.require_pin(previous_registration, "220a0b9539f7d6ce6ae55452ff3095723b407e80a47d9401aa92fe6b888e78b9")
    registration = week.parent / OLD / "Q31-registration.json"
    gpu.require_pin(registration, lane.read(previous_registration)["originals"]["G13-Q31"]["registration"])
    rows = registered_blog_sentences(week, check)
    stop = lane.read(week.parent / DAY / "cutoff-verified.json")["G13r"]
    pos = stop["savedBlogRows"]
    if (
        len(rows) != 82548
        or pos != 52145
        or lane.read(prev / "sentence" / f"from-{pos - 1:06}.json")[0]["id"]
        != rows[pos - 1]["id"]
        or (prev / "sentence" / f"from-{pos:06}.json").exists()
        or gpu.marks.digest("\n".join(r["id"] for r in rows))
        != lane.read(prev / "sentence/protocol.json")["inputPin"]
    ):
        raise ValueError("Saved blog boundary differs")
    return rows[pos:]


def blogs(week, job, check):
    import rapid_q24b as old

    old.check = check
    authors, text = old.load_inputs()
    if job == "Q45":
        rec = lane.read(week / "copies/blog-order.json")
        path = week / "copies/blog-order.jsonl.gz"
        gpu.require_pin(path, rec["pin"])
        keys = {ident: k for author in authors for ident, k in author}
        result = []
        with gzip.open(path, "rt", encoding="utf8") as f:
            for line in f:
                for ident in json.loads(line):
                    result.append({"id": ident, "text": text[keys[ident]]})
        if len(result) != rec["rows"] or len({r["id"] for r in result}) != len(result):
            raise ValueError("Blog opening roster differs")
        return result
    gpu.require_pin(
        old.OUT / "failed.json",
        "2a857121923ef646364463a2e90de1015d5a5023d857e6ada41a3b6aa9012d7a",
    )
    highest = 3522
    start = 240842
    if sum(map(len, authors[:highest])) != start:
        raise ValueError("Original whole-author prefix differs")
    partial = old.OUT / f"author-{highest:05d}" / "from-0/B"
    prev = sorted(partial.glob("row-*.json"))
    for pos, path in enumerate(prev):
        r = lane.read(path)
        if (
            path.name != f"row-{pos:06d}.json"
            or r["id"] != authors[highest][pos][0]
            or r["binding"]["modelPin"] != lane.B[1]
            or r["binding"]["rosterPin"] != old.ROSTER_PIN
        ):
            raise ValueError("Partial author's durable rows differ")
    return [
        {"id": ident, "text": text[key], "authorOrdinal": i}
        for i, author in enumerate(authors[highest:], highest)
        for j, (ident, key) in enumerate(author)
        if i != highest or j >= len(prev)
    ]


def select(rows, job, name):
    if job in {"G22", "Q41"} and name == WAVES:
        return [r for r in rows if r["kind"] == "event"]
    if job in {"G21", "Q40"}:
        return [r for r in rows if r["kind"] in ("long", "short")]
    if job in {"G18", "Q39"} and name == COSO:
        return [r for r in rows if r["kind"] in ("past", "yesterday", "future")]
    return rows


def prepare_order(week, check):
    from collections import defaultdict

    folder = week / "copies"
    folder.mkdir(parents=True, exist_ok=True)
    source = week.parent / "week-20261122/Q20-inputs-a/local-joins.jsonl.gz"
    gpu.require_pin(
        source, "064487dc476c28fa177dde22dc16f49a8d193ab1f5b64088d8ffbdbc30171569"
    )
    groups = defaultdict(list)
    unknown = 0
    with gzip.open(source, "rt", encoding="utf8") as f:
        for i, line in enumerate(f):
            if i % 10000 == 0:
                check()
            row = json.loads(line)
            if row["qualifies"] and row["opening"]:
                day = row["day"]
                if not day:
                    unknown += 1
                    continue
                groups[row["author"]].append((str(day), row["id"]))
    dest = folder / "blog-order.jsonl.gz"
    n = 0
    with gzip.open(dest.with_suffix(".partial"), "wt", encoding="utf8") as f:
        for _, group in sorted(
            groups.items(), key=lambda pair: (-len(pair[1]), str(pair[0]))
        ):
            block = [i for _, i in sorted(group)[:200]]
            f.write(json.dumps(block) + "\n")
            n += len(block)
    os.replace(dest.with_suffix(".partial"), dest)
    lane.write(
        folder / "blog-order.json",
        {
            "file": dest.name,
            "rows": n,
            "writers": len(groups),
            "undatedExcluded": unknown,
            "pin": lane.pin(dest),
        },
    )
