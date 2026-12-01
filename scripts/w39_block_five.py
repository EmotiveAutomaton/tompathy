"""Prepare the next six-hour queues from the verified fourth-block boundary."""

import json

import w39_register as reg
from w39_source import COSO, SUPPORT, WAVES

BASE = reg.PUBLIC.parent
PREVIOUS = BASE / "block-04"
DEST = BASE / "block-05"
LANES = ("spark_gpu", "spark_cpu", "workstation_cpu")


def read(path):
    return json.loads(path.read_bytes())


def receipt(job, source):
    return f"jobs/{job}/{source}/done.json"


def build_lane(lane, packet, bundle, latest, pins, destination=DEST, final=False):
    host, dev = lane.split("_")
    plan = reg.build(lane, packet, bundle, 5, destination, draft=not final)
    code = read(destination / (host + "-code.json"))
    registered = {u["id"]: u for u in plan["units"]}
    driver = "scripts/w39_" + dev + ".py"
    base = plan["week"] + "/"
    template = plan["units"][0]
    plan["units"] = []

    def unit(key, args, module, final, inputs, *, after=()):
        script = f"scripts/{module}.py"
        result = dict(
            template,
            id=key,
            cmd=template["cmd"][:4] + list(args),
            script=script,
            scriptPin=code[script],
            expected=[base + final],
            needs=list(after),
            needs_files=[base + p for p in inputs],
            inputPins={base + p: pins[p] for p in inputs if p in pins},
            estimatedHours=None,
            report=f"docs/exchange/r48/R39-{key}.md",
        )
        plan["code"][script] = code[script]
        assert result["cmd"][2] == driver
        plan["units"].append(result)
        return result

    if lane == "spark_gpu":
        unit(
            "Q37-coso-vectors",
            ("Q37-coso-vectors", COSO),
            "w39_coso_vectors",
            receipt("Q37-coso-vectors", COSO),
            [receipt("Q37", COSO), f"sources/{COSO}.json"],
        )
        plan["units"].extend(registered[job] for job in ("Q45", "Q24b"))
    elif lane == "workstation_gpu":
        resume = registered["G13r"]
        resume["priorFailedBlock"] = 4
        resume["expected"] = [base + "jobs/G13r-resume/done.json"]
        resume["inputPins"] = {base + k: v for k, v in pins.items()
                               if k in ("jobs/G13r/owner.json", "blocks/5/g13r-repair-preflight.json")}
        resume["needs_files"] = list(resume["inputPins"])
        plan["units"].append(resume)
    elif lane == "spark_cpu":
        old = read(PREVIOUS / "spark_cpu.json")
        for previous in old["units"]:
            key = previous["id"]
            if (
                key not in latest["lanes"][lane]["units"]
                or latest["lanes"][lane]["units"][key]["state"] != "failed"
            ):
                continue
            card = key.removeprefix("card-")
            if card not in ("TP97a", "TP97b", "TP97c", "TP97d"):
                raise ValueError("Unexpected failed predecessor")
            files = [path.removeprefix(base) for path in previous["needs_files"]]
            if card in ("TP97a", "TP97c"):
                files.append(receipt("Q37-coso-vectors", COSO))
            unit(
                key,
                ("card", card),
                "w39_social",
                f"cards/{card}/result.json",
                files,
            )["priorFailedBlock"] = 4
        for card, module, files in (
            (
                "TP94g",
                "w39_worry_followup",
                [
                    "replay/own_cross.ok",
                    f"sources/{WAVES}.json",
                    receipt("Q39", WAVES),
                ],
            ),
            (
                "TP94f",
                "w39_worry_followup",
                [
                    "replay/keys_carry.ok",
                    f"sources/{WAVES}.json",
                    receipt("Q37", WAVES),
                    receipt("G21", WAVES),
                    receipt("Q40", WAVES),
                    "cards/TP94a/result.json",
                ],
            ),
            (
                "TP107d",
                "w39_transfer",
                [
                    "replay/taught.ok",
                    "cards/TP107a/result.json",
                    f"sources/{WAVES}.json",
                    f"sources/{SUPPORT}.json",
                    receipt("Q37", WAVES),
                    receipt("Q37", SUPPORT),
                    "copies/carry/manifest.json",
                    "copies/events.json",
                    "copies/event-targets.json",
                ],
            ),
        ):
            unit(
                "card-" + card,
                ("card", card),
                module,
                f"cards/{card}/result.json",
                files,
            )
    else:
        unit(
            "prepare-event-targets",
            ("prepare", "event-targets"),
            "w39_transfer",
            "copies/event-targets.json",
            ["copies/events.json"],
        )
        unit(
            "upload-event-targets",
            ("upload", "event-targets"),
            "w39_cpu",
            "copies/event-targets-uploaded.json",
            ["copies/event-targets.json"],
            after=("prepare-event-targets",),
        )
        for old in read(PREVIOUS / "workstation_cpu.json")["units"]:
            if latest["lanes"][lane]["units"][old["id"]]["state"] == "waiting":
                unit(
                    old["id"],
                    old["cmd"][4:],
                    "w39_cpu",
                    old["expected"][0].removeprefix(base),
                    [p.removeprefix(base) for p in old["needs_files"]],
                )
    reg.dump(destination / (lane + ".json"), plan)


def prepare(final=False):
    if (reg.WEEK / "blocks/5/armed.json").exists():
        raise ValueError("Block 5 already has an arming record")
    latest = read(PREVIOUS / "closure.json")
    second = read(BASE / "block-02/closure.json")
    third = read(BASE / "block-03/closure.json")
    pins = dict(third["upstream"])
    for unit in read(PREVIOUS / "spark_cpu.json")["units"]:
        for path, digest in unit.get("inputPins", {}).items():
            pins[path.removeprefix(reg.REMOTE + "/")] = digest
    for job, source, block in (
        ("Q37", WAVES, second),
        ("Q37", SUPPORT, second),
        ("Q39", WAVES, second),
        ("G21", WAVES, latest),
        ("G18", COSO, latest),
    ):
        pins[receipt(job, source)] = block["jobs"][job + "-" + source][
            "sourceReceiptPin"
        ]
    pins[receipt("Q40", WAVES)] = third["jobs"]["Q40"]["sourceReceiptPin"]
    for card in ("TP107a", "TP94a"):
        pins[f"cards/{card}/result.json"] = third["cards"][card]["sourceReceiptPin"]
    pins["replay/keys_carry.ok"] = (
        "701dc2752a86f7339844ecf75dba95a06718e79d6a34ba0b558dc2200687fb73"
    )
    pins["replay/taught.ok"] = (
        "fbdce6b42129715996c225592c6a76ce34ea554b794e0e79e331a50f524ca6d5"
    )
    if final:
        destination = DEST / "registered"
        handover = read(PREVIOUS / "evening-handover.json")
        stopped = handover["failedFiller"]
        if stopped["exit"] != 1 or stopped["rowsAdded"] or not handover["workstationGpu"]["sharedAndLocalReleased"]:
            raise ValueError("The replacement workstation lane is not eligible")
        pins["jobs/G13r/owner.json"] = stopped["files"]["owner.json"]
        proof = reg.WEEK / "blocks/5/g13r-repair-preflight.json"
        preflight = read(proof)
        if preflight["oldPrefix"] != 52145 or preflight["remaining"] != 30403 or not preflight["noInference"]:
            raise ValueError("G13r continuation is not verified")
        pins["blocks/5/g13r-repair-preflight.json"] = reg.sha(proof.read_bytes())
        for key, value in handover["jobs"].items():
            job, source = key.split("-", 1)
            pins[receipt(job, source)] = value["sourceReceiptPin"]
        packet, bundle = reg.freeze(5, destination)
        for lane in (*LANES, "workstation_gpu"):
            build_lane(lane, packet, bundle, latest, pins, destination, final=True)
        return
    packet, bundle = reg.freeze(5, DEST, draft=True)

    for lane in LANES:
        build_lane(lane, packet, bundle, latest, pins)

    # This is an existing armed dispatcher. Its queue and native identity travel together.
    local = latest["lanes"]["workstation_gpu"]
    original = PREVIOUS / "workstation_gpu.json"
    if (
        reg.sha(original.read_bytes()) != local["queuePin"]
        or not local["nativeActiveAtBoundary"]
    ):
        raise ValueError(
            "Workstation carry identity differs from the verified boundary"
        )
    (DEST / original.name).write_bytes(original.read_bytes())
    reg.dump(
        DEST / "workstation-gpu-carry.json",
        {
            "originalBlock": 4,
            "owner": local["owner"],
            "queuePin": local["queuePin"],
            "readerAtBoundary": local["activeReader"]["unit"],
            "instruction": "Continue the existing native dispatcher; do not start a duplicate.",
        },
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--final", action="store_true")
    prepare(parser.parse_args().final)
