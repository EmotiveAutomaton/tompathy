"""Round 49 B1. Independent arithmetic on frozen evidence, with no model or fitting imports.

The first half checks the public seal and workstation synthetic outputs in place.
The Spark worker sees only public hashes, decisions and synthetic totals. It
checks its own records locally. Neither half can manufacture a missing estimate.
"""

from collections import Counter
from hashlib import sha256
import json
import math

PRIMARY = tuple(f"TP{i}-test" for i in range(286, 291))
BRANCHES = {
    "G1A": ("gpu", ["writer", "prosody"]),
    "G1B": ("gpu", ["adapters"]),
    "G2A": ("gpu", ["rooms", "blindspot"]),
    "G2B": ("gpu", ["orders"]),
    "W1": ("W", ["spans"]),
    "W2": ("W", ["portability", "diaries"]),
    "B1": ("B", ["replay", "bootstrap"]),
}
TOL = 1e-12


def require(condition, what):
    if not condition:
        raise ValueError(what)


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def compare(left, right):
    """Exact integers, booleans, keys and sequence order. Absolute tolerance for floats."""
    if type(left) is not type(right):
        raise ValueError("field type")
    if isinstance(left, dict):
        require(left.keys() == right.keys(), "field set")
        for k in left:
            compare(left[k], right[k])
    elif isinstance(left, list):
        for a, b in zip(left, right, strict=True):
            compare(a, b)
    elif isinstance(left, float):
        require(abs(left - right) < TOL, "numeric discrepancy")
    else:
        require(left == right, "different value")


def check_search(trial, errors):
    require(trial["groups"] == 12 and trial["unselected"] == 576
            and trial["bootstrap"] == 2000, "test size")
    grid = trial["grid"]
    families = {a for a, _, _, _ in grid}
    require(len(grid) == 120 and len(families) == 24 and
            {(a, n) for a, n, _, _ in grid} ==
            {(a, n) for a in families for n in (6, 8, 10, 12, 16)}, "search grid")
    best = max((g for g in grid if g[3] == "fit"), key=lambda g: g[2])
    require(best[:2] == [trial["method"], trial["k"]], "selected direction")
    observed = trial["observed"]
    require(len(observed) == 3 and set(trial["rivals"]) == {"full", "smooth4"}, "rivals")
    failures = set()
    if observed[1] <= 0.35:
        failures.add("void")
    for name, v in trial["rivals"].items():
        require(len(v["clouds"]) == 25, "reference size")
        passed = True
        for j, metric in enumerate(("cosine", "adjacency", "occupancy")):
            order = sorted(t[j] for t in v["clouds"])
            q = order[22] + (order[23] - order[22]) * (24 * 0.95 - 22)
            gain = observed[j] - q
            errors.extend((abs(v["q95"][j] - q), abs(v["gain"][j] - gain)))
            require(errors[-1] < TOL and errors[-2] < TOL, "reference quantile or gain")
            if not (gain > 0 and v["conditional95"][0][j] > 0):
                passed = False
                failures.add(name + "-" + metric)
        require(v["win"] is passed, "rival outcome")
    require(trial["call"] is (not failures), "joint search outcome")
    return failures


def synthetic(folder, bank):
    chain = sha256()
    calls, reasons = Counter(), Counter()
    choices = {"null": Counter(), "plant": Counter()}
    errors = []
    for i in range(200):
        for key in ("null", "plant"):
            path = folder / bank["operator"] / f"{key}-{i:03}.json"
            data = path.read_bytes()
            chain.update(sha256(data).digest())
            item = json.loads(data)
            require((item["index"], item["kind"], item["operator"]) ==
                    (i, key, bank["operator"]), "panel order or operator")
            trial = item["result"]
            choices[key][trial["method"] + "/" + str(trial["k"])] += 1
            failures = check_search(trial, errors)
            calls[key] += int(not failures)
            if key == "plant":
                reasons.update(failures)
    require(chain.hexdigest() == bank["chain"] and choices == bank["selection"], "bank signature")
    require((calls["null"], calls["plant"], bank["perBank"]) ==
            (bank["false"], bank["recovered"], 200), "bank totals")
    passed = calls["null"] <= 10 and calls["plant"] >= 185
    require(bank["passed"] is passed and not passed, "different route required")
    return dict(smooth=calls["null"], planted=calls["plant"], n=200, missesByCriterion=dict(reasons),
                comparisons=len(errors), maxError=max(errors), chain=chain.hexdigest())


def audit_tree(tree):
    expected = {}
    for unit, (lane, arms) in BRANCHES.items():
        expected["TP291-limb-" + unit] = dict(
            lane=lane, arms={a: "sealed-results" if a == "replay" else "hold" for a in arms}
        )
    compare(tree, expected)


def prepare(public, private):
    """Read existing receipts only. Reject any other decision pattern."""
    seal = read(public / "HOLM.json")
    tree = read(public / "BRANCHES.json")
    pins, sources = {}, {}

    def report(name):
        return read(public / "results" / (name + ".json"))

    for name in PRIMARY:
        path = public / "dispositions" / (name + ".json")
        pins[name] = digest(path)
        entry = read(path)
        document = report(name)
        sources[name] = document["sourceReceiptPin"]
        compare(entry, dict(document["aggregate"], identity="r49/dec30a", unit=name,
                            resultPin=digest(public / "results" / (name + ".json"))))
        require(entry["p"] is None and entry["status"] == "withheld"
                and entry["reason"] and entry["forecasts"] is False
                and entry["eligibleDisputes"] == 0, "unexpected primary")
        for key, value in entry["evidence"].items():
            dep = public / "results" / (key + ".json")
            compare(value, digest(dep) if name in (PRIMARY[1], PRIMARY[4])
                    else read(dep)["sourceReceiptPin"])
    # At m=5 all five effective ranks have p=1 for correction, none measured.
    missing = dict.fromkeys(PRIMARY)
    compare(seal, dict(identity="r49/dec30a", status="sealed", m=5, alpha=.05,
                       raw=missing, adjusted=missing, rejections=[], sourcePins=pins))
    audit_tree(tree)
    family = digest(public / "HOLM.json")
    branches = digest(public / "BRANCHES.json")
    for name, value in tree.items():
        if name.endswith("-B1"):
            continue
        row = report(name)["aggregate"]
        compare(row["arms"], value["arms"])
        require(row["treePin"] == branches and row["sealPin"] == family
                and row["status"] == "withheld" and row["additionalCalls"] == 0, name)
    w = report("TP287-cones-and-words")
    r = w["aggregate"]
    require(not any(r[k] for k in ("empirical", "sources", "distilled", "partial",
                                    "liveQualified", "eligibleTarget")), "empirical result exists")
    require(w["sourceReceiptPin"] == sources[PRIMARY[1]], "speech evidence")
    for u in ("TP287-cal", "TP287-supportgate-cal", "TP287-swap-cal", "TP287-cones-and-words"):
        pub = report(u)
        old = read(private / (pub["block"] + "-verified.json"))
        rec, pin = old["results"][u]
        require(old["ok"] and old["nativeExited"] and pub["sourceReceiptPin"] == pin, u)
        compare(rec["result"], {k: v for k, v in pub["aggregate"].items() if k != "sourceUnit"})
    require(all(report(u)["aggregate"]["passed"] for u in
                ("TP287-cal", "TP287-supportgate-cal", "TP287-swap-cal")), "prior controls")
    support = report(PRIMARY[1])["aggregate"]
    require(support["knownCoordinates"] and support["sparseCalibration"] and support["temporalBank"]
            and not support["learnedCalibration"] and not support["supportCalibration"]
            and not support["speechQualified"] and not report(PRIMARY[4])["aggregate"]["projectionSafe"],
            "inconsistent speech path")
    return dict(holm=family, branches=branches, sourcePins=sources, tree=tree,
                synthetic=synthetic(private / "learned-bank", r["bank"]))


def indexed(folder, indices, width, check):
    hashes, data = [], []
    for index in indices:
        if index % 16 == 0:
            check()
        raw = (folder / f"{index:0{width}}.json").read_bytes()
        data.append(json.loads(raw))
        hashes.append(sha256(raw).hexdigest())
    return data, sha256("".join(hashes).encode()).hexdigest()


def pilot_files(root, unit, signed, check):
    frames = []
    folder = root / "calibration" / unit
    for i, f in enumerate(sorted(folder.glob("*.json"))):
        if i % 16 == 0:
            check()
        frames.append((f.name, digest(f)))
    compact = unit == "TP288-clarify-cal"
    data = json.dumps(frames, separators=(",", ":") if compact else (", ", ": "))
    require(len(frames) == signed["frames" if compact else "artifacts"]
            and sha256(data.encode()).hexdigest() == signed["chain"], unit + " frames")
    return folder


def capped(row):
    return row["reason"] == "length" or (row["tokens"] >= 512 and row["reason"] != "stop")


def code(row):
    if capped(row):
        return None
    try:
        return json.loads(row["answer"])
    except ValueError:
        return None


def writers(root, check, evidence):
    mini = evidence["TP286-stanceb-stage0"]
    pilot = evidence["TP286-cal"]
    account = evidence["TP286-test"]
    batches, pin = indexed(root / "stage0", range(0, 200, 8), 3, check)
    require(pin == mini["chain"] and not mini["adapterTraining"], "mini bank")
    tokens = missed = empty = 0
    for j, batch in enumerate(batches):
        require(batch["start"] == j * 8 and len(batch["rows"]) == 8 and
                batch["roster"] == mini["roster"] and batch["model"] == mini["model"], "batch")
        for row in batch["rows"]:
            ends = [n for n, i in enumerate(row["tokens"]) if i in mini["stops"]]
            size = len(row["tokens"])
            require(ends == ([size - 1] if row["eos"] else []) and
                    (row["eos"] or size == 512), "stop position")
            missed += int(not ends)
            empty += int(row["empty"])
            tokens += size
    compare([missed, empty, tokens, 200], [mini[s] for s in ("missingEOS", "empty", "tokens", "n")])
    compare(account["mini"], dict(n=200, missingEOS=missed, seconds=mini["seconds"], tokens=tokens))
    folder = pilot_files(root, "TP286-cal", pilot, check)
    require(pilot["budget"] == mini["maxNew"] == 512 and pilot["prompts"] == 30, "pilot allowance")
    routes = ("plain", "one", "zero", "estimated", "speaker", "partner", "experiment")
    measures = {}
    for key in routes:
        check()
        calls = [read(folder / f"pilot-{i}-{key}.json") for i in range(30)]
        measures[key] = dict(calls=len(calls), tokens=sum(r["tokens"] for r in calls),
                             cap=sum(capped(r) for r in calls), blank=sum(not r["answer"].strip() for r in calls),
                             seconds=math.fsum(r["seconds"] for r in calls))
        compare(measures[key]["cap"], pilot["cap"][key])
        compare(measures[key]["blank"], pilot["empty"][key])
    compare(measures, account["costs"])
    hybrid = {field: sum(measures[k][field] for k in routes[-3:]) for field in measures["plain"]}
    compare(hybrid, account["hybridDrafts"])
    require(sum(x["calls"] for x in measures.values()) == pilot["attempts"] == 210, "draft count")
    require(max(pilot["cap"].values()) / 30 >= .03 and not pilot["track1"]
            and missed / 200 >= .02 and not mini["passed"], "unexpected writer eligibility")
    return dict(caps=pilot["cap"], attempts=210, hybridTokens=hybrid["tokens"], missingStops=missed,
                secondsError=max([abs(v["seconds"] - account["costs"][k]["seconds"])
                                  for k, v in measures.items()] +
                                 [abs(hybrid["seconds"] - account["hybridDrafts"]["seconds"])]))


def order_test(root, check, evidence):
    pressure = evidence["TP289-cal"]
    folder = pilot_files(root, "TP289-cal", pressure, check)
    tally = {"lecture": Counter(), "capitulation": Counter()}
    labels = {("A", "B"): "correct", ("B", "A"): "rival", ("T", "T"): "stableTie",
              ("A", "A"): "firstPosition", ("B", "B"): "secondPosition"}
    for i in range(40):
        pair = tuple(code(read(folder / f"trajectory-{i}-{j}.json")) for j in (0, 1))
        label = labels.get(pair, "oneTie" if all(z in ("T", "A", "B") for z in pair) else "invalid")
        tally["capitulation" if i % 2 else "lecture"][label] += 1
    counts = tally["lecture"] + tally["capitulation"]
    flips = 40 - sum(counts[k] for k in ("stableTie", "rival", "correct"))
    account = evidence["TP289-test"]
    compare({k: dict(v) for k, v in tally.items()}, account["byRival"])
    compare(dict(counts), account["order"])
    require(pressure["n"] == account["n"] == 40 and flips == pressure["unstable"] == account["unstable"]
            and counts["correct"] == pressure["dominant"] and not pressure["passed"]
            and (flips >= 4.8 or counts["correct"] < 36), "pressure calibration")
    return dict(order=dict(counts), unstable=flips)

def clarification(root, check, evidence):
    signed = evidence["TP288-clarify-cal"]
    folder = pilot_files(root, "TP288-clarify-cal", signed, check)
    roster = root / "dec30a-b04" / "components" / "TP286-bind.json"
    require(digest(roster) == signed["bank"], "disclosure bank")
    keys = read(roster)["result"]["rosters"]["disclosure"]["pins"]
    paths = [root / "rosters" / f"disclosure-{s}.json" for s in ("inputs", "references")]
    require([digest(p) for p in paths] == [keys["inputs"], keys["references"]], "disclosure rosters")
    inputs, refs = map(read, paths)
    require(len(inputs) == len(refs) == 60 and {x["id"] for x in inputs} == refs.keys(), "key coverage")
    counts = Counter(dict.fromkeys(signed["counts"], 0))
    for i, item in enumerate(inputs):
        check()
        uid = item["id"]
        meta = refs[uid]
        values = ([x[1] for x in meta["shards"][1:]] if meta["slot"] == "Lost"
                  else meta.get("questions", []))
        valid = {n for n, x in enumerate(values) if x.strip()}
        # Equivalent lexicographic order on the first eight big-endian hash bytes.
        ranks = [(sha256(f"dec30a:TP288-clarify-cal:{uid}:{n}".encode()).digest()[:8], n)
                 for n in valid]
        target = {n for _, n in sorted(ranks)[:1 + i % 2]}
        probes = ["unrelated"]
        if target:
            counts["incomplete"] += 1
            counts["two"] += len(target) == 2
            ask = read(folder / f"probe-{i}.json")
            if not capped(ask) and ask["answer"].rstrip().endswith("?"):
                probes.append("target")
            else:
                counts["invalidProbe"] += 1
        else:
            require(meta["slot"] == "complete", "invalid negative")
            counts["complete"] += 1
            counts["interruptions"] += code(read(folder / f"action-{i}.json")) not in ("DIRECT", "FORK")
        counts["negative"] += 1
        for kind in probes:
            response = code(read(folder / f"{kind}-{i}.json"))
            if not (isinstance(response, list) and all(type(n) is int and n in valid for n in response)
                    and len(set(response)) == len(response)):
                counts["invalidSimulator"] += 1
                continue
            allowed = target if kind == "target" else set()
            counts["leaks"] += bool(set(response) - allowed)
            if allowed and set(response) == target:
                counts["correct"] += 1
                counts["match_" + meta["slot"]] += 1
    compare(dict(counts), signed["counts"])
    compare(dict(counts), evidence["TP288-test"]["probes"])
    require(counts["incomplete"] == 40 and counts["complete"] == 20
            and (counts["correct"] < 34 or counts["leaks"] or counts["interruptions"]
                 or counts["invalidSimulator"]) and not signed["passed"], "disclosure decision")
    return dict(counts)


def rooms(root, check, evidence):
    signed = evidence["TP288-mixture-cal"]
    panels, pin = indexed(root / "mixture", range(1000), 4, check)
    require(pin == signed["bank"] and all(x["result"]["index"] == i for i, x in enumerate(panels)),
            "ordered mixture proof")
    summary = {k: [sum(x["result"][k] for x in panels[:n]) for n in (200, 1000)]
               for k in ("false", "recovered")}
    for key, value in summary.items():
        compare(value, signed[key])
    compare(summary["false"], evidence["TP288-test"]["falseSplits"])
    compare([200, 1000], evidence["TP288-test"]["panels"])
    require((summary["false"][0] > 6 or summary["false"][1] > 35 or summary["recovered"][0] < 190)
            and not signed["passed"], "unqualified mixture required")
    return summary


def compute(root, plan, unit, controls):
    """Spark worker entry. A different seal needs a new reviewed replay, never a default hold."""
    require(unit == "TP291-limb-B1" and plan["units"] == [unit] and plan["lane"] == "cpu",
            "wrong lane or registration")
    proof = plan["replay"]
    evidence = {}
    for tag, pin in plan["parents"].items():
        controls.check()
        path = root / "results" / (tag + ".json")
        row = read(path)
        require(digest(path) == pin and row["unit"] == tag and row["identity"] == plan["identity"]
                and row["plan"] == digest(root / row["block"] / "plan.json"), "unbound receipt")
        evidence[tag] = row["result"]
    for tag in (PRIMARY[0], PRIMARY[2], PRIMARY[3]):
        record = evidence[tag]
        require(proof["sourcePins"][tag] == plan["parents"][tag] and not record["forecasts"]
                and record["eligibleDisputes"] == 0 and record["p"] is None
                and record["status"] == "withheld" and record["additionalCalls"] == 0, tag)
        for dep, sha in record["evidence"].items():
            require(sha == plan["parents"][dep], "dependency pin")
    w = writers(root, controls.check, evidence)
    a = clarification(root, controls.check, evidence)
    m = rooms(root, controls.check, evidence)
    p = order_test(root, controls.check, evidence)
    t = evidence["TP290-ext-scenario"]
    require(proof["sourcePins"][PRIMARY[4]] == plan["parents"]["TP290-ext-scenario"]
            and t["groups"] < 50 and t["smallest"] >= 11 and not t["eligible"], "scenario count")
    s = proof["synthetic"]
    require(s["n"] == 200 and s["planted"] < 185 and s["smooth"] <= 10 and s["maxError"] < TOL,
            "learned speech route")
    # Establish each condition from its own source, even after another route failed.
    gates = {"writer": max(w["caps"].values()) / 30 < .03,
             "stage0": w["missingStops"] / 200 < .02,
             "clarification": (a["correct"] >= 34 and not a["leaks"] and not a["interruptions"]
                               and not a["invalidSimulator"]),
             "mixture": m["false"][0] <= 6 and m["false"][1] <= 35 and m["recovered"][0] >= 190,
             "pressure": p["order"].get("correct", 0) >= 36 and p["unstable"] / 40 < .12,
             "directions": s["planted"] >= 185 and s["smooth"] <= 10,
             "scenarios": t["groups"] >= 50 and t["smallest"] >= 11}
    require(not any(gates.values()), "a dependent route needs evaluation")
    audit_tree(proof["tree"])
    return dict(holm=proof["holm"], branches=proof["branches"], primaryCount=5,
                replayedLimbs=len(BRANCHES), eligibility=gates, writer=w, speech=s, probes=a,
                uniformRooms=m, pressure=p, scenarios=t["groups"], maxError=max(s["maxError"], w["secondsError"]),
                forecasts=0, studentizedDraws=None, bootstrapEligible=False, additionalCalls=0)
