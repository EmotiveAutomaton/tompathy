"""TP129's intake. Inspect only the three commissioned outcome fields on the exact TP20 release."""

import gzip
import json
import os
import time
from collections import Counter
from pathlib import Path

import word_table_lane as lane
from rapid_gpu import require_pin
from w39_leg40 import write
from w39_lock import check

INTAKE = "6b9c202e0b78d97551097ae19075fc9bb93e4a902215e21c7b9aba0749909775"
LIKING = (
    "Extremely dislike",
    "Slightly dislike",
    "Undecided",
    "Slightly like",
    "Extremely like",
)
SATISFACTION = (
    "Extremely dissatisfied",
    "Slightly dissatisfied",
    "Undecided",
    "Slightly satisfied",
    "Extremely satisfied",
)


def bind(week):
    root = week.parent / "readers/data/casino"
    require_pin(root / "intake.json", INTAKE)
    proof = lane.read(root / "intake.json")
    name = "data/casino.json"
    require_pin(root / name, proof["files"][name])
    source = json.loads((root / name).read_bytes())
    counts = Counter()
    for d in source:
        check(week)
        people = d["participant_info"]
        if set(people) != {"mturk_agent_1", "mturk_agent_2"}:
            raise ValueError("CaSiNo dialogue roles differ")
        complete = []
        for role in ("mturk_agent_1", "mturk_agent_2"):
            out = people[role].get("outcomes", {})
            present = {
                "liking": out.get("opponent_likeness") in LIKING,
                "satisfaction": out.get("satisfaction") in SATISFACTION,
                "points": type(out.get("points_scored")) is int,
            }
            counts.update({k: int(v) for k, v in present.items()})
            complete.append(all(present.values()))
        counts["completeParticipants"] += sum(complete)
        counts["completeDialogues"] += all(complete)
    result = {
        "card": "TP129-binding",
        "intakePin": INTAKE,
        "sourcePin": proof["files"][name],
        "dialogues": len(source),
        "participantPerspectives": 2 * len(source),
        "counts": dict(counts),
        "license": proof["license_as_read"],
        "limit": "The two participants have dialogue-local roles. A single negotiation gives one partner rating.",
    }
    file = week / "cards/TP129-binding/result.json"
    if file.exists():
        if lane.read(file) != result:
            raise ValueError("Saved intake differs")
    else:
        write(file, result)
    return result


def prepare_turns(week):
    """Bind ordinary turns to dialogue-local roles; keep the ratings separate."""
    binding = bind(week)
    if binding["counts"]["completeDialogues"] != binding["dialogues"]:
        raise ValueError("Original outcome binding is incomplete")
    source = week.parent / "readers/data/casino/data/casino.json"
    require_pin(source, binding["sourcePin"])
    dest = week / "leg40/inputs"
    dest.mkdir(exist_ok=True, parents=True)
    data = dest / "q62-turns.jsonl.gz"
    temp = dest / ("q62-turns-" + str(time.time_ns()) + ".partial")
    roles = ("mturk_agent_1", "mturk_agent_2")
    n, seen = 0, set()
    with (
        temp.open("xb") as raw,
        gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as stream,
    ):
        for dialogue, entry in enumerate(json.loads(source.read_bytes())):
            check(week)
            for turn in entry["chat_logs"]:
                if turn["task_data"]:
                    continue
                role = roles.index(turn["id"])
                if not isinstance(turn["text"], str) or not turn["text"].strip():
                    raise ValueError("Empty ordinary negotiation turn")
                stream.write(
                    (
                        json.dumps([dialogue, role, turn["text"]], ensure_ascii=False)
                        + "\n"
                    ).encode()
                )
                seen.add((dialogue, role))
                n += 1
    if len(seen) != binding["participantPerspectives"]:
        raise ValueError("Missing ordinary turns for a participant")
    if data.exists():
        require_pin(data, lane.pin(temp))
        temp.unlink()
    else:
        os.replace(temp, data)
    result = {
        "file": data.name,
        "sha256": lane.pin(data),
        "tp20SourcePin": binding["sourcePin"],
        "bindingPin": lane.pin(week / "cards/TP129-binding/result.json"),
        "dialogues": binding["dialogues"],
        "participants": len(seen),
        "ordinaryTurns": n,
    }
    manifest = dest / "q62-turns.json"
    if manifest.exists():
        if lane.read(manifest) != result:
            raise ValueError("Existing negotiation transfer differs")
    else:
        write(manifest, result)
    return result


if __name__ == "__main__":
    import sys

    run = prepare_turns if sys.argv[2:] == ["--turns"] else bind
    print(json.dumps(run(Path(sys.argv[1]).resolve()), sort_keys=True))
