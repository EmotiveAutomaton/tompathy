"""Register Block 9 companion studies and carry the existing Spark GPU dispatcher."""
import json
import w39_register as reg


def read(path):
    return json.loads(path.read_bytes())


def build():
    parent = reg.PUBLIC.parent
    dest = parent / "block-09"
    if (reg.WEEK / "blocks/9/armed.json").exists() or not (reg.WEEK / "workstation-gpu-hold.json").is_file():
        raise ValueError("Expected a fresh block and an active workstation GPU reservation")
    packet, bundle = reg.freeze(9, dest)
    for lane in ("workstation_cpu", "workstation_gpu"):
        plan = reg.build(lane, packet, bundle, 9, dest)
        plan["units"] = []
        reg.dump(dest / (lane + ".json"), plan)

    plan = reg.build("spark_cpu", packet, bundle, 9, dest)
    template = plan["units"][0]
    plan["units"] = []
    code = read(dest / "spark-code.json")
    previous = {u["id"]:u for u in read(parent / "block-07/spark_cpu.json")["units"]}
    wave = previous["card-TP109-waves-scales"]["inputPins"]
    focus = dict(previous["card-TP109-support-balances"]["inputPins"])
    base = plan["week"] + "/"
    del focus[base + "replay/own_cross.ok"]
    focus[base+"replay/cell_contrast.ok"] = read(parent/"block-06/fixed-spark-inputs.json")["replay/cell_contrast.ok"]
    focus[base+"cards/TP92c/result.json"] = read(parent/"block-02/closure.json")["cards"]["TP92c"]["sourceReceiptPin"]
    for card in ("TP109-wave-event-impact","TP110-TP92c-shuffles","TP113-TP92c-length","TP113-TP92c-study"):
        atlas = card == "TP109-wave-event-impact"
        module = "scripts/w39_atlas.py" if atlas else "scripts/w39_focus_companions.py"
        pins = wave if atlas else focus
        plan["code"][module] = code[module]
        plan["units"].append(dict(template, id="card-"+card,cmd=template["cmd"][:4]+["card",card],
                                  needs=[],needs_files=list(pins),inputPins=pins,
                                  script=module,scriptPin=code[module],estimatedHours=None,filler=False,
                                  expected=[base+"cards/"+card+"/result.json"],report="docs/exchange/r48/R39-"+card+".md"))
    reg.dump(dest/"spark_cpu.json",plan)
    previous = parent/"block-08"
    queue = (previous/"spark_gpu.json").read_bytes()
    carry = read(previous/"spark-gpu-carry.json")
    if reg.sha(queue) != carry["queuePin"]:
        raise ValueError("Spark GPU queue changed")
    (dest/"spark_gpu.json").write_bytes(queue)
    reg.dump(dest/"spark-gpu-carry.json",carry)
    return dest


if __name__ == "__main__":
    print(build())
