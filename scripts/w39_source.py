"""Bind the agreed local releases. Only approved fields and salted person keys enter working rows."""

import csv
import gzip
import hashlib
import hmac
import json
import os
import re
import secrets
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

from word_table_lane import pin, read, write

ARCHIVE = Path("/home/agent/.local/share/sounding-line-archive/20261129-r39")
SUPPORT = "foundational-need-support"
WAVES = "real-world-worry-waves"
COSO = "cosowell-release-2"
PRIDE = "sznycer-pride-shame-si"
DIARY = "emotion-need-diary-bwr2a"
MARKERS = {
    SUPPORT: "3590752f9b830ae3d8af8ce3fba1e2ee7b7b4089217490a131c0b71d99ce6966",
    WAVES: "1cd2f26ce3d1d07f14b38c0b03f255058c2e579d0be6874cf3b35f667da18bc0",
    COSO: "66399a70f040b56a6f8ade2cd376d125aaef9d4bd474f3422188091f3ac35c17",
    PRIDE: "1e8bc5d0e2b117299abc2a19d257d9daa4c3dd3a0344d3ab1518b9ffe7040cac",
    DIARY: "55d782fa22d9d90df03e7528e34a2641c46caf4918c3acbd1ea44ee3c392acf4",
}
SCALES = [
    "worry",
    "anger",
    "disgust",
    "fear",
    "anxiety",
    "sadness",
    "happiness",
    "relaxation",
    "desire",
]
MISSING = {"", "na", "nan", "n/a", "null", "."}


def present(value):
    return bool(value) and value.strip().lower() not in MISSING


def episode_records(stream, names):
    """The two pooled TSVs contain unquoted line breaks inside the write field."""
    write = names.index("write")
    width = len(names)
    for line in stream:
        start = line.rstrip("\r\n")
        fields = start.split("\t")
        if len(fields) == width:
            yield fields
            continue
        if len(fields) != write + 1:
            raise ValueError("Unexpected pooled episode record boundary")
        for line in stream:
            tail = line.rstrip("\r\n").split("\t")
            if len(tail) not in (1, width - write):
                raise ValueError("Unexpected pooled episode continuation")
            fields[-1] += "\n" + tail[0]
            if len(tail) > 1:
                yield fields + tail[1:]
                break
        else:
            raise ValueError("Truncated pooled episode record")


def take(path, columns, stats, *, pooled_episode=False):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(
        path, "rt", encoding="utf-8-sig", newline="", errors="strict"
    ) as stream:
        header = stream.readline()
        delim = "\t" if "\t" in header else ","
        names = next(csv.reader([header], delimiter=delim))
        used = [(i, key.lower()) for i, key in enumerate(names) if columns(key.lower())]
        stats["tables"][path.name] = rec = {
            "columnsUsed": [k for _, k in used],
            "rows": 0,
        }
        if pooled_episode and (delim != "\t" or names.count("write") != 1):
            raise ValueError("Unbound pooled episode field")
        records = episode_records(stream, names) if pooled_episode else csv.reader(stream, delimiter=delim)
        for values in records:
            if not values:
                continue
            if len(values) != len(names):
                raise ValueError("Column count differs in " + path.name)
            rec["rows"] += 1
            yield {key: values[i].strip() for i, key in used}


def verify_stage(name, check):
    root = ARCHIVE / name
    marker = root / "STAGED.json"
    if root.is_symlink() or marker.is_symlink() or pin(marker) != MARKERS[name]:
        raise ValueError("Changed staging marker")
    manifest = read(marker)
    if manifest["slug"] != name:
        raise ValueError("Wrong source folder")
    seen = set()
    for item in manifest["files"]:
        check()
        path = (root / item["path"]).resolve()
        if (
            not path.is_relative_to(root)
            or path in seen
            or path.stat().st_size != item["bytes"]
            or pin(path) != item["sha256"]
        ):
            raise ValueError("Changed or repeated staged member")
        seen.add(path)
    return root


def pride_items(path):
    text = (
        subprocess.check_output(["pdftotext", "-layout", str(path), "-"], timeout=60)
        .decode("utf8")
        .splitlines()
    )

    def table(first, last):
        start = next(i for i, line in enumerate(text) if line.strip() == first)
        end = next(
            i
            for i, line in enumerate(text[start + 1 :], start + 1)
            if line.strip() == last
        )
        header = next(
            i
            for i in range(start, end)
            if "Scenario" in text[i] and "Valuation" in text[i]
        )
        boundary = text[header].index("Valuation")
        items = {}
        current = None
        for line in text[header + 1 : end]:
            if line.lstrip().startswith(("Note.", "Notes.", "Note:")):
                break
            left = line[:boundary].rstrip()
            match = re.match(r"^\s*(\d{1,2})\s{2,}(\S.*)", left)
            if match:
                current = int(match[1])
                if current in items:
                    raise ValueError("Duplicate published pride item")
                items[current] = match[2]
            elif current and left.startswith("    ") and left.strip():
                items[current] += " " + left.strip()
        if set(items) != set(range(1, 26)) or any("/" not in t for t in items.values()):
            raise ValueError("Published pride wording incomplete")
        return {i: " ".join(t.split("/", 1)[0].split()) for i, t in items.items()}

    first = table("Table S2a", "Table S2b")
    if first != table("Table S2b", "Table S2c"):
        raise ValueError("Published English item wording differs across tables")
    return first


def source(week, name, check):
    root = verify_stage(name, check)
    folder = week / "sources"
    folder.mkdir(exist_ok=True, parents=True)
    salt = folder / (name + ".salt")
    if not salt.exists():
        with salt.open("xb") as f:
            f.write(secrets.token_bytes(32))
    key = salt.read_bytes()
    if len(key) != 32:
        raise ValueError("Incomplete private salt")

    def opaque(value):
        if not present(value):
            raise ValueError("Missing key")
        return hmac.new(key, value.encode(), hashlib.sha256).hexdigest()

    stats = {
        "slug": name,
        "stagePin": MARKERS[name],
        "source": str(root),
        "tables": {},
        "missing": {},
        "referenceCounts": {
            SUPPORT: "about 1104 texts",
            WAVES: "1152 with six texts before language exclusions",
            COSO: "11775 stories from 1506 writers",
            PRIDE: "989 rows, 400 in pride 2017",
            DIARY: "177 people",
        }[name],
    }
    rows, writers, counts = [], set(), Counter()

    def put(writer, unit, kind, text, **extra):
        writers.add(writer)
        if not present(text):
            counts["missing:" + kind] += 1
            return
        rows.append(
            dict(
                id=opaque(writer + ":" + unit),
                writer=writer,
                kind=kind,
                text=text,
                **extra,
            )
        )
        counts[kind] += 1

    raw = root / "raw"
    if name == SUPPORT:
        pattern = (
            "Studies 1a, 1b, and 1c - exclusions done, with alphas for this dataset.dat",
            "Studies 2a and 2b - exclusions done, with alphas for this dataset.dat",
        )
        columns = {
            "study",
            "regfoc",
            "nscond",
            "write",
            "autonomy",
            "competence",
            "relatedness",
            *[
                s + str(i)
                for s in ("as", "cs", "rs", "af", "cf", "rf")
                for i in (1, 2, 3)
            ],
            *[
                "happy",
                "depressed",
                "joyful",
                "worried",
                "unhappy",
                "pleased",
                "frustrated",
                "enjoyment",
                "angry",
            ],
        }
        for family, file in enumerate(pattern, 1):
            for i, row in enumerate(take(raw / file, columns.__contains__, stats, pooled_episode=True)):
                writer = opaque(f"family{family}:row{i}")
                put(writer, "episode", "episode", row.pop("write"), measures=row)
        stats["range"] = "18 episode items, 1 to 7; missing items stay missing"
        stats["cohortChoice"] = (
            "Pooled 1a–1c and pooled 2a–2b. No overlapping pooled 1d or constituent files."
        )
    elif name == WAVES:

        def permitted(k):
            return (
                k in ("prolific_id", "id")
                or k.startswith(
                    (
                        "text_long_",
                        "text_short_",
                        "ntok_",
                        "cld_lang_",
                        "life_event_descr",
                        "life_event_impact",
                        "ccaq_",
                    )
                )
                or any(k.startswith(s + "_wave") for s in SCALES)
            )

        for row in take(raw / "real_world_worry_waves_dataset.csv", permitted, stats):
            platform = row["prolific_id"]
            if present(platform) and platform.casefold() != "removed":
                w = opaque(platform)
            else:
                if not present(row["id"]):
                    raise ValueError("Missing released study key")
                w = opaque("release:" + row["id"])
                counts["releasedStudyKeyUsed"] += 1
            if w in writers:
                raise ValueError("Duplicate Worry Waves writer")
            writers.add(w)
            token_counts = [
                row[f"ntok_{k}_wave{j}"] for k in ("long", "short") for j in (1, 2, 3)
            ]
            six = all(present(v) and float(v) > 0 for v in token_counts)
            counts["completeBeforeLanguage"] += int(six)
            for j in (1, 2, 3):
                for k in ("long", "short"):
                    suffix = f"{k}_wave{j}"
                    text = row["text_" + suffix]
                    lang = row["cld_lang_" + suffix].lower()
                    if present(text) and lang not in ("en", "eng", "english"):
                        counts["excludedLanguageOrMissing"] += 1
                        continue
                    put(
                        w,
                        suffix,
                        k,
                        text,
                        wave=j,
                        complete=six,
                        measures={s: row[s + f"_wave{j}"] for s in SCALES},
                        concerns={s: v for s, v in row.items() if s.startswith("ccaq_")}
                        if j == 3
                        else {},
                    )
            for suffix in ("_wave3", "_2_wave3"):
                put(
                    w,
                    "event" + suffix,
                    "event",
                    row["life_event_descr" + suffix],
                    wave=3,
                    impact=row["life_event_impact" + suffix],
                )
        if counts["completeBeforeLanguage"] != 1152:
            raise ValueError("Six-text Worry Waves census differs")
        stats["range"] = (
            "Nine ratings 1–9; event impact −10 to 10. Same prompt; wave-one short limit reported as both 240 and 280."
        )
    elif name == COSO:
        documents = {}
        keep = {"id", "doc_id", "token", "type", "test_session", "narrative"}
        for i, row in enumerate(
            take(raw / "cosowell_corpus_v2.txt.gz", keep.__contains__, stats)
        ):
            if i % 20000 == 0:
                check()
            w = opaque(row["id"])
            # The full word table preserves narrative order. Survey rows never supply text.
            kind = row["type"].lower()
            if kind not in {"past", "yesterday", "future", "cookie"}:
                kind = row["narrative"].lower()
            if kind not in {"past", "yesterday", "future", "cookie"}:
                raise ValueError("Unbound CoSoWELL narrative kind")
            ident = (w, row["test_session"], kind, row["doc_id"])
            documents.setdefault(ident, []).append(row["token"])
        for (w, session, kind, doc), words in documents.items():
            put(
                w,
                session + ":" + kind + ":" + doc,
                kind,
                " ".join(words),
                session=session,
            )
        if (len(rows), len(writers)) != (11775, 1506):
            raise ValueError("CoSoWELL story or writer census differs")
        stats["range"] = (
            "Full narratives only; no matched duplicate. Survey scales are bound separately for TP97."
        )
    elif name == PRIDE:
        keep = {
            "source",
            "table",
            "item_number",
            "item_label",
            "emotion",
            "valuation_mean",
            "emotion_mean",
        }
        labels = defaultdict(set)
        for row in take(
            root / "pride-shame-item-statistics.csv", keep.__contains__, stats
        ):
            if row["source"] == "10.1073/pnas.1614389114" and row["emotion"].lower() == "pride":
                labels[row["item_number"]].add(row["item_label"])
                counts["pride2017"] += 1
        if (
            counts["pride2017"] != 400
            or len(labels) != 25
            or any(len(v) != 1 for v in labels.values())
        ):
            raise ValueError("Pride table or repeated item wording differs")
        for i, t in sorted(pride_items(raw / "pride-2017-16-countries.pdf").items()):
            rows.append({"id": f"pride-item-{i}", "kind": "item", "text": t})
        stats["availableWording"] = (
            "Original addressee wording agrees in Tables S2a and S2b. Ratings and analytic labels are absent from the blind roster."
        )
        stats["range"] = "Published item means 1–7"
    else:
        for file in sorted(raw.glob("*.csv")):
            cols = {
                "id",
                "strivings_1",
                "strivings_2",
                "strivings_3",
                "strivings_4",
                "strivings_5",
                "emotions.daily_10",
                "str.satis_1",
                "str.satis_2",
                "str.satis_3",
            }
            for r in take(file, cols.__contains__, stats):
                if present(r.get("id")):
                    writers.add(opaque(r["id"]))
        stats["range"] = (
            "Stored range, direction and missing codes unavailable; TP93 and its jobs wait."
        )
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Duplicate derived text key")
    out = folder / (name + ".jsonl.gz")
    temp = out.with_suffix(".partial")
    with gzip.open(temp, "wt", encoding="utf8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")
    os.replace(temp, out)
    stats.update(
        texts=len(rows), writers=len(writers), counts=dict(counts), rowsPin=pin(out)
    )
    write(folder / (name + ".json"), stats)
