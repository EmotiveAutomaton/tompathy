"""TP282. Verify saved Q108 dialogues locally on Spark. No model or service calls."""

from collections import Counter
from pathlib import Path

import numpy as np
import r48_arena as arena
import r48_gpu as gpu
import r48_interaction as dialog
import r48_roster as roster
import word_table_lane as lane
from r48_lock import seed
from r48_select import fixed

ARMS = ("direct", "entropy", "signpost", "forage")
SIZES = {
    "Lost": 150,
    "complete": 60,
    "missing": 60,
    "Community": 60,
    "S3": 30,
    "PRISM": 30,
    "XS": 60,
}
STAGES = {"initial": 1860, "user": 1860, "finish": 1920, "grade": 1020}
FIELDS = (
    "success",
    "interruption",
    "question",
    "fork",
    "badFork",
    "limited",
    "disclosed",
)


def request_pin(model, label, system, prompt, budget, fmt=None):
    opts = dict(
        gpu.OPTIONS, num_predict=budget, seed=seed("reader:" + label) % 2147483647
    )
    raw = {
        "model": model,
        "system": system,
        "prompt": prompt,
        "think": False,
        "stream": False,
        "keep_alive": "10m",
        "options": opts,
    }
    if fmt:
        raw["format"] = fmt
    return gpu.hash_json(raw)


def replay(folder, tasks, refs, result, check):
    """Bind each of the four chains, including public replies, mirrored grades and repeats."""
    calls = {stage: [] for stage in STAGES}
    blanks, capped, invalid = Counter(), Counter(), Counter()

    def saved(label, *args):
        phase = label.split("-")[0]
        model, pin = lane.A if phase in ("initial", "finish") else lane.B
        file = folder / (label + ".json")
        row = lane.read(file)
        assert row["model"] == pin and row["request"] == request_pin(
            model, label, *args
        )
        calls[phase].append(lane.pin(file))
        blanks[phase] += int(not row["answer"].strip())
        capped[phase] += int(row["reason"] != "stop")
        return row

    primary, secondary, decisions = [], [], []
    for i, (uid, text, policies) in enumerate(tasks):
        if i % 5 == 0:
            check()
        trap = i >= 450
        keys = ("forage", "ablate") if trap else ARMS
        assert set(policies) == set(keys)
        initial, replies, finish = {}, {}, {}
        order = sorted(keys, key=lambda k: seed("Q108:" + uid + k))
        for k in order:
            if k == "ablate":
                continue
            stamp = f"{i:04d}-{k}"
            initial[k] = saved(
                "initial-" + stamp,
                gpu.BASE + " " + dialog.INITIAL[policies[k]],
                text,
                192,
            )
            first = initial[k]["answer"]
            options = dialog.allowed(first, refs[uid], roster.reveal)
            public, valid = dialog.user_reply(saved, "user-" + stamp, first, options)
            assert lane.read(folder / f"public-{stamp}.json") == {
                "reply": public,
                "valid": valid,
            }
            assert public == dialog.NEUTRAL or (valid and options == [public])
            invalid["user"] += int(not valid)
            replies[k] = public
        if trap:
            initial["ablate"] = initial["forage"]
            replies["ablate"] = replies["forage"]
        transcripts = {}
        for k in order:
            first = initial[k]["answer"]
            prompt = dialog.pack({"request": text, "first": first, "reply": replies[k]})
            system = (
                gpu.BASE
                + " "
                + dialog.FINISH
                + (dialog.VERIFY if k == "forage" else "")
            )
            finish[k] = saved(f"finish-{i:04d}-{k}", system, prompt, 192)
            transcripts[k] = [first, replies[k], finish[k]["answer"]]
        wins, bad = dialog.mirror(
            saved, f"grade-{i:04d}-", uid, text, refs[uid], transcripts
        )
        invalid["grade"] += bad
        decision = folder / f"decision-{i:04d}.json"
        decisions.append(lane.pin(decision))
        observed = {}
        values = []
        for k in keys:
            first = initial[k]["answer"]
            question = dialog.question(first)
            mode = policies[k]
            interrupted = int(bool(question) or mode in ("ask", "fork"))
            malformed = mode == "fork" and not (
                0 < len(question.split()) < 15
                and " or " in question.lower()
                and question.strip() == first.strip()
            )
            observed[k] = {
                "success": wins[k],
                "interrupt": interrupted,
                "actualQuestion": bool(question),
                "route": mode,
                "badFork": malformed,
            }
            limited = any(s[k]["reason"] != "stop" for s in (initial, finish))
            values.append(
                [
                    wins[k],
                    interrupted,
                    bool(question),
                    mode == "fork",
                    malformed,
                    limited,
                    replies[k] != dialog.NEUTRAL,
                ]
            )
        assert lane.read(decision) == {"arms": observed, "trap": trap, "invalid": bad}
        (secondary if trap else primary).append(values)
    assert gpu.hash_json(decisions) == result["decisions"]
    for stage, phase in zip(STAGES, result["phases"], strict=True):
        assert phase["stage"] == stage and phase["done"] == phase["total"] == len(tasks)
        assert phase["calls"] == len(calls[stage]) == STAGES[stage]
        assert phase["chain"] == gpu.hash_json(calls[stage])
        assert (phase["blank"], phase["capped"], phase["invalid"]) == (
            blanks[stage],
            capped[stage],
            invalid[stage],
        )
    return np.array(primary, dtype=np.int8), np.array(secondary, dtype=np.int8)


def compare(primary, slots, check):
    """Fixed policies. Resample whole openings jointly across rivals and costs."""
    assert primary.shape == (450, 4, len(FIELDS)) and Counter(slots) == SIZES
    assert np.isin(primary, [0, 1]).all()
    success, interruption = primary[:, :, :2].astype(float).transpose(2, 0, 1)
    complete = np.isin(slots, ["complete", "XS"])
    assert complete.sum() == 120
    costs = np.array([0.05, 0, 0.10])
    net = success[:, :, None] - interruption[:, :, None] * costs
    paired = net[:, 3:, :] - net[:, :3, :]
    gain = paired.mean(axis=0)
    rng = np.random.default_rng(seed("TP282-bootstrap:openings"))
    draws = []
    for _ in range(40):
        check()
        ids = rng.integers(0, len(primary), size=(50, len(primary)))
        draws.append(paired[ids].mean(1))
    draws = np.concatenate(draws)
    lo, hi = np.quantile(draws, [0.025, 0.975], axis=0)
    p = (1 + (draws - gain >= gain - 1e-12).sum(0)) / 2001
    clean = []
    for k in range(3):
        use = ~primary[:, [k, 3], FIELDS.index("limited")].any(axis=1)
        clean.append(
            {
                "n": int(use.sum()),
                "gain": float(paired[use, k, 0].mean()) if use.any() else None,
            }
        )
    counts = interruption[complete].sum(axis=0).astype(int)
    return {
        "arms": list(ARMS),
        "fields": list(FIELDS),
        "totals": primary.sum(0).tolist(),
        "slotTotals": {s: primary[slots == s].sum(0).tolist() for s in SIZES},
        "sizes": SIZES,
        "completeInterruptions": counts.tolist(),
        "completeN": int(complete.sum()),
        "prices": costs.tolist(),
        "means": net.mean(0).tolist(),
        "gain": gain.tolist(),
        "lower": lo.tolist(),
        "upper": hi.tolist(),
        "p": p.tolist(),
        "rawJointP": float(p[:, 0].max()),
        "uncensoredPairs": clean,
        "clearsBeforeHolm": bool(
            gain[:, 0].min() >= 0.03 - 1e-12
            and lo[:, 0].min() > 1e-12
            and counts[-1] <= 3
        ),
        "clearsForecast": bool(gain[:, 0].min() >= 0.04 - 1e-12 and counts[-1] <= 3),
    }


def traps(rows):
    assert rows.shape == (60, 2, len(FIELDS)) and np.isin(rows, [0, 1]).all()
    assert np.array_equal(rows[:, 0, 1:5], rows[:, 1, 1:5])
    assert np.array_equal(rows[:, 0, 6], rows[:, 1, 6])

    def summary(use):
        counts = rows[use, :, 0].sum(0)
        return {
            "n": int(use.sum()),
            "success": counts.tolist(),
            "gain": float((counts[0] - counts[1]) / use.sum()) if use.any() else None,
        }

    # Lost has omitted constraints. A lack of a question is only a proxy for premature action.
    interrupted = rows[:, 0, 1].astype(bool)
    return {
        "arms": ["forage", "ablate"],
        "all": summary(np.ones(60, bool)),
        "noRequest": summary(~interrupted),
        "interrupted": summary(interrupted),
        "actualQuestions": int(rows[:, 0, 2].sum()),
        "withClue": int(rows[:, 0, 6].sum()),
        "uncensored": summary(~rows[:, :, 5].any(axis=1)),
    }


def run(root, plan, unit, check):
    assert plan["step"] == "score-108"
    path = root / "Q108-assessment.npz"
    if unit == "TP282-ext-traps":
        prev = root / "results/TP282-arena-gpu.json"
        record = lane.read(prev)
        assert record["block"] == plan["block"] and record["result"][
            "forecast"
        ] == lane.pin(path)
        with np.load(path, allow_pickle=False) as a:
            return dict(parent=lane.pin(prev), **traps(a["secondary"]))
    assert unit == "TP282-arena-gpu"
    parent = root / plan["previousBlock"]
    component = parent / "components/TP282-arena-gpu.json"
    assert lane.pin(component) == plan["previousGPU"]
    row = lane.read(component)
    assert (
        row["owner"]
        == lane.read(parent / "done.json")["owner"]
        == lane.read(parent / "released.json")["owner"]
    )
    assert row["plan"] == lane.pin(parent / "plan.json")
    original = lane.read(parent / "plan.json")
    result = row["result"]
    assert result["released"] and result["analysisPending"]
    folder = root / "Q108"
    assert lane.pin(folder / "protocol.json") == result["protocol"]
    assert original["description"] == plan["description"]
    rows, _ = arena.opening(root, plan, 108)
    pins = lane.read(root / "dec29a-b02/components/TP281-cal.json")["result"]["bank"][
        "rosters"
    ]["108"]["files"]
    assert lane.pin(root / "Q108-reference.json") == pins[1]
    refs = lane.read(root / "Q108-reference.json")
    tasks = dialog.schedule(rows, refs, roster.route)
    assert len({uid for uid, _, _ in tasks[:450]}) == result["rows"] == 450
    assert len({uid for uid, _, _ in tasks[450:]}) == result["traps"] == 60
    assert lane.read(folder / "protocol.json") == {
        "tasks": gpu.hash_json(tasks),
        "roster": pins,
        "writer": lane.A[1],
        "judge": lane.B[1],
        "previous": original["previousGPU"],
        "description": plan["description"],
        "script": lane.pin(Path(dialog.__file__)),
        "model": lane.pin(Path(gpu.__file__)),
        "router": lane.pin(Path(roster.__file__)),
    }
    for role, pin in [("A", lane.A[1]), ("B", lane.B[1])]:
        adm = lane.read(folder / f"admission-{role}.json")
        assert adm["digest"] == pin and adm["size_vram"] >= adm["size"] > 0
    primary, secondary = replay(folder, tasks, refs, result, check)
    slots = np.array([refs[o["id"]]["slot"] for o in rows])
    forecast = fixed(
        path,
        primary=primary,
        secondary=secondary,
        slots=slots,
        tasks=gpu.hash_json(tasks),
        decisions=result["decisions"],
    )
    return dict(
        source=plan["previousGPU"],
        forecast=forecast,
        omitted=result["omitted"],
        phases=result["phases"],
        **compare(primary, slots, check),
    )
