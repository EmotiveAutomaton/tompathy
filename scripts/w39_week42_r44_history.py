"""TP196 binding only. Inspect the completed local decision ledger without dereferencing text."""
import hashlib
import json
from collections import Counter

import word_table_lane as lane


def history(week, check):
    import pyarrow.parquet as pq

    root = week.parent/"readers/tp19-b"
    folder = root/"ledger/batches"
    intake = lane.read(root/"intake.json")
    if intake["sessions"] != 1436 or intake["rosterPin"] != "b6527b4c90cc830383f6c7562c7e24dd99c327581350603e144c202e9292a8d1":
        raise ValueError("Different retained public CoAuthor ledger")
    keys, people, sessions, prompts = set(), set(), set(), set()
    actions, selection = Counter(), Counter()
    pins = hashlib.sha256()
    for i, path in enumerate(sorted(folder.glob("*/Decision.parquet"))):
        if i % 25 == 0:
            check()
        pins.update(bytes.fromhex(lane.pin(path)))
        col = pq.read_table(path, columns=["payload"], use_threads=False).column("payload")
        for item in col:
            d = json.loads(item.as_py())
            c = d["context"]
            if d["decision_id"] in keys:
                raise ValueError("Duplicate decision")
            keys.add(d["decision_id"])
            people.add(d["maker_id"])
            sessions.add(d["session_id"])
            prompts.add(c["prompt_id"])
            actions[d["action"]] += 1
            ix = c["matched_option_indices"]
            if not ix:
                selection["no matched insertion"] += 1
            elif len(ix) > 1:
                selection["multiple matching alternatives"] += 1
            elif d["taken"] is None:
                selection["one match, no trusted logged choice"] += 1
            else:
                selection["one match and logged choice"] += 1
    if not keys or len(keys) != sum(actions.values()):
        raise ValueError("Empty or inconsistent decisions")
    return dict(ledgerPin=pins.hexdigest(), intakePin=lane.pin(root/"intake.json"),
                sessionsCompiled=intake["sessions"], sessionsWithDecisions=len(sessions),
                writers=len(people), prompts=len(prompts), decisions=len(keys), actions=dict(actions),
                indexStatus=dict(selection), matchedStage14TargetRoster=False,
                limit="TP19 retains insertion matches. This is not a certified crosswalk to the original Stage 14 target keys or a verified corrected history panel.")
