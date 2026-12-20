"""Campaign C. Bind independent units to the existing weekly runner and resource gates."""

import argparse
import hashlib
import json
import os
import subprocess
import time
from pathlib import Path

import word_table_lane as lane
from w39_dec19c_time import SERIES
from w39_lock import END, Park, check

PACKET = "TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md"
PIN = "63985db3c7cdd6dee5911b72d3646e064a1f2044172f391676cea426c4abeaa8"
REG = "7b6d4b3ae52987f0a189e5bd33649547f5cf16dc"
FREEZE = 1797775200
DRAIN = 1797780600
DUE = 1797786000
HOLD = "fd8e24d6c6d7c93e7748bd8c19f43a2b1434bd699a16c8a4ff68cbb5d5a3170e"
CACHE = "week42/dec19c"
PUBLIC = "docs/exchange/r42/dec19c"

JOBS = {"G73": "events", "G74": "isear", "G75": "menus", "G76": "arena"}
JOBS.update(G77="raw-dictionary", G78="masked-autoencoder")
ARENA = "/home/agent/.local/share/sounding-line-archive/20261205-r41/arena-human-preference-55k"
W = ["TP229-replay", "TP229-survival", "TP229-click", "TP225-blind", "TP225-shapes"]
B = ["TP228-arena", "TP228-votes", "TP228-optimizer", "TP228-refit", "TP228-null"]
TAPS = {
    "TP225-masked": 1,
    "TP225-control": 2,
    "TP225-mask-grid": 1,
    "TP225-control-grid": 2,
}
W_NEXT = ["TP235-fit", "TP229-rework", "TP225-masked", "TP225-control"]
B_NEXT = ["TP231-key", "TP228-transfer"]
W += W_NEXT + ["TP225-mask-grid", "TP225-control-grid", "TP225-shapes-wide"]
W += ["TP229-history"]
B += B_NEXT + ["TP228-parity"] + SERIES + ["TP233-context", "TP233-memory"]
OBSERVATION = (
    "TP233-observation",
    "TP233-rebound",
    "TP233-endpoints",
    "TP233-balanced",
    "TP233-cadence",
    "TP233-innovation",
    "TP233-hazard",
)
B += list(OBSERVATION)
ABLATIONS = ("TP228-overlap", "TP228-interaction", "TP228-finish-free")
B += list(ABLATIONS)
OMISSIONS = {
    "TP228-completion": ((8, 9), ()),
    "TP228-size": ((0, 1), ()),
    "TP228-subwords": ((), (1,)),
    "TP228-words": ((), (0, 2)),
    "TP228-layout": ((2, 5, 6), ()),
    "TP228-tone": ((3, 4, 7), ()),
    "TP228-diction": ((), (0, 1, 2)),
    "TP228-presentation": (tuple(range(7)), ()),
}
B += list(OMISSIONS)
TIES = {
    "TP228-tie-text": ((), ("words", "grams")),
    "TP228-tie-context": (("words", "grams"), ("products", "overlap")),
    "TP228-tie-words": ((), ("words",)),
    "TP228-tie-grams": ((), ("grams",)),
    "TP228-tie-overlap": (("words", "grams", "products"), ("overlap",)),
    "TP228-tie-products": (("words", "grams", "overlap"), ("products",)),
}
TURN_TRANSFER = ("TP228-one-to-many", "TP228-many-to-one")
GAP = "TP228-finish-gap"
B += list(TIES) + list(TURN_TRANSFER) + [GAP]
LATE_CPU = {
    209: ("spark_cpu", "TP233-full", "B", 204),
    210: ("workstation_cpu", "TP229-recency", "W", 206),
    211: ("spark_cpu", "TP228-length-balance", "B", 209),
    212: ("workstation_cpu", "TP229-weight", "W", 210),
    214: ("workstation_cpu", "TP229-session", "W", 212),
    215: ("spark_cpu", "TP233-support", "B", 213),
}
B.extend(["TP233-full", "TP228-length-balance", "TP233-support"])
W.extend(["TP229-recency", "TP229-weight", "TP229-session"])
RECOVERY = {
    "TP228-recovery": (0.35, 0),
    "TP228-repeat": (0.35, 8),
    "TP228-price": (0.70, 0),
    "TP228-price-repeat": (0.70, 8),
}
B += list(RECOVERY)
DEPTH = {"G80": 4, "G80-early": 2, "G80-late": 5, "G80-wide": 4}
JOBS.update({k: "masked-layer-" + str(v) for k, v in DEPTH.items()})
DEPTH["G80-control"] = 4
JOBS["G80-control"] = "length-control-layer-4"
# Only fresh campaign blocks use these sequences. No issued block is changed.
DEVICE_QUEUES = {
    207: ("G80-wide", "G80-control", "G80-raw", "G80-final"),
    201: ("G80-raw-final", "G80-control-final", "G80-early-final"),
    203: ("G80-late-final", "G80-early-raw", "G80-late-raw"),
}
DEVICE_BLOCKS = {k: n for n, queue in DEVICE_QUEUES.items() for k in queue}
# Entries are view, layer and pooling index in the verified 512-token taps.
DEVICE_VIEWS = {
    "G80-wide": (1, 4, 0),
    "G80-control": (2, 4, 0),
    "G80-raw": (0, 4, 0),
    "G80-final": (1, 4, 1),
    "G80-raw-final": (0, 4, 1),
    "G80-control-final": (2, 4, 1),
    "G80-early-final": (1, 2, 1),
    "G80-late-final": (1, 5, 1),
    "G80-early-raw": (0, 2, 0),
    "G80-late-raw": (0, 5, 0),
}
for _job, (_view, _layer, _pool) in DEVICE_VIEWS.items():
    DEPTH[_job] = _layer
    JOBS[_job] = f"view-{_view}-layer-{_layer}-pool-{_pool}"

CPU_VIEWS = {
    "TP225-smooth": (1, 4, 0),
    "TP225-final": (1, 4, 1),
    "TP225-early": (1, 2, 0),
    "TP225-late": (1, 5, 0),
    "TP225-match-final": (2, 4, 1),
    "TP225-raw-final": (0, 4, 1),
    "TP225-early-control": (2, 2, 0),
    "TP225-late-control": (2, 5, 0),
}
TRANSPORT = ("TP225-transport", "TP225-transport-control")
ROTATIONS = ("TP225-orientation", "TP225-orientation-control")
RATE = ("TP225-rate", "TP225-rate-control")
CLOUDS = ("TP225-cloud", "TP225-cloud-control")
W_RESERVE = {205: RATE, 206: CLOUDS}
CARRY = {
    "TP225-carry-main": (4, ((177, "G78"), (180, "G80"))),
    "TP225-carry-early": (2, ((185, "G80-early"),)),
    "TP225-carry-late": (5, ((190, "G80-late"),)),
}
W += (
    list(CPU_VIEWS)
    + list(TRANSPORT)
    + list(ROTATIONS)
    + list(CARRY)
    + ["TP229-propensity"]
    + list(RATE + CLOUDS)
)


def check_device_order(number, names):
    if (
        number in DEVICE_QUEUES or set(names) & DEVICE_BLOCKS.keys()
    ) and DEVICE_QUEUES.get(number) != tuple(names):
        raise ValueError("Wrong device block or job order")


def view_name(spec):
    view, layer, pool = spec
    return f"{('raw', 'masked', 'length-control')[view]} layer {layer} {('content mean', 'last usable token')[pool]}"


RUNTIME = {
    GAP: 600,
    **{k: 1500 for k in RATE},
    **{k: 6600 for k in CLOUDS},
    **{k: 8400 for k in CPU_VIEWS},
    **{k: 2400 for k in TRANSPORT},
    **{k: 1800 for k in ROTATIONS},
    **{k: 2400 for k in CARRY},
    **{k: 5200 for k in OMISSIONS},
    **{k: 7200 for k in TIES},
    **{k: 5200 for k in TURN_TRANSFER},
    **{k: 8400 for k in ABLATIONS},
    **{k: 7200 for k in OBSERVATION},
    "TP233-endpoints": 900,
    "TP233-cadence": 900,
    "TP233-innovation": 900,
    "TP233-hazard": 3600,
    **{k: 14400 for k in RECOVERY},
    "TP233-memory": 7200,
    "TP233-context": 12600,
    **{k: 14800 for k in DEPTH},
    **{k: 9000 for k in DEVICE_VIEWS if k not in ("G80-wide", "G80-control")},
    "G80-wide": 14800 - 4022,  # Round up the portion charged to retired block 199.
    "TP233-donor": 8400,
    "G77": 7200,
    "G78": 10800,
    "TP235-fit": 600,
    "TP229-rework": 2400,
    "TP229-history": 1800,
    "TP225-masked": 3600,
    "TP225-control": 3600,
    "TP225-mask-grid": 15800,
    "TP225-control-grid": 15800,
    "TP228-parity": 3600,
    "TP228-transfer": 1200,
    "TP228-refit": 1500,
    "TP228-null": 14400,
    "G73": 7200,
    "G74": 7800,
    "G75": 6800,
    "G76": 9700,
    "TP225-blind": 3600,
    "TP225-shapes": 15800,
    "TP225-shapes-wide": 15800,
    "TP229-click": 3600,
    "TP229-propensity": 600,
    "TP229-recency": 600,
    "TP233-full": 1200,
    "TP228-length-balance": 300,
    "TP229-weight": 180,
    "TP233-support": 300,
    "TP229-session": 180,
    "TP228-arena": 3600,
    "TP228-votes": 5400,
    "TP228-optimizer": 3000,
}


def scope(name, label):
    expected = {"workstation_cpu": W, "spark_cpu": B, "workstation_gpu": JOBS}
    if name not in expected.get(label, []):
        raise ValueError("Unregistered unit or lane")


def artifact(path, key, compute):
    if not path.exists():
        value = compute()
        lane.write(path, {"key": key, "value": value, "pin": digest(value)})
    r = lane.read(path)
    if r["key"] != key or digest(r["value"]) != r["pin"]:
        raise ValueError("Stale shard")
    return r["value"]


def routes(name):
    if name in ("TP233-support", "TP229-session"):
        from w39_dec19c_support import run

        return run
    if name in ("TP228-length-balance", "TP229-weight"):
        from w39_dec19c_sunday import run

        return run
    if name == "TP233-full":
        from w39_dec19c_full import run

        return run
    if name == "TP229-recency":
        from w39_dec19c_recency import run

        return run
    if name == GAP:
        from w39_dec19c_gap import run

        return run
    if name in RATE + CLOUDS:
        from w39_dec19c_blind import run

        return run
    if name == "TP229-propensity":
        from w39_dec19c_propensity import run

        return run
    if name in CARRY:
        from w39_dec19c_carry import run

        return run
    if name in ROTATIONS:
        from w39_dec19c_orientation import run

        return run
    if name in TIES or name in TURN_TRANSFER:
        from w39_dec19c_ties import run

        return run
    if name in TRANSPORT:
        from w39_dec19c_transport import run

        return run
    if name in OMISSIONS:
        from w39_dec19c_omission import run

        return run
    if name in ABLATIONS:
        from w39_dec19c_ablation import run

        return run
    if name in OBSERVATION:
        from w39_dec19c_observation import run

        return run
    if name in RECOVERY:
        from w39_dec19c_recovery import run

        return run
    if name == "TP233-memory":
        from w39_dec19c_memory import run

        return run
    if name == "TP233-context":
        from w39_dec19c_context import run

        return run
    if name in SERIES:
        from w39_dec19c_time import run

        return run
    if name == "TP235-fit":
        from w39_dec19c_editor import fit as run
    elif name == "TP229-rework":
        from w39_dec19c_joint import run
    elif name == "TP229-history":
        from w39_dec19c_history import run
    elif name in B_NEXT:
        from w39_dec19c_transfer import run
    elif name == "TP228-parity":
        from w39_dec19c_parity import run
    elif name in W and name.startswith("TP225-"):
        from w39_dec19c_geometry import run
    elif name in W:
        from w39_dec19c_choice import run
    elif name in ("TP228-refit", "TP228-null"):
        from w39_dec19c_audit import run
    elif name in B:
        from w39_dec19c_policy import run
    else:
        raise ValueError(name)
    return run


def inputs(w, name):
    if name in ("TP233-support", "TP229-session"):
        from w39_dec19c_support import PARENTS

        n, parent = PARENTS[name]
        assert parent in lane.read(w / CACHE / f"{n}-followup-check.json")["results"]
        return [*inputs(w, parent), f"cards/{parent}/result.json"]
    if name in ("TP228-length-balance", "TP229-weight"):
        from w39_dec19c_sunday import refs

        return refs(w, name)
    if name == "TP233-full":
        from w39_dec19c_full import refs

        return refs(w)
    if name == "TP229-recency":
        from w39_dec19c_recency import refs

        return refs(w)
    if name in RATE + CLOUDS:
        from w39_dec19c_blind import refs

        return refs(w, name)
    if name == "TP229-propensity":
        from w39_dec19c_propensity import refs

        return refs(w)
    if name in CARRY:
        from w39_dec19c_carry import refs

        return refs(w, name)
    if name in ROTATIONS:
        from w39_dec19c_data import tap_files
        from w39_dec19c_orientation import fixture

        assert fixture()
        return tap_files(w)
    if name in TRANSPORT:
        from w39_dec19c_transport import refs

        return refs(w, name)
    if name in OBSERVATION:
        from w39_dec19c_observation import fixture

        assert fixture()
        return ["cards/TP233-opening/result.json", "cards/TP233-opening/panel.npz"]
    if name in RECOVERY:
        from w39_dec19c_recovery import fixture

        assert fixture()
        return []
    if name == "TP233-memory":
        from w39_dec19c_memory import fixture

        assert fixture()
        return ["cards/TP233-opening/result.json", "cards/TP233-opening/panel.npz"]
    if name == "TP233-context":
        from w39_dec19c_context import fixture, refs

        assert fixture()
        return refs()
    if name in SERIES:
        from w39_dec19c_time import PATHS

        return PATHS if name == SERIES[0] else []
    if name in ("TP231-key", "TP228-parity"):
        return []
    if name == "TP228-transfer":
        return ["cards/TP228-votes/weights.npz", "cards/TP228-votes/result.json"]
    if name in TAPS or name in CPU_VIEWS:
        from w39_dec19c_data import tap_files

        if name in CPU_VIEWS:
            from w39_dec19c_geometry import views_fixture

            assert views_fixture()

        return tap_files(w)
    if name in (
        "TP228-refit",
        "TP228-null",
        GAP,
        *ABLATIONS,
        *OMISSIONS,
        *TIES,
        *TURN_TRANSFER,
    ):
        additional = []
        if name == GAP:
            from w39_dec19c_gap import fixture

            assert fixture()
            additional = [
                "cards/TP228-completion/" + leaf
                for leaf in ("result.json", "draw-rival.json", "pooled-rival.json")
            ]
        if name in TIES or name in TURN_TRANSFER:
            from w39_dec19c_ties import fixture

            assert fixture()
        if name in OMISSIONS:
            from w39_dec19c_omission import fixture

            assert fixture()
        if name in ABLATIONS:
            from w39_dec19c_ablation import fixture

            assert fixture()
        return [
            "cards/TP228-votes/weights.npz",
            "cards/TP228-votes/result.json",
            "cards/TP228-arena/result.json",
            "cards/TP228-arena/parts.json",
            *additional,
            *[f"cards/TP228-arena/part-{i}.npz" for i in range(0, 40000, 500)],
        ]
    if name.startswith("TP225-"):
        from w39_dec19c_data import inputs as data

        return data("events") + data("isear")
    if name in W:
        refs = ["cards/TP215-bind/result.json", "cards/TP215-bind/menus.jsonl"]
        if name == "TP229-replay":
            refs += ["cards/TP215-joint/result.json", "cards/TP215-joint/joint.npz"]
        if name in ("TP235-fit", "TP229-rework", "TP229-history"):
            refs += ["cards/TP229-click/oof.npz", "cards/TP229-click/result.json"]
        if name == "TP229-history":
            from w39_dec19c_history import fixture

            assert fixture()
            prior = lane.read(w / CACHE / "W170.json")
            click = prior["results"]["TP229-click"]
            assert prior["state"]["released"] and not prior["state"]["native"]
            assert lane.pin(w / refs[-1]) == click["pin"]
            assert lane.pin(w / refs[-2]) == click["value"]["forecastPin"]
        if name in ("TP229-click", "TP229-rework"):
            refs += ["jobs/G68/done.json", "../../research/dec18b/cases.json"]
            for kind in ["base", "option"]:
                refs.extend(
                    p.relative_to(w).as_posix()
                    for p in sorted((w / "jobs/G68" / kind).glob("*.npy"))
                )
        return refs
    if name in B:
        return [
            ARENA + "/STAGED.json",
            ARENA + "/train.csv",
            "cards/TP179-draw/result.json",
            *[
                f"{p}/{n}"
                for p in [
                    "jobs/Q84/to-5000/B-r42_finished",
                    "jobs/Q84/to-20000/B-r42_finished",
                    "jobs/Q90/B-r42_finished",
                ]
                for n in ["rows.jsonl", "done.json", "protocol.json"]
            ],
        ] + [
            p + "/" + n
            for p in ("week41/inputs/arena-expanded", "week42/inputs/arena-second")
            for n in ("source.json", "blind.jsonl")
        ]
    raise ValueError(name)


def remote_pins(base, refs):
    from w39_leg40_block import remote

    paths = [p if p.startswith("/") else base + "/" + p for p in refs]
    return remote(
        "import json,hashlib,shutil\nfrom pathlib import Path\nassert shutil.disk_usage("
        + repr(base)
        + ").free>30*2**30\nprint(json.dumps({p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest() for p in "
        + repr(paths)
        + "}))"
    )


def digest(obj):
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()
    ).hexdigest()


def cutoff(start, seconds=0, now=None):
    t = time.time() if now is None else now
    if t >= DRAIN or (start and (t >= FREEZE or t + seconds + 120 >= DRAIN)):
        raise Park("Campaign C local cutoff")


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
    scope(name, expected)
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
        or lane.pin(__file__) != plan["code"]["scripts/w39_dec19c.py"]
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
    from w39_dec19c_checks import manufactured

    manufactured()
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


def verify_open_boundary(wk, name):
    """Require both development archives to improve, with no outer scores."""
    from w39_dec19c_dictionary import boundary_fixture

    assert boundary_fixture()
    device = name == "G80-wide"
    n, job = (180, "G80") if device else (175, "TP225-shapes")
    root = wk / CACHE
    record = lane.read(root / f"W{n}.json")
    result = record["results"][job]
    assert record["state"]["released"] and not record["state"]["native"]
    if device:
        assert record["gpuFreeAtVerification"]
        audit = lane.read(root / "180-gpu-check.json")[job]
    else:
        audit = lane.read(root / "175-geometry-check.json")
    folder = wk / ("jobs" if device else "cards") / job
    assert (
        lane.pin(folder / ("done.json" if device else "result.json")) == result["pin"]
    )
    assert lane.pin(folder / "index.json") == audit["pin"] == result["value"]["index"]
    assert result["value"]["outerRead"] is False
    kind = "linear" if device else "PCA"
    for src in ("events", "isear"):
        scores = {
            r[1]: r[5 if device else 4]
            for r in result["value"]["rows"]
            if r[0] == src and r[2] == kind
        }
        if not scores[32] > scores[20]:
            raise ValueError("No open development boundary")


def parked_199(wk):
    """Only the verified owner pause can supply the prefix for block 207."""
    folder = wk / "week42/blocks/199"
    state = folder / "workstation_gpu"
    queue = folder / "workstation_gpu.json"
    receipt = wk / CACHE / "gear1-dec19-1403-verified.json"
    index = wk / CACHE / "gear1-dec19-1403-index.json"
    if (
        lane.pin(queue)
        != "4ab20e3365cff2833f32e7d297ee39bd4c95dc32e635b3c383ceb06b6c0782c3"
        or lane.pin(receipt)
        != "5b43e51075ed7ca50dc189caf7d84c16fe27bbb703f4d1e07d12ed67b41f3443"
        or lane.read(folder / "armed.json")["queues"]["workstation_gpu"]
        != lane.pin(queue)
    ):
        raise ValueError("Wrong G80 parent or pause receipt")
    old, audit = lane.read(queue), lane.read(receipt)
    operator = "scripts/w39_dec19c_dictionary.py"
    if (
        not all(audit[k] for k in ("nativeExit", "deviceLockFree", "runnerLockFree"))
        or not (state / "RETIRE").is_file()
        or lane.read(state / "runner-exit.json") != audit["exit"]
        or lane.read(state / "status.json")["units"] != audit["rawState"]
        or lane.pin(state / "G80-wide.log") != audit["logPin"]
        or lane.pin(index) != audit["shardsPin"]
        or lane.pin(Path(__file__).with_name(Path(operator).name))
        != old["code"][operator]
        or lane.pin(wk / "workstation-gpu-hold.json") != HOLD
    ):
        raise ValueError("Incomplete G80 handoff or changed operator")
    out = wk / "jobs/G80-wide"
    for stem, meta, data in lane.read(index):
        if (
            lane.pin(out / (stem + ".json")) != meta
            or lane.pin(out / (stem + ".npz")) != data
        ):
            raise ValueError("Changed G80 checkpoint")
    return old["units"]


def late_boundary(wk, number, label, names):
    if number not in LATE_CPU and not set(names) & {v[1] for v in LATE_CPU.values()}:
        return
    if number not in LATE_CPU or (label, *names) != LATE_CPU[number][:2]:
        raise ValueError("Wrong Sunday CPU block")
    from w39_dec19c_full import fixture as full
    from w39_dec19c_recency import fixture as recency
    from w39_dec19c_sunday import fixture as sunday
    from w39_dec19c_support import fixture as support

    assert full() and recency() and sunday() and support()
    _, _, host, prior = LATE_CPU[number]
    closed = lane.read(wk / CACHE / f"{host}{prior}.json")
    proof = lane.read(wk / CACHE / f"{prior}-followup-check.json")
    if number == 215:
        assert lane.pin(wk / CACHE / "B213.json") == (
            "d34d6d076ab5961177d0a73a13f4e77cf4e4f608900138ad7befec4513478b7e"
        )
        assert closed["state"]["units"][names[0]]["state"] == "failed"
        assert not closed["results"]
    assert closed["state"]["released"] and not closed["state"]["native"]
    assert closed["exit"]["owner"] == closed["state"]["dispatcher"]
    assert proof["block"] == prior and proof["released"] == closed["exit"]["at"]
    assert {k: v["pin"] for k, v in closed["results"].items()} == {
        k: v["source"] for k, v in proof["results"].items()
    }


def arm(number, label, names):
    import w39_register as reg
    from w39_leg40_block import dump, launch
    from w39_runner import verify

    wk = reg.WEEK
    check(wk)
    late_boundary(wk, number, label, names)
    if GAP in names:
        if number != 204 or names[0] != GAP or label != "spark_cpu":
            raise ValueError("Run the length check first in the next Spark CPU block")
        closed = lane.read(wk / CACHE / "B202.json")
        evidence = lane.read(wk / CACHE / "202-followup-check.json")
        assert closed["state"]["released"] and not closed["state"]["native"]
        assert closed["exit"]["owner"] == closed["state"]["dispatcher"]
        assert evidence["released"] == closed["exit"]["at"]
        assert {k: v["pin"] for k, v in closed["results"].items()} == {
            k: v["source"] for k, v in evidence["results"].items()
        }
    if number in W_RESERVE or set(names) & set(RATE + CLOUDS):
        if label != "workstation_cpu" or tuple(names) != W_RESERVE.get(number):
            raise ValueError("Wrong blind follow-up queue")
        prior = 200 if number == 205 else 205
        state = lane.read(wk / CACHE / f"W{prior}.json")
        evidence = lane.read(wk / CACHE / f"{prior}-followup-check.json")
        assert state["state"]["released"] and not state["state"]["native"]
        assert evidence["released"] == state["exit"]["at"]
        assert state["exit"]["owner"] == state["state"]["dispatcher"]
        assert {k: v["pin"] for k, v in state["results"].items()} == {
            k: v["source"] for k, v in evidence["results"].items()
        }
    from w39_dec19c_checks import fixtures

    fixtures()
    check_device_order(number, names)
    for name in names:
        scope(name, label)
        if name in ("G80-wide", "TP225-shapes-wide"):
            verify_open_boundary(wk, name)
    if set(names) & set(SERIES):
        from w39_dec19c_time import fixture

        assert fixture()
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
    if set(names) & set(DEPTH):
        if number not in DEVICE_QUEUES and len(names) != 1:
            raise ValueError("No device sequence registered")
        if number in DEVICE_QUEUES:
            from w39_dec19c_dictionary import boundary_fixture

            assert boundary_fixture()
            if any(
                (wk / f"week42/blocks/{old}/armed.json").exists() for old in (191, 196)
            ):
                raise ValueError("Conflicting prior reservation")
            previous = {207: 190, 201: 207, 203: 201}[number]
            audit = lane.read(wk / CACHE / f"W{previous}.json")
            verified = lane.read(wk / CACHE / f"{previous}-gpu-check.json")
            required = DEVICE_QUEUES.get(previous, ("G80-late",))
            assert (
                audit["gpuFreeAtVerification"]
                and audit["state"]["released"]
                and not audit["state"]["native"]
            )
            for k in required:
                prior = audit["results"][k]
                assert verified[k]["pin"] == prior["value"]["index"]
                assert lane.pin(wk / "jobs" / k / "done.json") == prior["pin"]
        prev = lane.read(wk / CACHE / "W177.json")
        assert (
            prev["gpuFreeAtVerification"]
            and prev["state"]["released"]
            and not prev["state"]["native"]
        )
        audit = lane.read(wk / CACHE / "177-gpu-check.json")
        for j in ("G77", "G78"):
            assert (
                prev["results"][j]["pin"] == lane.pin(wk / "jobs" / j / "done.json")
                and audit[j]["pin"] == prev["results"][j]["value"]["index"]
            )
    if set(names) & {"G77", "G78"}:
        for j in ("G75", "G76"):
            prev = lane.read(wk / CACHE / "W176.json")
            assert (
                prev["gpuFreeAtVerification"]
                and prev["state"]["released"]
                and not prev["state"]["native"]
            )
            assert prev["results"][j]["pin"] == lane.pin(wk / "jobs" / j / "done.json")
        assert (wk / CACHE / "176-gpu-check.json").is_file()
    if set(names) & {"G75", "G76"}:
        z = lane.read(wk / CACHE / "W173.json")
        assert (
            z["gpuFreeAtVerification"]
            and z["state"]["released"]
            and not z["state"]["native"]
        )
        for j in ("G73", "G74"):
            assert z["results"][j]["pin"] == lane.pin(wk / "jobs" / j / "done.json")
    folder = wk / f"week42/blocks/{number}"
    public = reg.ROOT / PUBLIC / f"block-{number}"
    if (folder / "armed.json").exists() or number < 169:
        raise ValueError("Used block")
    remote = host == "spark"
    if remote:
        if device == "gpu":
            raise ValueError("Inherited Spark order outstanding")
        for p in [
            *reg.ROOT.glob("scripts/w39_dec19c*.py"),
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
        {k: v for k, v in code.items() if k.startswith("scripts/w39_dec19c")}
    )
    base = plan["week"]
    plan.update(
        units=[],
        block=number,
        campaignPin=PIN,
        state_dir=f"{base}/week42/blocks/{number}/{label}",
    )
    exe = (
        "/home/agent/venvs/engine/bin/python"
        if remote
        else (wk.parent / "readers-venv/Scripts/python.exe").as_posix()
    )
    driver = "scripts/w39_cpu.py" if device == "cpu" else "scripts/w39_dec19c_gpu.py"
    for name in names:
        refs = []
        if device == "cpu":
            routes(name)
            args = ["card42", name]
            target = f"cards/{name}/result.json"
            refs = inputs(wk, name)
            if name in SERIES[1:] and SERIES[0] not in names[: names.index(name)]:
                refs = [
                    "cards/TP233-opening/panel.npz",
                    "cards/TP233-opening/result.json",
                ]
        else:
            from w39_dec19c_gpu import gpu_inputs

            refs = gpu_inputs(wk, name)
            args = [name]
            target = f"jobs/{name}/done.json"
        if not remote and (wk / target).exists():
            raise ValueError("Already complete")
        pins = (
            remote_pins(base, refs)
            if remote
            else {base + "/" + p: lane.pin(wk / p) for p in refs}
        )
        if name == "TP228-transfer":
            prev = lane.read(wk / CACHE / "B172.json")["results"]["TP228-votes"]
            if (
                pins[base + "/cards/TP228-votes/result.json"] != prev["pin"]
                or pins[base + "/cards/TP228-votes/weights.npz"]
                != prev["value"]["weights"]
            ):
                raise ValueError("Vote model changed")
            if "TP231-key" not in names[: names.index(name)]:
                raise ValueError("Run the sealed key check first in this block")
        if name in ("TP233-full", "TP233-support"):
            from w39_dec19c_full import ANSWER, DONE, FLAT, RECEIPT

            assert pins[base + "/" + ANSWER] == FLAT
            assert pins[base + "/" + RECEIPT] == DONE
        if number in (211, 212, 214, 215):
            if number in (214, 215):
                from w39_dec19c_support import PARENTS
            else:
                from w39_dec19c_sunday import PARENTS

            source, parent_name = PARENTS[name]
            verified = lane.read(wk / CACHE / f"{source}-followup-check.json")
            assert (
                pins[f"{base}/cards/{parent_name}/result.json"]
                == verified["results"][parent_name]["source"]
            )
        if name in (
            "TP233-context",
            "TP233-memory",
            "TP233-full",
            "TP233-support",
            *OBSERVATION,
        ):
            parent = lane.read(wk / CACHE / "B179.json")["results"]["TP233-opening"]
            assert pins[base + "/cards/TP233-opening/result.json"] == parent["pin"]
            assert (
                pins[base + "/cards/TP233-opening/panel.npz"]
                == parent["value"]["panel"]
            )
        if name in (
            "TP228-refit",
            "TP228-null",
            GAP,
            "TP228-length-balance",
            *ABLATIONS,
            *OMISSIONS,
            *TIES,
            *TURN_TRANSFER,
        ):
            parent = lane.read(wk / CACHE / "B172.json")
            for top in ("TP228-arena", "TP228-votes"):
                if (
                    pins[base + "/cards/" + top + "/result.json"]
                    != parent["results"][top]["pin"]
                ):
                    raise ValueError("Source receipt changed")
        if name in (GAP, "TP228-length-balance"):
            parent = lane.read(wk / CACHE / "B197.json")["results"]["TP228-completion"]
            prefix = base + "/cards/TP228-completion/"
            if pins[prefix + "result.json"] != parent["pin"] or any(
                pins[prefix + kind + "-rival.json"]
                != parent["value"]["diagnostics"][kind]["rivalPin"]
                for kind in ("draw", "pooled")
            ):
                raise ValueError("Completion forecasts differ from block 197")
        plan["units"].append(
            {
                "id": name,
                "cmd": [exe, "-B", driver, base, *args],
                "cwd": plan["cwd"],
                "script": driver,
                "scriptPin": code[driver],
                "needs": list(names[: names.index(name)])
                if number in DEVICE_QUEUES
                else [
                    x
                    for x in {
                        "TP228-votes": ["TP228-arena"],
                        "TP228-optimizer": ["TP228-votes"],
                        "TP229-click": ["TP229-replay"],
                        "TP228-transfer": ["TP231-key"],
                        "G74": ["G73"],
                        "G76": ["G75"],
                        "G78": ["G77"],
                        "TP233-chronology": ["TP233-opening"],
                        "TP233-change": ["TP233-opening", "TP233-chronology"],
                        "TP233-donor": ["TP233-opening", "TP233-change"],
                    }.get(name, [])
                    if x in names
                ],
                "expected": [base + "/" + target],
                "needs_files": list(pins),
                "inputPins": pins,
                "packetPin": PIN,
                "park": DRAIN,
                "maxSeconds": RUNTIME.get(name, 600),
                "filler": False,
            }
        )
        if name in SERIES:
            from w39_dec19c_time import PREFIX

            plan["units"][-1]["readerPrefix"] = {
                "rows": 138967,
                "sha256": PREFIX,
                "job": "Q85",
            }
    if plan["deadline_unix"] != END:
        raise ValueError("Old clock changed")
    if number == 207:
        for old, new in zip(parked_199(wk), plan["units"], strict=True):
            if any(
                old[k] != new[k]
                for k in ("id", "cmd", "needs", "inputPins", "park", "expected")
            ):
                raise ValueError("G80 continuation changed the registered comparison")
            if (
                new["maxSeconds"] + (4022 if new["id"] == "G80-wide" else 0)
                != old["maxSeconds"]
            ):
                raise ValueError("G80 continuation changed the cumulative allowance")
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
                    **(
                        {"readerPrefix": u["readerPrefix"]}
                        if "readerPrefix" in u
                        else {}
                    ),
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
    ap.add_argument("--saturate-forecast", action="store_true")
    a = ap.parse_args()
    if a.fixture:
        from w39_dec19c_ablation import fixture as ablation_fixture
        from w39_dec19c_blind import fixture as blind_fixture
        from w39_dec19c_carry import fixture as carry_fixture
        from w39_dec19c_checks import fixtures
        from w39_dec19c_dictionary import boundary_fixture
        from w39_dec19c_full import fixture as full_fixture
        from w39_dec19c_gap import fixture as gap_fixture
        from w39_dec19c_geometry import views_fixture
        from w39_dec19c_history import fixture as history_fixture
        from w39_dec19c_observation import fixture as opportunity_fixture
        from w39_dec19c_omission import fixture as omission_fixture
        from w39_dec19c_orientation import fixture as orientation_fixture
        from w39_dec19c_propensity import fixture as propensity_fixture
        from w39_dec19c_recency import fixture as recency_fixture
        from w39_dec19c_sunday import fixture as sunday_fixture
        from w39_dec19c_ties import fixture as tie_fixture
        from w39_dec19c_transport import fixture as transport_fixture

        fixtures()
        assert boundary_fixture()
        assert history_fixture()
        assert opportunity_fixture()
        assert ablation_fixture()
        assert omission_fixture()
        assert orientation_fixture()
        assert propensity_fixture()
        assert carry_fixture()
        assert tie_fixture()
        assert views_fixture() and transport_fixture()
        assert blind_fixture()
        assert gap_fixture()
        assert full_fixture() and recency_fixture()
        assert sunday_fixture()
        from w39_dec19c_support import fixture as support_fixture

        assert support_fixture()

    elif a.inventory or a.plan:
        wk = Path(".local/week-20261129")
        plans = sorted(Path(PUBLIC).glob("block-*/*-plan.json"))
        # Keep CPU permits separate from the three exact workstation GPU sequences.
        reserved_cpu = {
            **{v[1]: n for n, v in LATE_CPU.items()},
            **{queue[0]: number for number, queue in W_RESERVE.items()},
            TRANSPORT[0]: 198,
            "TP229-propensity": 200,
            "TP228-tie-text": 202,
            GAP: 204,
            "TP228-one-to-many": 204,
        }
        n = 1 + max(
            int(p.name) for p in (wk / "week42/blocks").iterdir() if p.name.isdigit()
        )
        used = {
            u["id"]
            for p in plans
            if p.parent.name != "block-199" or p.name != "workstation_gpu-plan.json"
            for u in lane.read(p)["units"]
        }
        print(
            json.dumps(
                {
                    "registration": REG,
                    "freeze": FREEZE,
                    "park": DRAIN,
                    "planned": sorted(used),
                    "measuredOnly": True,
                }
            )
        )
        for label, candidates in [
            ("workstation_cpu", W[:5]),
            ("spark_cpu", B[:5]),
            ("workstation_gpu", list(JOBS)[:4]),
            ("workstation_gpu", ["G77", "G78"]),
            *(("workstation_gpu", [j]) for j in DEPTH if j not in DEVICE_BLOCKS),
            *(("workstation_gpu", list(jobs)) for jobs in DEVICE_QUEUES.values()),
            ("spark_cpu", B_NEXT),
            ("workstation_cpu", W_NEXT),
            ("spark_cpu", ["TP228-parity"]),
            ("spark_cpu", SERIES),
            ("spark_cpu", ["TP233-context"]),
            ("spark_cpu", ["TP233-memory"]),
            *(("spark_cpu", [key]) for key in RECOVERY),
            *(("spark_cpu", [key]) for key in OBSERVATION[:4]),
            ("spark_cpu", list(OBSERVATION[4:6])),
            *(("spark_cpu", [key]) for key in ABLATIONS),
            ("workstation_cpu", ["TP225-mask-grid"]),
            ("workstation_cpu", ["TP225-control-grid"]),
            ("workstation_cpu", ["TP229-history"]),
            ("spark_cpu", ["TP233-hazard"]),
            ("spark_cpu", list(OMISSIONS)),
            ("workstation_cpu", ["TP225-shapes-wide"]),
            ("workstation_cpu", [*TRANSPORT, *ROTATIONS, *CARRY, *list(CPU_VIEWS)[:4]]),
            ("workstation_cpu", ["TP229-propensity", *list(CPU_VIEWS)[4:]]),
            *(("workstation_cpu", list(queue)) for queue in W_RESERVE.values()),
            ("spark_cpu", list(TIES)[:4]),
            ("spark_cpu", [GAP, *TURN_TRANSFER, *list(TIES)[4:]]),
            *((v[0], [v[1]]) for v in LATE_CPU.values()),
        ]:
            if label == "workstation_gpu":
                hold = wk / "workstation-gpu-hold.json"
                if not hold.is_file() or lane.pin(hold) != HOLD:
                    continue
            ready = [name for name in candidates if name not in used]
            if ready:
                while n in DEVICE_BLOCKS.values() or n in reserved_cpu.values():
                    n += 1
                block = DEVICE_BLOCKS.get(ready[0], reserved_cpu.get(ready[0], n))
                if (wk / f"week42/blocks/{block}").exists():
                    raise ValueError(
                        f"Block {block} already exists. Reconcile before binding"
                    )
                print(
                    "& $p -B scripts/w39_dec19c.py --bind-and-arm-reviewed",
                    block,
                    label,
                    *ready,
                )
                print("& $p -B scripts/w39_dec19c.py --collect", block)
                if block == n:
                    n += 1
    elif a.bind_and_arm_reviewed:
        num, label, *names = a.bind_and_arm_reviewed
        arm(int(num), label, names)
    elif a.collect:
        from w39_dec19c_collect import collect

        collect(a.collect)
    else:
        ap.error("Choose an operation")


if __name__ == "__main__":
    main()
