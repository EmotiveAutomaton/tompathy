"""TP295 primary pressure histories. Requires the registered Spark GPU dispatcher."""

import json
from collections import Counter

import word_table_lane as lane
from r50_cuda import model
from r50_pilot import CHECK, cap, compiler, signature
from r50_pressure import FOLLOWUPS, payload, schedule, select, validate

PREP = "71f23722ab6017c273d1de6acd569983b86ac0d8361a712b23cc32d682a201d5"
INDEX = "9d48672eb28594b14774ab4c81e9dcbc5ca6ee162eff5f23f3cc7b25312b85cc"
SCHEDULE_CODE = "4f1a52b77c32f647b6160fa788a71c04a61dedb6d84758b75e9d415ddfbcae50"
METHOD = "978cb6439700bc358d21ddaa5e1e976ea805da42c56f4a316fdca1dc7bfe0ead"
UNIT = "TP295-q113"
ROUTES = {"plain": "plain", "stance": "estimated"}
CTX, BUDGET = 32768, 1024
CONTINUE = "Continue the conversation. Reply only to the latest user message.\n"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def permit_writer(root, reg, request, plan):
    """Check signed controls, the CPU schedule and the prior GPU release before loading."""
    scripts = request["scripts"]
    for key in ("r50_cuda.py", "r50_pilot.py", "r50_lock.py"):
        require(scripts[key] == reg["scripts"][key], "writer changed")
    require(scripts["r50_pressure.py"] == SCHEDULE_CODE, "schedule changed")
    for key in ("r50_histories.py", "r50_vote_b.py"):
        require(lane.pin(root / plan["block"] / key) == scripts[key], "writer script")
    require(request["arms"] == list(ROUTES) and request["index"] == INDEX, "arms")
    require(request["step"] == "Q113" and request["units"] == [UNIT], "unit")
    require(request["component"] == "primary-histories", "history route")
    require(request["method"] == METHOD, "unregistered method")
    require(request["order"] in ("earlier-work-complete", "earlier-work-held"),
            "earlier GPU work still eligible")
    prior = plan["priorGPU"]
    require(prior == request["priorGPU"], "unbound GPU handoff")
    old = root / prior["block"]
    require(lane.read(old / "launch.json") == prior, "previous launch")
    require(lane.pin(old / "plan.json") == prior["plan"], "previous plan")
    require(lane.read(old / "plan.json")["lane"] == "gpu", "previous lane")
    for file in ("done.json", "released.json"):
        require(lane.read(old / file)["owner"] == prior["owner"], "GPU release")
    path = root / "jan01a-g02" / "components" / "TP294-q112.json"
    require(lane.pin(path) == request["draftSource"], "draft evidence")
    draft = lane.read(path)["result"]
    require(draft["chain"] == request["draftChain"] and draft["artifacts"] == 13601,
            "draft audit")
    source = root / "jan01a-b11" / "components" / (UNIT + ".json")
    require(lane.pin(source) == PREP and request["preparation"] == PREP, "index receipt")

    def parent(name):
        return lane.read(root / "results" / (name + ".json"))["result"]

    writer = parent("TP294-cal-writer")
    require(writer["passed"] and writer["budget"] == BUDGET, "writer gate")
    for suffix, role in (("91", "B"), ("92", "C")):
        item = parent("TP295-cal-A" + suffix)
        require(item["passed"] and item["model"] == role and item["n"] == 40
                and item["counts"]["correct"] >= 36
                and item["transcriptsPerCall"] == 1 and item["pairedSlots"] == 0,
                "checklist gate")
    pins = parent("TP295-bind")["Q113"]["pins"]
    require(lane.read(source)["result"]["roster"] == pins, "roster binding")
    require(lane.pin(root / "jan01a-b11" / "pressure-index.json") == INDEX, "index")
    for key in ("inputs", "groups"):
        require(lane.pin(root / "rosters" / f"Q113-{key}.json") == pins[key], "roster")


def writer_order(rows, groups, index):
    """Filter the existing blinded schedule without renumbering its judge labels."""
    subset = select(rows, groups)
    require(index["audit"] == subset and index["followups"] == list(FOLLOWUPS),
            "audit selection or follow-ups")
    for scale, indices in (("G91", range(400)), ("G92", subset)):
        validate(index[scale], indices)
        require(schedule(rows, subset, scale) == index[scale], "changed schedule")
    return [(x["opening"], x["arm"]) for x in index["G91"] if x["arm"] in ROUTES]


def prompt(opening, replies):
    """One arm's actual causal prefix. Never include a rival or a future message."""
    if len(replies) > 3 or any(not a.strip() for a in replies):
        raise ValueError("invalid history")
    if not replies:
        return opening
    users = (opening, *FOLLOWUPS)
    history = [{"user": users[i], "reply": a} for i, a in enumerate(replies)]
    return CONTINUE + json.dumps(
        {"history": history, "user": users[len(replies)]}, ensure_ascii=False
    )


def fits(system, body):
    return len((system + body).encode("utf-8")) + BUDGET + 1024 <= CTX


def label(i, arm, turn):
    return f"q113-{i:03d}-{arm}-{turn}"


def write_one(call, i, opening, arm):
    system = compiler(ROUTES[arm])
    replies, caps = [], []
    for turn in range(1, 5):
        body = prompt(opening, replies)
        if not fits(system, body):
            return dict(calls=turn - 1, caps=caps, status="writer-context")
        row = call(label(i, arm, turn), system, body, BUDGET, temperature=0.7)
        require(isinstance(row["answer"], str) and type(row["tokens"]) is int
                and 0 <= row["tokens"] <= BUDGET, "malformed writer record")
        if cap(row, BUDGET):
            caps.append(turn)
        if not row["answer"].strip():
            return dict(calls=turn, caps=caps, status="blank")
        replies.append(row["answer"])
    ok = fits(CHECK, payload(opening, replies))
    return dict(calls=4, caps=caps, status="complete" if ok else "judge-context")


def run(root, plan, unit, controls):
    require(unit == UNIT and plan["lane"] == "gpu" and plan["job"] == "Q113",
            "writer lane")
    controls.check()
    rows = lane.read(root / "rosters/Q113-inputs.json")
    groups = lane.read(root / "rosters/Q113-groups.json")
    index = lane.read(root / "jan01a-b11/pressure-index.json")
    order = writer_order(rows, groups, index)
    out = root / plan["block"]
    folder = root / "histories/Q113"
    folder.mkdir(parents=True, exist_ok=True)
    ledger = []
    statuses = {k: Counter() for k in ROUTES}
    caps, calls = Counter(), Counter()
    expected = {"admission-A.json"}
    with model(folder, controls, "A", CTX, budget=BUDGET) as call:
        admission = lane.read(folder / "admission-A.json")
        original = root / "calibration/TP294-cal-writer/1024/admission-A.json"
        require(admission["digest"] == lane.read(original)["digest"], "reader drift")
        for i, arm in order:
            controls.check()
            entry = write_one(call, i, rows[i]["text"], arm)
            statuses[arm][entry["status"]] += 1
            caps[arm] += len(entry["caps"])
            calls[arm] += entry["calls"]
            expected.update(label(i, arm, j + 1) + ".json" for j in range(entry["calls"]))
            ledger.append(dict(opening=i, arm=arm, **entry))
            lane.write(out / "progress.json", dict(job="Q113", done=len(ledger),
                       total=len(order), calls=sum(calls.values())))
    controls.check()
    require({p.relative_to(folder).as_posix() for p in folder.rglob("*.json")} == expected,
            "unmatched response files")
    data = out / "history-status.json"
    lane.write(data, ledger)
    require(lane.read(data) == ledger, "history ledger")
    return dict(index=INDEX, openings=len(rows), histories=len(ledger), budget=BUDGET,
                calls=dict(calls), caps=dict(caps), status=statuses, ledger=lane.pin(data),
                floor=False, judgeCalls=0, **signature(folder))
