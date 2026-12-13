"""Build TP177's result-blind instrument from the original questionnaire definitions."""

import hashlib
import json
import os
from collections import Counter
from pathlib import Path

LOCAL_FILES = {
    "source-bindings.partial.json": "fa3494ad2a1d91882c5f2533723b4b3f985ffb8e31d90aaf947de999b7b8c03f",
    "event-traits.review1.json": "38437cf744392ab469795d0a2fa0ceb1ec86f2663fecb74ebd76f8b10224eef6",
    "story-outcomes.review1.json": "47c99529913a91c7798c758a00f060e97075ace4da6f2b8403d968751869269e",
    "recorded-outcomes.review1.json": "1a84cef95f9af5a831099ffad2e7fd87c22416f3379d424b0235399b380439ed",
}
SPARK_FILES = {
    "wave-items.review1.json": "3198cd43b202557f1a963c5b747203d361d68d733261879805812713e4b3c54d",
    "coso-items.review1.json": "0313f9ae210b3aa36f1024275e38c92220fa870b280e735c7825641575ead759",
    "support-items.review1.json": "92fd5dc94677cfb3500eeaee26f0cb3d1bbe7f745a079223057008847804fe30",
    "wave-impact-both.review1.json": "84fb9a41f94f3da5bb93a04d80b6d35ff20a680c00a9d3688acd575caa7db5cd",
}
ROOT = "week42/inputs/outcome-labels"
COVERAGE_PIN = "740162a0f94429e723ae1d44b615a47ac1d5de9203be84cafcc943f31de82585"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def bound(path, expected):
    raw = path.read_bytes()
    if digest(raw) != expected:
        raise ValueError(f"Changed questionnaire binding: {path.name}")
    return json.loads(raw)


def question_id(source, outcome):
    return digest(f"TP177:outcome:{source}:{outcome}".encode())


def phrases(items):
    """Retain each distinct original wording, in source order, including composite items."""
    items = list(items)
    if not items or any(not isinstance(s, str) or not s.strip() for s in items):
        raise ValueError("Missing source wording")
    return "\n".join(dict.fromkeys(" ".join(s.split()) for s in items))


def local_questions(folder):
    data = {name: bound(folder / name, pin) for name, pin in LOCAL_FILES.items()}
    questions = {
        (r["source"], r["outcome"]): phrases([r["wording"]])
        for r in data["source-bindings.partial.json"]["verified"]
    }
    for name, fields in data["event-traits.review1.json"].items():
        questions["events", name] = phrases([fields["positive"], fields["reverse"]])
    story = data["story-outcomes.review1.json"]["fields"]
    questions["stories", "Openness"] = phrases([story["openness"]])
    questions["stories", "stressful"] = phrases([story["stressful"]])
    for source, fields in data["recorded-outcomes.review1.json"].items():
        questions[source, fields["label"]] = phrases([fields["wording"]])
    if len(questions) != 33:
        raise ValueError("Expected 33 workstation outcome definitions")
    return questions


def spark_questions(folder):
    data = {name: bound(folder / name, pin) for name, pin in SPARK_FILES.items()}
    questions = {}
    for name, fields in data["wave-items.review1.json"].items():
        items = sorted(fields["items"], key=lambda r: r["variable"])
        questions["waves", name] = phrases(i["wording"] for i in items)
    for name, fields in data["coso-items.review1.json"].items():
        items = sorted(fields["items"].values(), key=lambda r: r["page"])
        questions["coso", name] = phrases(i["wording"] for i in items)
    for name, families in data["support-items.review1.json"].items():
        items = []
        for _, family in sorted(families.items()):
            items.append(family["index"])
            items.extend(wording for _, wording in sorted(family["items"].items()))
        questions["support", name] = phrases(items)
    impact = {
        r["variable"]: r
        for r in data["wave-impact-both.review1.json"]["impact"]["items"]
    }
    # The parent scored both event slots at wave three. Use their source definitions and scale.
    slots = [
        impact[key] for key in ("life_event_impact_wave3", "life_event_impact_2_wave3")
    ]
    questions["waves", "life_event_impact"] = phrases(
        [r["wording"] for r in slots] + [r["scale"] for r in slots if r["scale"]]
    )
    if len(questions) != 27:
        raise ValueError("Expected 27 Spark outcome definitions")
    return questions


def blind_rows(questions):
    rows = [
        {"id": question_id(source, field), "wording": text}
        for (source, field), text in questions.items()
    ]
    return sorted(rows, key=lambda r: r["id"])


def encode_rows(rows):
    return b"".join(
        (json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
        for row in rows
    )


def seal(rows, coverage):
    ordered = sorted(rows, key=lambda row: row["id"])
    seen = set()
    for row in ordered:
        if (
            set(row) != {"id", "wording"}
            or not isinstance(row["wording"], str)
            or not row["wording"].strip()
            or row["id"] in seen
        ):
            raise ValueError("Invalid or duplicate blind question")
        seen.add(row["id"])
    expected = {row["id"] for row in coverage["outcomes"]}
    if seen != expected or len(expected) != 60 or len(coverage["outcomes"]) != 60:
        raise ValueError("Blind questions differ from the registered outcome coverage")
    parent = set()
    for row in coverage["outcomes"]:
        if row["id"] != question_id(row["source"], row["outcome"]):
            raise ValueError("An outcome key does not match its question")
        if row["tp160"]:
            parent.add(row["id"])
        if not row["tp160"] and not row["tp163"]:
            raise ValueError("Question has no registered use")
    if len(parent) != 58:
        raise ValueError("Expected all 58 primary outcomes")
    routes = {
        (unit, forecast, key)
        for unit, form in coverage["formA"].items()
        for forecast, key in form["routes"].items()
    }
    assigned = [
        (route["unit"], route["forecast"], row["id"])
        for row in coverage["outcomes"]
        for route in row["tp163"]
    ]
    counts = Counter(row["source"] for row in coverage["outcomes"])
    classes = Counter(row["classification"] for row in coverage["otherUnits"].values())
    if (
        len(coverage["formA"]) != 11
        or len(routes) != 38
        or len(assigned) != 38
        or set(assigned) != routes
        or counts != coverage["sourceCounts"]
        or classes != {"form B": 5, "form C": 5, "qualification": 2}
    ):
        raise ValueError("Scored forecast-to-question routes or source coverage differ")
    payload = encode_rows(ordered)
    return payload, {
        "rows": len(ordered),
        "payloadPin": digest(payload),
        "orderPin": digest("\n".join(r["id"] for r in ordered).encode()),
        "tp160Outcomes": len(parent),
        "additionalTP163Outcomes": len(seen - parent),
    }


def measure(week, check):
    """File the compiled instrument through the regular CPU runner without loading a reader."""
    folder = week / ROOT
    if os.name != "nt" and not (folder / "coverage.json").exists():
        return verify_reader_copy(folder, check)
    manifest = json.loads((folder / "prepared.json").read_bytes())
    if (
        manifest["unit"] != "TP177-list"
        or manifest["state"] != "prepared"
        or manifest["sourcePins"] != LOCAL_FILES | SPARK_FILES
        or manifest["coveragePin"] != COVERAGE_PIN
    ):
        raise ValueError("Missing result-blind instrument registration")
    coverage = bound(folder / "coverage.json", manifest["coveragePin"])
    raw = (folder / "blind.jsonl").read_bytes()
    if digest(raw) != manifest["payloadPin"]:
        raise ValueError("Blind instrument differs from its prepared checksum")
    rows = [json.loads(line) for line in raw.splitlines()]
    check()
    expected, info = seal(rows, coverage)
    if expected != raw or any(manifest[k] != v for k, v in info.items()):
        raise ValueError("Blind instrument order or registration changed")
    return {
        **info,
        "coveragePin": manifest["coveragePin"],
        "formAUnits": len(coverage["formA"]),
        "otherUnits": coverage["otherUnits"],
        "routes": sum(len(v["routes"]) for v in coverage["formA"].values()),
        "sourceCounts": coverage["sourceCounts"],
        "sourcePins": manifest["sourcePins"],
        "limit": "Repeated uses of a source score share a label. Model-output contrasts and gains have "
        "no independent participant questionnaire outcome or corrected lead to sort.",
    }


def verify_reader_copy(folder, check):
    """Verify the Spark copy against the instrument sealed on both hosts at the 05:15 checkpoint."""
    manifest = bound(folder / "prepared.json", "5f97b60f5d40b7ec01f227123e51f3c944742b3cbfc7b767c54ec4fc1e1de52e")
    rows = []
    for host, count, pin in (
        ("workstation", 33, "04e8b5991bef6d8c4a9c1b8dc69642f9b4a208ce7f169f960a7a3941c6511bfe"),
        ("spark", 27, "370787eef3357bd08b67e924f017381bd8b345fe5af28045a739ef0ad58a1d96"),
    ):
        check()
        raw = (folder / f"{host}-questions.jsonl").read_bytes()
        if digest(raw) != pin or len(raw.splitlines()) != count:
            raise ValueError(f"Changed {host} questionnaire fragment")
        rows.extend(json.loads(line) for line in raw.splitlines())
    rows.sort(key=lambda r: r["id"])
    ids = [row["id"] for row in rows]
    payload = encode_rows(rows)
    if (
        manifest["unit"] != "TP177-list" or manifest["state"] != "prepared"
        or manifest["sourcePins"] != LOCAL_FILES | SPARK_FILES
        or manifest["coveragePin"] != COVERAGE_PIN
        or manifest["rows"] != len(set(ids)) or len(set(ids)) != len(rows)
        or any(set(row) != {"id", "wording"} or not row["wording"].strip() for row in rows)
        or digest("\n".join(ids).encode()) != manifest["orderPin"]
        or digest(payload) != manifest["payloadPin"] or payload != (folder / "blind.jsonl").read_bytes()
    ):
        raise ValueError("The combined reader instrument differs from the registered list")
    return {
        **{key: manifest[key] for key in (
            "rows", "payloadPin", "orderPin", "tp160Outcomes", "additionalTP163Outcomes", "sourcePins", "coveragePin",
        )},
        "verification": "Original blind fragments and combined reader input verified on Spark. "
        "The source-to-outcome crosswalk is verified on the workstation before either reader is enabled.",
    }


def publish_reader_manifest(folder, source_receipt, private_receipt):
    """Enable a reader only after an aggregate-bound receipt for the list has landed."""
    envelope = json.loads(Path(source_receipt).read_bytes())
    from w39_week42_topup import BUNDLE_PIN, PACKET_PIN

    path = Path(source_receipt)
    aggregate = envelope["aggregate"]
    verified = bound(Path(private_receipt), envelope["sourceReceiptPin"])
    if (
        envelope["unit"] != "TP177-list"
        or aggregate["unit"] != "TP177-list"
        or aggregate["bundlePin"] != BUNDLE_PIN
        or aggregate["packetPin"] != PACKET_PIN
        or envelope["armPin"]
        != digest((path.parent.parent / "armed.json").read_bytes())
        or verified != aggregate
    ):
        raise ValueError("A landed TP177 list is required")
    prepared = json.loads((folder / "prepared.json").read_bytes())
    if prepared["state"] != "prepared" or prepared["coveragePin"] != COVERAGE_PIN:
        raise ValueError("Unexpected prepared instrument")
    for key in ("payloadPin", "rows", "orderPin", "coveragePin", "sourcePins"):
        if prepared[key] != envelope["aggregate"][key]:
            raise ValueError("The landed list and prepared reader input differ")
    if digest((folder / "blind.jsonl").read_bytes()) != prepared["payloadPin"]:
        raise ValueError("Changed blind reader payload")
    if "verification" in aggregate:
        # The receiving workstation has the private outcome crosswalk used at registration.
        coverage = bound(folder / "coverage.json", aggregate["coveragePin"])
        raw = (folder / "blind.jsonl").read_bytes()
        canonical, info = seal([json.loads(line) for line in raw.splitlines()], coverage)
        if canonical != raw or any(aggregate[k] != value for k, value in info.items()):
            raise ValueError("Spark roster differs from the source-to-outcome crosswalk")
    record = {
        **prepared,
        "state": "filed",
        "sourceReceiptPin": envelope["sourceReceiptPin"],
    }
    destination = folder / "manifest.json"
    if destination.exists() and json.loads(destination.read_bytes()) != record:
        raise ValueError("Another filed list already exists")
    if not destination.exists():
        from word_table_lane import write

        write(destination, record)
        if os.name != "nt":
            destination.chmod(0o600)
    return record
