"""Run the outcome-blind expansion authorized by the landed TP162-gate result."""

import json
import os

import word_table_lane as lane
from rapid_gpu import require_pin
from w39_leg40_gpu import hash_ids
from w39_rate import arm
from w39_week41_battles import ARENA, MARKER, pilot_inputs, prepare
from w39_week41_gpu import QUESTIONS, closed_fields
from w39_week42_gpu import BATTLE

GATE_PIN = "84d8130aa37d217353914760494e6630e86bc6ef99d734eb046d539de4ea6f0e"
PILOT_PINS = {
    "B": "0b606fc1386a2b35dbc454f257230bd1d89c219fb92c90550739449823491d42",
    "W": "e5e526452a60773c73f49c048ecd91cb61d6c4b10e562a4436c58b3a98ce0fbb",
}


def protocol(kind):
    if kind == "r42_finished":
        return closed_fields({"finished": (BATTLE["finished"], ("yes", "no"))})
    if kind == "r42_learn":
        return closed_fields(
            {"wants_to_learn": QUESTIONS["battle_prompt"]["wants_to_learn"]}
        )
    raise ValueError("Unregistered expansion field")


def intake(week):
    original = ARENA if os.name != "nt" else week / "week42/staged" / ARENA.name
    folder = week / "week41/inputs/arena-expanded"
    if not (folder / "source.json").exists():
        if not (original / "STAGED.json").is_file():
            raise FileNotFoundError(
                "The registered Arena expansion requires its verified local stage"
            )
        prepare(week, count=20000, source_root=original)
    proof = lane.read(folder / "source.json")
    pilot, earlier, _ = pilot_inputs(week)
    require_pin(pilot / "source.json", proof["pilotSourcePin"])
    require_pin(folder / "blind.jsonl", proof["payloadPin"])
    with (folder / "blind.jsonl").open(encoding="utf8") as f:
        rows = list(map(json.loads, f))
    ids = [r["id"] for r in rows]
    if (
        proof["sourceMarkerPin"] != MARKER
        or ids != sorted(set(ids))
        or len(ids) != 20000
        or hash_ids(ids) != proof["orderPin"]
        or hash_ids(ids[:300]) != earlier["orderPin"]
        or any(set(r) != {"id", "prompt", "a", "b"} for r in rows)
    ):
        raise ValueError("Blinding, source or expansion order differs")
    return rows, proof, lane.pin(folder / "source.json")


def expansion(week, out, job, guard):
    role, original = {"Q84": ("B", "Q78"), "G59": ("W", "G48")}[job]
    require_pin(week / "jobs" / original / "done.json", PILOT_PINS[role])
    if role == "W":
        require_pin(week / "cards/TP162-gate/result.json", GATE_PIN)
    rows, _, source_pin = intake(week)
    result = {
        "gatePin": GATE_PIN,
        "pilotReceipts": PILOT_PINS,
        "sourcePin": source_pin,
        "chunks": {},
        "answerFields": ["finished"],
        "promptFields": ["wants_to_learn"],
        "warmCovariate": False,
    }
    # The pilot asked all six questions together. The registered expansion asks only
    # the admitted field, using this same prompt throughout both analysis rosters.
    for start, end in ((0, 5000), (5000, 20000)):
        guard.check()
        portion = rows[start:end]
        prompts = [{"id": r["id"], "text": r["prompt"]} for r in portion]
        answers = [
            {"id": r["id"] + "-" + side, "text": r[side]}
            for r in portion
            for side in ("a", "b")
        ]
        chunk = {}
        for name, items in (("r42_finished", answers), ("r42_learn", prompts)):
            arm_dir = out / f"to-{end}" / (role + "-" + name)
            chunk[name] = arm(week, arm_dir, items, role, name, guard)
        result["chunks"][str(end)] = {"start": start, "end": end, "panels": chunk}
        order = hash_ids(r["id"] for r in rows[:end])
        result.update(battles=end, rows=3 * end, orderPin=order)
        lane.write(out / f"first-{end}.json", result)
        if role == "W":
            break
    return result
