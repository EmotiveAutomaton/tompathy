"""Weekend B. Bind independent units to the existing weekly runner and resource gates."""

import argparse
import hashlib
import json
import os
import subprocess
import time
from pathlib import Path

import word_table_lane as lane
from w39_lock import END, Park, check

PACKET = "TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md"
PIN = "9e8e8387b390265c1b700878402df98f6ac2827a422f9db01121f3f630aaa334"
REG = "abe1d20e55f4d46c064bac7b5ce01db9f53f1104"
FREEZE = 1797775200
DRAIN = 1797780600
DUE = 1797786000
ROSTER = "b6527b4c90cc830383f6c7562c7e24dd99c327581350603e144c202e9292a8d1"
HOLD = "fd8e24d6c6d7c93e7748bd8c19f43a2b1434bd699a16c8a4ff68cbb5d5a3170e"
CACHE = "week42/dec18b"
PUBLIC = "docs/exchange/r42/dec18b"
JOBS = {
    "G68": "W-frozen",
    "G69": "W-menu",
    "G70": "W-risk",
    "G71": "W-control",
    "G72": "W-transfer",
    "Q94": "B-vote",
    "Q95": "B-direct",
    "Q96": "B-policy",
    "Q97": "B-transfer",
}
UNITS = {
    "TP213": "inventory prefix mirror budget known resolution",
    "TP214": "audit floor contest cross",
    "TP215": "bind six retain depth augment joint",
    "TP216": "made corner visible transfer replication interaction cost",
    "TP217": "source regimes hidden hazard",
    "TP218": "anchor shift online grid",
    "TP219": "practice removal correction portability",
    "TP220": "editor replay layout",
    "TP221": "tasks transfer reversal",
    "TP222": "optimizer factorial expand power human stop",
    "TP223": "table",
}
KNOWN = {k + "-" + u for k, s in UNITS.items() for u in s.split()}
RUNTIME = {"TP215-bind": 5400, "G68": 1190, "G69": 900, "TP222-factorial": 1800}
RUNTIME.update({"G70": 900, "G71": 900, "G72": 900})


def digest(obj):
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()
    ).hexdigest()


def cutoff(start, seconds=0, now=None):
    t = time.time() if now is None else now
    if t >= DRAIN or (start and (t >= FREEZE or t + seconds + 120 >= DRAIN)):
        raise Park("Weekend B local cutoff")


def routes(name):
    if name not in KNOWN:
        raise ValueError("Unknown weekend unit: " + name)
    if name in ("TP217-hazard", "TP219-portability"):
        from w39_dec18b_reversals import run

        return run
    if name in ("TP217-hidden", "TP219-correction", "TP221-reversal", "TP222-stop"):
        from w39_dec18b_stress import run

        return run
    if name in ("TP213-resolution", "TP220-layout", "TP216-cost"):
        from w39_dec18b_reserve import run

        return run
    if name == "TP215-joint":
        from w39_dec18b_joint import run

        return run
    if name in ("TP215-augment", "TP216-replication", "TP216-interaction"):
        from w39_dec18b_augment import run

        return run
    if name in ("TP220-replay", "TP216-visible"):
        from w39_dec18b_trace import run

        return run
    if name in ("TP216-corner", "TP216-transfer", "TP219-removal"):
        from w39_dec18b_roles import run

        return run
    if name == "TP218-grid":
        from w39_dec18b_grid import run

        return run
    if name == "TP215-bind":
        from w39_dec18b_menu import bind

        return bind
    if name == "TP215-depth":
        from w39_dec18b_depth import run

        return run
    if name in ("TP213-prefix", "TP213-mirror", "TP220-editor"):
        from w39_dec18b_prefix import run

        return run
    if name in (
        "TP215-six",
        "TP215-retain",
        "TP214-floor",
        "TP214-audit",
        "TP214-contest",
        "TP214-cross",
    ):
        from w39_dec18b_selector import run

        return run
    if name in (
        "TP217-source",
        "TP217-regimes",
        "TP218-anchor",
        "TP218-shift",
        "TP218-online",
        "TP222-optimizer",
        "TP213-known",
    ):
        from w39_dec18b_math import run

        return run
    from w39_dec18b_world import run

    return run


def verify_inputs(pins):
    for path, pin in pins.items():
        if lane.pin(Path(path)) != pin:
            raise ValueError("Input digest changed")


def authorize(week, block, name):
    device = "gpu" if name in JOBS else "cpu"
    expected = ("workstation" if os.name == "nt" else "spark") + "_" + device
    if (
        block.name != expected
        or block.parent.parent.resolve() != (week / "week42/blocks").resolve()
    ):
        raise ValueError("Wrong host or lane")
    q = block.parent / (block.name + ".json")
    stamp = lane.read(block.parent / "armed.json")
    if stamp["registeredCommit"] != REG or stamp["queues"][expected] != lane.pin(q):
        raise ValueError("Stale permit")
    plan = lane.read(q)
    unit = next(u for u in plan["units"] if u["id"] == name)
    if (
        plan["lane"] != expected
        or plan["block"] != int(block.parent.name)
        or unit["packetPin"] != PIN
        or unit["park"] != DRAIN
    ):
        raise ValueError("Permit scope")
    if (
        Path(__file__).resolve().parents[1] != Path(plan["cwd"]).resolve()
        or lane.pin(__file__) != plan["code"]["scripts/w39_dec18b.py"]
    ):
        raise ValueError("Snapshot")
    if Path(unit["expected"][0]).exists():
        raise ValueError("Terminal output exists")
    verify_inputs(unit["inputPins"])
    cutoff(True, unit["maxSeconds"])
    return unit


def execute(week, name, guard):
    block = Path(os.environ["W39_BLOCK_DIR"])
    u = authorize(week, block, name)
    op = routes(name)
    start = time.monotonic()

    def safe():
        guard()
        cutoff(False)
        if time.monotonic() - start >= u["maxSeconds"]:
            raise Park("Unit budget")

    safe()
    dest = week / "cards" / name
    dest.mkdir(parents=True, exist_ok=True)
    result = op(week, name, dest, safe)
    safe()
    result.update(
        unit=name,
        packetPin=PIN,
        seconds=time.monotonic() - start,
        registration=REG,
        planPin=digest(u),
    )
    json.dumps(result, allow_nan=False)
    lane.write(dest / "result.json", result)
    return 0


def arm(number, label, names):
    import w39_register as reg
    from w39_leg40_block import dump, launch
    from w39_runner import verify

    wk = reg.WEEK
    check(wk)
    if (
        lane.pin(reg.ROOT / PACKET) != PIN
        or hashlib.sha256(
            subprocess.check_output(["git", "show", REG + ":" + PACKET])
        ).hexdigest()
        != PIN
    ):
        raise ValueError("Registration")
    host, device = label.split("_")
    if (
        host not in ["workstation", "spark"]
        or device not in ["cpu", "gpu"]
        or not names
        or len(names) != len(set(names))
    ):
        raise ValueError("Lane or units")
    cutoff(True, sum(RUNTIME.get(n, 600) for n in names))
    folder = wk / f"week42/blocks/{number}"
    public = reg.ROOT / PUBLIC / f"block-{number}"
    if (folder / "armed.json").exists() or number < 135:
        raise ValueError("Used block")
    remote = host == "spark"
    if remote:
        if device == "gpu":
            raise ValueError("Inherited Spark order outstanding")
        for p in [
            *reg.ROOT.glob("scripts/w39_dec18b*.py"),
            reg.ROOT / "scripts/w39_week42.py",
        ]:
            if subprocess.check_output(
                ["git", "show", "HEAD:" + p.relative_to(reg.ROOT).as_posix()]
            ) != p.read_bytes().replace(b"\r\n", b"\n"):
                raise ValueError("Uncommitted Spark source")
    reg.freeze(4200 + number, public, hosts=(host,), draft=True)
    plan = reg.build(label, PIN, None, 4200 + number, public, draft=True)
    code = lane.read(public / (host + "-code.json"))
    plan["code"].update(
        {k: v for k, v in code.items() if k.startswith("scripts/w39_dec18b")}
    )
    base = plan["week"]
    plan.update(
        units=[],
        block=number,
        weekendPin=PIN,
        state_dir=f"{base}/week42/blocks/{number}/{label}",
    )
    exe = (
        "/home/agent/venvs/engine/bin/python"
        if remote
        else (wk.parent / "readers-venv/Scripts/python.exe").as_posix()
    )
    driver = "scripts/w39_cpu.py" if device == "cpu" else "scripts/w39_dec18b_gpu.py"
    for name in names:
        refs = []
        if device == "cpu":
            routes(name)
            args = ["card42", name]
            target = f"cards/{name}/result.json"
            if name in ("TP213-resolution", "TP220-layout"):
                refs = ["../../docs/exchange/r42/dec18b/RESERVE.md"]
                if name == "TP213-resolution":
                    refs += [
                        "cards/TP215-bind/menus.jsonl",
                        "cards/TP215-bind/result.json",
                        "cards/TP215-joint/result.json",
                        "cards/TP215-joint/joint.npz",
                    ]
                else:
                    refs += [
                        "../../research/dec18b/cases.json",
                        "jobs/G69/done.json",
                        "jobs/G69/predictions.npz",
                    ]
            if name == "TP215-bind":
                refs = [
                    "../bench/two-day-input-config.json",
                    "../readers/tp19-b/intake.json",
                    "../../docs/exchange/r42/block-91/results/TP196-bind.json",
                ]
            if name in ("TP215-six", "TP215-retain", "TP215-depth", "TP220-replay"):
                refs = ["cards/TP215-bind/result.json", "cards/TP215-bind/menus.jsonl"]
                if name == "TP215-depth":
                    refs += [
                        "cards/TP215-six/result.json",
                        "../../docs/exchange/r42/dec18b/HISTORY.md",
                    ]
            if name == "TP220-editor":
                refs = ["../../research/dec18b/cases.json"]
            if name in (
                "TP220-replay",
                "TP216-visible",
                "TP215-augment",
                "TP215-joint",
            ):
                refs = [
                    "cards/TP215-bind/result.json",
                    "cards/TP215-bind/menus.jsonl",
                    "../../research/dec18b/cases.json",
                    "jobs/G68/done.json",
                    "../../docs/exchange/r42/dec18b/SECOND_BLOCK.md",
                ]
            if name == "TP215-joint":
                refs += [
                    "cards/TP215-augment/result.json",
                    "jobs/G72/done.json",
                    "../../docs/exchange/r42/dec18b/JOINT.md",
                ]
            if name == "TP215-augment":
                refs += [
                    "cards/TP215-six/result.json",
                    "cards/TP215-six/paired.npz",
                    "../../docs/exchange/r42/dec18b/AUGMENT.md",
                ]
            if name == "TP220-replay":
                refs += [
                    "jobs/G69/done.json",
                    "jobs/G69/predictions.npz",
                    "cards/TP215-six/result.json",
                    "cards/TP215-six/paired.npz",
                ]
        else:
            from w39_dec18b_gpu import inputs

            refs = inputs(wk, name)
            args = [name]
            target = f"jobs/{name}/done.json"
        if remote and refs:
            raise ValueError("No source copy")
        if not remote and (wk / target).exists():
            raise ValueError("Terminal output exists")
        pins = {base + "/" + p: lane.pin(wk / p) for p in refs}
        plan["units"].append(
            {
                "id": name,
                "cmd": [exe, "-B", driver, base, *args],
                "cwd": plan["cwd"],
                "script": driver,
                "scriptPin": code[driver],
                "needs": [],
                "expected": [base + "/" + target],
                "needs_files": list(pins),
                "inputPins": pins,
                "packetPin": PIN,
                "park": DRAIN,
                "maxSeconds": RUNTIME.get(name, 600),
                "filler": False,
            }
        )
    if plan["deadline_unix"] != END:
        raise ValueError("Old clock changed")
    if remote:
        from w39_leg40_block import remote as query

        if not query(
            "import json\nfrom pathlib import Path\nprint(json.dumps(not any(Path(p).exists() for p in "
            + repr([u["expected"][0] for u in plan["units"]])
            + ")))"
        ):
            raise ValueError("Terminal output present on B")
    else:
        verify(plan)
    dump(folder / (label + ".json"), plan)
    dump(
        public / (label + "-plan.json"),
        {
            "block": number,
            "lane": label,
            "packetPin": PIN,
            "registration": REG,
            "queuePin": lane.pin(folder / (label + ".json")),
            "codePin": lane.pin(public / (host + "-code.json")),
            "units": [
                {
                    "id": u["id"],
                    "maxSeconds": u["maxSeconds"],
                    "park": DRAIN,
                    "inputPins": list(u["inputPins"].values()),
                    "expected": u["expected"][0][len(base) + 1 :],
                }
                for u in plan["units"]
            ],
        },
    )
    launch(number, {label: names}, folder, public, {label: plan}, REG, "week42")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fixture", choices=["all"])
    ap.add_argument("--inventory", action="store_true")
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--bind-and-arm-reviewed", nargs="+")
    ap.add_argument("--collect", type=int)
    a = ap.parse_args()
    if a.fixture:
        from w39_dec18b_checks import fixtures

        fixtures()
    elif a.inventory or a.plan:
        print(
            json.dumps(
                {
                    "units": UNITS,
                    "jobs": JOBS,
                    "registration": REG,
                    "freeze": FREEZE,
                    "park": DRAIN,
                    "plans": sorted(
                        p.as_posix() for p in Path(PUBLIC).glob("block-*/*-plan.json")
                    )
                    if a.plan
                    else [],
                }
            )
        )
    elif a.bind_and_arm_reviewed:
        num, label, *names = a.bind_and_arm_reviewed
        arm(int(num), label, names)
    elif a.collect:
        from w39_dec18b_collect import collect

        collect(a.collect)
    else:
        ap.error("Choose an operation")


if __name__ == "__main__":
    main()
