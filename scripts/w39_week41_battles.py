"""Outcome-blind input binding and matched reader panels for the R41 Arena study."""

import csv
import hashlib
import json
import os
from pathlib import Path

MARKER = "1bdcf37a38a66721934145dfa378023f74afe85f5520402faea9106e3bb33b36"
ARENA = Path(
    "/home/agent/.local/share/sounding-line-archive/20261205-r41/arena-human-preference-55k"
)


def file_pin(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def sequence(value):
    try:
        texts = json.loads(value)
    except (TypeError, ValueError):
        return None
    if (
        isinstance(texts, list)
        and texts
        and all(isinstance(x, str) and x.strip() for x in texts)
    ):
        return texts
    return None


def prepare(week, count=300, *, source_root=None, second_draw=False):
    """Prepare only the blinded, selected pilot. Never include a vote or a model ID."""
    if count not in (300, 20000) or (second_draw and count != 20000):
        raise ValueError("Unregistered Arena roster size")
    target = (
        week / "week41/inputs" / ("arena-pilot" if count == 300 else "arena-expanded")
    )
    if second_draw:
        target = week / "week42/inputs/arena-second"
    target.mkdir(mode=0o700, parents=True, exist_ok=True)
    root = ARENA if source_root is None else Path(source_root)
    marker = root / "STAGED.json"
    if file_pin(marker) != MARKER:
        raise ValueError("Unexpected Arena staging receipt")
    meta = json.loads(marker.read_bytes())
    lookup = {x["path"]: x for x in meta["files"]}
    for key in (
        "train.csv",
        "SCHEMA.json",
        "LICENSE.txt",
        "REPORTING_R48.md",
        "CARD.md",
    ):
        if file_pin(root / key) != lookup[key]["sha256"]:
            raise ValueError("Arena source differs from its staged release")
    fields = json.loads((root / "SCHEMA.json").read_bytes())["fields"]
    if meta["terms"] != "apache-2.0" or meta["slug"] != ARENA.name:
        raise ValueError("Arena release or terms differ from the commissioned source")
    csv.field_size_limit(16 * 1024 * 1024)
    roster = {}
    with (root / "train.csv").open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != fields:
            raise ValueError("Unexpected released columns")
        for row in reader:
            key = hashlib.sha256(
                ("R41:TP146:41:" + row["id"]).encode("utf8")
            ).hexdigest()
            if key in roster or not row["id"]:
                raise ValueError("Duplicate or empty battle identity")
            roster[key] = None
    if len(roster) != 57477:
        raise ValueError("Arena release coverage differs")
    ordered = sorted(roster)
    selected = set(ordered[:count])
    if second_draw:
        first = week / "week41/inputs/arena-expanded"
        earlier = json.loads((first / "source.json").read_bytes())
        if file_pin(first / "blind.jsonl") != earlier["payloadPin"]:
            raise ValueError("First draw lost its original binding")
        with (first / "blind.jsonl").open(encoding="utf8") as f:
            if [json.loads(row)["id"] for row in f] != ordered[:count]:
                raise ValueError("First draw differs from the original selection rule")
        selected = set(ordered[count:2 * count])
    rows = []
    unusable = 0
    multi = 0
    with (root / "train.csv").open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            key = hashlib.sha256(
                ("R41:TP146:41:" + row["id"]).encode("utf8")
            ).hexdigest()
            if key not in selected:
                continue
            turns = [sequence(row[c]) for c in ("prompt", "response_a", "response_b")]
            if (
                any(v is None for v in turns)
                or len({len(v) for v in turns if v is not None}) != 1
            ):
                # Keep the sampled identity and register a missing answer on both readers.
                payload = ["", "", ""]
                unusable += 1
            else:
                prompts, left, right = turns
                multi += len(prompts) > 1
                prompt = "\n\n".join(prompts)

                def dialogue(turn_prompts, answers):
                    return "\n\n".join(
                        "ASKER:\n" + p + "\nANSWER:\n" + a
                        for p, a in zip(turn_prompts, answers, strict=True)
                    )

                payload = [prompt, dialogue(prompts, left), dialogue(prompts, right)]
            rows.append(
                {"id": key, "prompt": payload[0], "a": payload[1], "b": payload[2]}
            )
    rows.sort(key=lambda row: row["id"])
    raw = b"".join(
        (json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
        for row in rows
    )
    proof = {
        "source": "LMArena Arena Human Preference 55K",
        "edition": meta["edition"],
        "license": meta["terms"],
        "sourceMarkerPin": MARKER,
        "sourceTablePin": lookup["train.csv"]["sha256"],
        "released": 57477,
        "battles": len(rows),
        "unusable": unusable,
        "multiTurn": multi,
        "orderPin": hashlib.sha256(
            "\n".join(r["id"] for r in rows).encode()
        ).hexdigest(),
        "payloadPin": hashlib.sha256(raw).hexdigest(),
        "selection": "First 300 SHA-256 keys from R41:TP146:41: plus the released battle ID. Whole turn sequences; no replacements. Ties and both sides retained in the blind pilot.",
    }
    if second_draw:
        proof.update(selection="First 20,000 original hash keys among the 37,477 outside the first draw.",
                     firstDrawPin=file_pin(first / "source.json"))
    elif count > 300:
        pilot_folder = week / "week41/inputs/arena-pilot"
        pilot_proof = json.loads((pilot_folder / "source.json").read_bytes())
        if (
            b"".join(raw.splitlines(keepends=True)[:300])
            != (pilot_folder / "blind.jsonl").read_bytes()
            or file_pin(pilot_folder / "blind.jsonl") != pilot_proof["payloadPin"]
        ):
            raise ValueError(
                "The expanded roster did not reproduce the complete blinded pilot"
            )
        proof.update(
            selection="First 20,000 of the same ordered source. The first 5,000 are the first analysis. The original 300 have verified byte-identical payloads.",
            pilotSourcePin=file_pin(pilot_folder / "source.json"),
        )
    for name, data in (
        ("blind.jsonl", raw),
        ("source.json", (json.dumps(proof, indent=2) + "\n").encode()),
    ):
        dest = target / name
        if dest.exists():
            if dest.read_bytes() != data:
                raise ValueError("Existing blind roster differs")
        else:
            with dest.open("xb") as stream:
                os.chmod(dest, 0o600)
                stream.write(data)
    return proof


def pilot_inputs(week):
    import word_table_lane as lane
    from w39_leg40_gpu import hash_ids

    folder = week / "week41/inputs/arena-pilot"
    proof = lane.read(folder / "source.json")
    file = folder / "blind.jsonl"
    if (
        proof["sourceMarkerPin"] != MARKER
        or proof["battles"] != 300
        or file_pin(file) != proof["payloadPin"]
    ):
        raise ValueError("Pilot does not match the source card")
    with file.open(encoding="utf8") as f:
        rows = list(map(json.loads, f))
    ids = [r["id"] for r in rows]
    if (
        ids != sorted(set(ids))
        or len(ids) != 300
        or hash_ids(ids) != proof["orderPin"]
        or any(set(r) != {"id", "prompt", "a", "b"} for r in rows)
    ):
        raise ValueError("Unblinded or incomplete pilot fields")
    return folder, proof, rows


def pilot(week, out, job, guard):
    from w39_rate import arm

    folder, proof, rows = pilot_inputs(week)
    role = "B" if job == "Q72" else "W"
    panels = {
        "prompt": [{"id": r["id"], "text": r["prompt"]} for r in rows],
        "answer": [
            {"id": r["id"] + "-" + k, "text": r[k]} for r in rows for k in ("a", "b")
        ],
    }
    result = {}
    for kind, items in panels.items():
        label = role + "-r41_battle_" + kind
        result[kind] = arm(week, out / label, items, role, "r41_battle_" + kind, guard)
    return {
        "sourceCardPin": file_pin(folder / "source.json"),
        "payloadPin": proof["payloadPin"],
        "orderPin": proof["orderPin"],
        "rows": 900,
        "battles": 300,
        "panels": result,
    }


def pilot_codes(week, job):
    """Validate both ledgers in place and return only ordinal answers and provenance."""
    role = {"Q72": "B", "G43": "W"}[job]
    folder = week / "jobs" / job
    source = week / "week41/inputs/arena-pilot/source.json"
    proof = json.loads(source.read_bytes())
    done = json.loads((folder / "done.json").read_bytes())
    if (
        file_pin(source) != done["sourceCardPin"]
        or proof["sourceMarkerPin"] != MARKER
        or done["payloadPin"] != proof["payloadPin"]
        or done["orderPin"] != proof["orderPin"]
        or (done["rows"], done["battles"]) != (900, 300)
    ):
        raise ValueError("Reader used a different Arena pilot")
    panel = {
        "sourceCardPin": file_pin(source),
        "receiptPin": file_pin(folder / "done.json"),
        "orderPin": proof["orderPin"],
        "payloadPin": proof["payloadPin"],
        "panels": {},
    }
    prompt_ids = []
    for kind, count in (("prompt", 300), ("answer", 600)):
        arm = folder / (role + "-r41_battle_" + kind)
        receipt = done["panels"][kind]
        if (
            json.loads((arm / "done.json").read_bytes()) != receipt
            or file_pin(arm / "protocol.json") != receipt["protocolPin"]
            or file_pin(arm / "rows.jsonl") != receipt["rowsPin"]
        ):
            raise ValueError("Changed Arena ledger, protocol or receipt")
        protocol = json.loads((arm / "protocol.json").read_bytes())
        choices = {
            k: v["enum"] for k, v in sorted(protocol["schema"]["properties"].items())
        }
        codes, ids = [], []
        with (arm / "rows.jsonl").open(encoding="utf8") as f:
            for i, line in enumerate(f):
                row = json.loads(line)
                if row["index"] != i or row["binding"] != receipt["protocolPin"]:
                    raise ValueError("Invalid Arena row order or binding")
                y = row["values"]
                if y is not None and set(y) != set(choices):
                    raise ValueError("Unexpected Arena answer")
                ids.append(row["id"])
                codes.append(
                    [v.index(y[k]) if y is not None else -1 for k, v in choices.items()]
                )
        order = hashlib.sha256("\n".join(ids).encode()).hexdigest()
        if (
            len(ids) != count
            or receipt["rows"] != count
            or len(set(ids)) != count
            or sum(row[0] >= 0 for row in codes) != receipt["valid"]
            or order != protocol["inputPin"]
        ):
            raise ValueError("Incomplete or reordered Arena pilot")
        if kind == "prompt":
            if order != proof["orderPin"]:
                raise ValueError("Prompt roster differs from source")
            prompt_ids = ids
        elif ids != [k + "-" + side for k in prompt_ids for side in ("a", "b")]:
            raise ValueError("Answer sides differ from the selected prompts")
        panel["panels"][kind] = {
            "choices": choices,
            "fields": list(choices),
            "codes": codes,
            "orderPin": order,
            "rowsPin": receipt["rowsPin"],
            "protocolPin": receipt["protocolPin"],
        }
    return panel


def gate(week, check):
    from w39_week41_agreement import agreement

    folder = week / "week41/verified/arena"
    left = json.loads((folder / "Q72-codes.json").read_bytes())
    if file_pin(folder / "Q72.json") != left["receiptPin"]:
        raise ValueError("Unbound Spark pilot answers")
    receipt = json.loads((folder / "Q72.json").read_bytes())
    right = pilot_codes(week, "G43")
    for key in ("sourceCardPin", "payloadPin", "orderPin"):
        if left[key] != right[key] or left[key] != receipt[key]:
            raise ValueError("Reader source bindings differ")
    results = {}
    for kind in ("prompt", "answer"):
        check()
        a, b = (p["panels"][kind] for p in (left, right))
        proof = receipt["panels"][kind]
        if (
            a["rowsPin"] != proof["rowsPin"]
            or a["protocolPin"] != proof["protocolPin"]
            or any(a[k] != b[k] for k in ("choices", "fields", "orderPin"))
            or len(a["codes"]) != len(b["codes"])
            or len(a["codes"]) != proof["rows"]
            or any(len(row) != len(a["fields"]) for row in a["codes"])
            or sum(row[0] >= 0 for row in a["codes"]) != proof["valid"]
        ):
            raise ValueError("Reader answer forms or rows differ")
        for i, field in enumerate(a["fields"]):
            results[field] = agreement(
                [row[i] for row in a["codes"]],
                [row[i] for row in b["codes"]],
                a["choices"][field],
            )
    keep = [k for k in ("praise", "agree", "handover") if results[k]["passed"]]
    return {
        "battles": 300,
        "sourceCardPin": left["sourceCardPin"],
        "orderPin": left["orderPin"],
        "Breceipt": left["receiptPin"],
        "Wreceipt": right["receiptPin"],
        "fields": results,
        "eligible": keep,
        "limit": "Nominal kappa uses paired complete answers on the original categories. Prompt fields and warmth are descriptive. Agreement alone does not establish an association with voting.",
    }


def expansion(week, out, job, guard):
    """Reuse the pilot verbatim and expose independently verifiable 5K and 20K receipts."""
    import word_table_lane as lane
    from w39_leg40_gpu import hash_ids
    from w39_rate import arm

    folder = week / "week41/inputs/arena-expanded"
    source = lane.read(folder / "source.json")
    verdict = lane.read(folder / "gate.json")
    role, original = {"Q73": ("B", "Q72"), "G44": ("W", "G43")}[job]
    pilot_receipt = week / "jobs" / original / "done.json"
    eligible = [
        k
        for k in ("praise", "agree", "handover")
        if verdict["fields"][k]["kappa"] is not None
        and verdict["fields"][k]["kappa"] >= 0.60
    ]
    if (
        not eligible
        or verdict["eligible"] != eligible
        or verdict["battles"] != 300
        or source["pilotSourcePin"] != verdict["sourceCardPin"]
        or source["sourceMarkerPin"] != MARKER
        or source["battles"] != 20000
        or file_pin(pilot_receipt) != verdict[role + "receipt"]
        or file_pin(folder / "blind.jsonl") != source["payloadPin"]
    ):
        raise ValueError("Arena expansion has no source-bound qualifying field")
    with (folder / "blind.jsonl").open(encoding="utf8") as f:
        records = list(map(json.loads, f))
    ids = [r["id"] for r in records]
    if (
        len(ids) != 20000
        or ids != sorted(set(ids))
        or hash_ids(ids) != source["orderPin"]
        or hash_ids(ids[:300]) != verdict["orderPin"]
        or any(set(r) != {"id", "prompt", "a", "b"} for r in records)
    ):
        raise ValueError("Expanded Arena roster or blinding differs")
    # All original pilot outputs stay bound to the pilot job. Only disjoint suffixes run here.
    pilot_codes(week, original)
    result = {
        "sourceCardPin": file_pin(folder / "source.json"),
        "pilotReceiptPin": file_pin(pilot_receipt),
        "gatePin": file_pin(folder / "gate.json"),
        "eligible": eligible,
        "chunks": {},
    }
    for start, end in ((300, 5000), (5000, 20000)):
        panel = {}
        chunk = records[start:end]
        for kind, items in (
            ("prompt", [{"id": r["id"], "text": r["prompt"]} for r in chunk]),
            (
                "answer",
                [
                    {"id": r["id"] + "-" + k, "text": r[k]}
                    for r in chunk
                    for k in ("a", "b")
                ],
            ),
        ):
            panel[kind] = arm(
                week,
                out / f"to-{end}" / (role + "-r41_battle_" + kind),
                items,
                role,
                "r41_battle_" + kind,
                guard,
            )
        result["chunks"][str(end)] = {"start": start, "end": end, "panels": panel}
        lane.write(
            out / f"first-{end}.json",
            dict(result, battles=end, orderPin=hash_ids(ids[:end])),
        )
    return dict(result, battles=20000, rows=60000, orderPin=source["orderPin"])
