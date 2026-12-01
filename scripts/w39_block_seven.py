"""Freeze the seventh set of queues after reconciling the sixth block."""

import json

import w39_register as reg
from w39_source import SUPPORT, WAVES

DEST = reg.PUBLIC.parent / "block-07"
PREV = reg.PUBLIC.parent / "block-06"


def read(p):
    return json.loads(p.read_bytes())


def build():
    if (reg.WEEK / "blocks/7/armed.json").exists() or not (
        reg.WEEK / "workstation-gpu-hold.json"
    ).is_file():
        raise ValueError(
            "Expected a fresh block and an active workstation GPU reservation"
        )
    close = read(PREV / "closure.json")
    previous = read(reg.PUBLIC.parent / "block-05/closure.json")
    fixed = {**previous["upstream"], **close["inputs"]}
    packet, bundle = reg.freeze(7, DEST)
    common = [
        "replay/keys_carry.ok",
        "replay/keys_carry_chat.ok",
        "copies/carry/manifest.json",
        "copies/key-timing.json",
        "cards/TP100-events/result.json",
    ]
    for key in ("workstation_cpu", "workstation_gpu", "spark_cpu"):
        plan = reg.build(key, packet, bundle, 7, DEST)
        old = plan["units"]
        plan["units"] = []
        if key == "spark_cpu":
            pins = read(DEST / "spark-code.json")
            for card, mod, files in (
                (
                    "TP100-stories",
                    "w39_key_events",
                    common
                    + [
                        "jobs/Q43/done.json",
                        "jobs/G20/done.json",
                        "jobs/Q37s/done.json",
                    ],
                ),
                (
                    "TP109-waves-scales",
                    "w39_atlas",
                    [
                        "jobs/Q37/" + WAVES + "/done.json",
                        "sources/" + WAVES + ".json",
                        "replay/own_cross.ok",
                    ],
                ),
                (
                    "TP109-support-balances",
                    "w39_atlas",
                    [
                        "jobs/Q37/" + SUPPORT + "/done.json",
                        "sources/" + SUPPORT + ".json",
                        "replay/own_cross.ok",
                    ],
                ),
                ("TP113-TP100-tags-in", "w39_key_events", common),
            ):
                script = "scripts/" + mod + ".py"
                base = plan["week"] + "/"
                inputs = {base + s: fixed[s] for s in files}
                plan["units"].append(
                    dict(
                        old[0],
                        id="card-" + card,
                        cmd=old[0]["cmd"][:4] + ["card", card],
                        script=script,
                        scriptPin=pins[script],
                        needs=[],
                        needs_files=list(inputs),
                        inputPins=inputs,
                        expected=[base + "cards/" + card + "/result.json"],
                        report="docs/exchange/r48/R39-" + card + ".md",
                    )
                )
                plan["code"][script] = pins[script]
        reg.dump(DEST / (key + ".json"), plan)
    src = PREV / "spark_gpu.json"
    if reg.sha(src.read_bytes()) != read(PREV / "spark-gpu-carry.json")["queuePin"]:
        raise ValueError("Spark GPU registration changed")
    (DEST / src.name).write_bytes(src.read_bytes())
    reg.dump(
        DEST / "spark-gpu-carry.json",
        {
            "originalBlock": 5,
            "owner": close["gpuDispatcher"],
            "reader": close["gpuOwner"],
            "queuePin": reg.sha(src.read_bytes()),
        },
    )


if __name__ == "__main__":
    build()
