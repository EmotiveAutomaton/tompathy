"""Register the Q45 census, recalled-story checks and G25-to-G26 handoff."""
import json
from pathlib import Path

import w39_register as reg


def read(p):
    return json.loads(p.read_bytes())


def build():
    week = reg.WEEK
    folder = reg.PUBLIC.parent / "block-11"
    prior = reg.PUBLIC.parent / "block-10"
    if (week / "blocks/11/armed.json").exists():
        raise ValueError("Block 11 already armed")
    packet, bundle = reg.freeze(11, folder)
    for name in ("workstation_gpu", "workstation_cpu", "spark_cpu"):
        q = reg.build(name, packet, bundle, 11, folder)
        base = q["week"] + "/"
        host = name.split("_")[0]
        manifest = read(folder / (host + "-code.json"))
        sample = q["units"][0]
        q["units"] = []

        def unit(label, args, result, pins, *, needs_files=(), script=None, entry=None, filler=False, hours=None):
            entry = entry or sample["cmd"][2]
            script = script or entry
            q["code"][script] = manifest[script]
            q["code"][entry] = manifest[entry]
            q["units"].append(dict(sample, id=label, script=script, scriptPin=manifest[script],
                cmd=[*sample["cmd"][:2], entry, base.rstrip("/"), *args], needs=[], needs_files=[*pins, *needs_files],
                expected=[base + result], inputPins=pins, filler=filler, estimatedHours=hours,
                report="docs/exchange/r48/R39-" + label.removeprefix("card-") + ".md"))

        if name == "workstation_gpu":
            old = base + "../rapid-20261127/"
            pins = {old+"inputs/go.jsonl.gz": "0e0ff8c5330f98bd6d73cfa70a597542dee19071c0400dc3084a823f1eb61f78",
                    old+"Q29-inputs/manifest.json": "0bcffa7b7210a67a9562303a9d8d50ea7c6315b8a263a218e502ae8b52e46453",
                    old+"Q29-inputs/local-parent-joins.json": "04298592cfd6f45b981f50f5c25c3d414eb5e7a727f2c7e8e6848356bcd03b83",
                    base+"../person-teacher/cb/isear.json": "98e1db40cf3f2a08e649ab41a94c617ad66e780c8e74f9b6ff59050cbdc45055"}
            unit("G26", ["G26"], "jobs/G26/done.json", pins, needs_files=[base+"jobs/G25/done.json"],
                 filler=True, hours=3.9)
        elif name == "workstation_cpu":
            rec = read(prior / "closure.json")["G24"]
            unit("upload-G24", ["upload", "G24"], "copies/G24-uploaded.json",
                 {base+"jobs/G24/done.json": rec["pin"], base+"jobs/G24/rows.jsonl": rec["receipt"]["rowsPin"]})
            unit("handoff-G26", ["10", "11"], "blocks/11/workstation_gpu-launch.json", {},
                 needs_files=[base+"blocks/10/workstation_gpu/runner-exit.json",base+"jobs/G25/done.json"],
                 entry="scripts/w39_gpu_handoff.py")
            unit("upload-G25", ["upload", "G25"], "copies/G25-uploaded.json", {},
                 needs_files=[base+"jobs/G25/done.json",base+"blocks/10/workstation_gpu/runner-exit.json"])
        else:
            original = reg.PUBLIC.parent / "block-07"
            template = next(u for u in read(original/"spark_cpu.json")["units"] if u["id"]=="card-TP100-stories")
            pins = dict(template["inputPins"])
            pins[base+"cards/TP100-stories/result.json"] = read(original/"closure.json")["cards"]["TP100-stories"]["result.json"]
            gate_pins = {base+"jobs/Q45/done.json": "ac8c35a33a370e40ffad51eceeb55a28d7f4316d4d44d12fb669c9e09911fb23",
                         base+"copies/blog-order.json":"279324d0c42f716ab95b1c2fabc523c582cb6f85fbe577f317e75d131746197c"}
            for card, module, inputs in (("TP105-opening-count","w39_opening_count",gate_pins),
                    ("TP110-TP100-stories-agreed","w39_key_events",pins),("TP113-TP100-stories-tags-in","w39_key_events",pins)):
                unit("card-"+card, ["card",card], "cards/"+card+"/result.json", inputs, script="scripts/"+module+".py")
        reg.dump(folder / (name+".json"), q)
    carry = read(prior/"spark-gpu-carry.json")
    raw = (prior/"spark_gpu.json").read_bytes()
    if reg.sha(raw) != carry["queuePin"]:
        raise ValueError("Original Spark GPU registration differs")
    (folder/"spark_gpu.json").write_bytes(raw)
    reg.dump(folder/"spark-gpu-carry.json",carry)
    return folder


if __name__ == "__main__":
    print(build())
