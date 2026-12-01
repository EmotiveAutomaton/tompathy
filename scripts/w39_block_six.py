"""Register Block 6 against the verified early close of Block 5."""

import json
from pathlib import Path

import w39_register as reg

DEST = reg.PUBLIC.parent / "block-06"
PREVIOUS = reg.PUBLIC.parent / "block-05"
CARRY = "copies/carry/manifest.json"
TIMING = "copies/key-timing.json"
Q33 = "../day-20261128/archive-b/jobs/Q33/receipt.json"
PRIDE = "sznycer-pride-shame-si"


def build_lane(lane, packet, bundle, fixed):
    p = reg.build(lane, packet, bundle, 6, DEST)
    template = p["units"][0]
    pins = json.loads((DEST / (lane.split("_")[0] + "-code.json")).read_bytes())
    p["units"] = []

    def add(
        key,
        args,
        module,
        output,
        inputs,
        *,
        depends=(),
        growing=(),
        filler=False,
        hours=None,
    ):
        script = "scripts/" + module + ".py"
        paths = {s: p["week"] + "/" + s for s in inputs}
        required = {}
        for s, path in paths.items():
            if lane == "spark_cpu":
                required[path] = fixed[s]
            else:
                required[path] = reg.sha(Path(path).read_bytes())
        item = dict(
            template,
            id=key,
            cmd=template["cmd"][:4] + args,
            script=script,
            scriptPin=pins[script],
            expected=[p["week"] + "/" + output],
            needs=list(depends),
            needs_files=list(required) + [p["week"] + "/" + s for s in growing],
            inputPins=required,
            filler=filler,
            estimatedHours=hours,
            report="docs/exchange/r48/R39-" + key.removeprefix("card-") + ".md",
        )
        p["code"][script] = pins[script]
        p["units"].append(item)

    if lane == "spark_cpu":
        add(
            "card-TP100-events",
            ["card", "TP100-events"],
            "w39_key_events",
            "cards/TP100-events/result.json",
            [CARRY, "replay/keys_carry.ok", "replay/keys_carry_chat.ok"],
            growing=[TIMING],
        )
        for panel, name in (("ed", "chat"), ("envent", "events")):
            key = "TP102c-" + name
            inputs = [
                CARRY,
                "cards/TP101/gate/gate.json",
                "jobs/Q42/" + panel + "/done.json",
                "jobs/G19/" + panel + "/done.json",
                "replay/cell_contrast.ok",
                "replay/cell_contrast_chat.ok",
            ]
            if panel == "envent":
                inputs.append("copies/event-targets.json")
            add(
                "card-" + key,
                ["card", key],
                "w39_anxiety_loss",
                "cards/" + key + "/result.json",
                inputs,
                growing=[TIMING],
            )
        add(
            "prepare-TP108-inputs",
            ["prepare", "TP108-inputs"],
            "w39_standing_inputs",
            "copies/TP108/inputs.json",
            [Q33],
        )
        add(
            "card-TP108a-observed",
            ["card", "TP108a-observed"],
            "w39_standing_observed",
            "cards/TP108a-observed/result.json",
            ["replay/own_cross.ok"],
            depends=["prepare-TP108-inputs"],
            growing=["copies/TP108/inputs.json"],
        )
        add(
            "card-TP106",
            ["card", "TP106"],
            "w39_pride_skill",
            "cards/TP106/result.json",
            ["sources/" + PRIDE + ".json", "jobs/Q44/" + PRIDE + "/done.json"],
        )
    elif lane == "workstation_cpu":
        add(
            "prepare-key-timing",
            ["prepare", "key-timing"],
            "w39_key_timing",
            TIMING,
            [
                CARRY,
                "../rapid-20261127/TP65-inputs-a/receipt.json",
                "../day-20261128/G16-verification/binding.json",
            ],
        )
        add(
            "upload-key-timing",
            ["upload", "key-timing"],
            "w39_cpu",
            "copies/key-timing-uploaded.json",
            [],
            depends=["prepare-key-timing"],
            growing=[TIMING],
        )
    else:
        add(
            "G13r",
            ["G13r"],
            "w39_gpu",
            "jobs/G13r-resume/done.json",
            [
                "blocks/5/g13r-repair-preflight.json",
                "jobs/G13r-resume/W-sentence/protocol.json",
            ],
            filler=True,
        )
        add(
            "G23",
            ["G23"],
            "w39_gpu",
            "jobs/G23/done.json",
            [
                "../person-teacher/cb/isear.json",
                "../rapid-20261127/Q29-inputs/manifest.json",
                "../rapid-20261127/Q29-inputs/local-parent-joins.json",
            ],
            filler=True,
            hours=6.4,
        )
    reg.dump(DEST / (lane + ".json"), p)


def prepare():
    if (reg.WEEK / "blocks/6/armed.json").exists():
        raise ValueError("Block 6 is already armed")
    closure = PREVIOUS / "closure.json"
    if (
        reg.sha(closure.read_bytes())
        != "7005b49c0595ac02caf44ab24030fc665ea425fed19b3797c74cf21e5cb077ef"
    ):
        raise ValueError("Unverified predecessor")
    last = json.loads(closure.read_bytes())
    fixed = json.loads((DEST / "fixed-spark-inputs.json").read_bytes())
    for k in fixed.keys() & last["upstream"].keys():
        if fixed[k] != last["upstream"][k]:
            raise ValueError("Upstream source has changed: " + k)
    packet, bundle = reg.freeze(6, DEST)
    for lane in ("spark_cpu", "workstation_cpu", "workstation_gpu"):
        build_lane(lane, packet, bundle, fixed)
    previous = PREVIOUS / "registered/spark_gpu.json"
    info = last["lanes"]["spark_gpu"]
    if not info["nativeActive"] or info["queuePin"] != reg.sha(previous.read_bytes()):
        raise ValueError("Existing Spark GPU ownership is unverified")
    (DEST / previous.name).write_bytes(previous.read_bytes())
    reg.dump(
        DEST / "spark-gpu-carry.json",
        {
            "originalBlock": 5,
            "owner": info["owner"],
            "reader": info["reader"],
            "queuePin": info["queuePin"],
            "instruction": "Keep the live dispatcher and its frozen queue.",
        },
    )


if __name__ == "__main__":
    prepare()
