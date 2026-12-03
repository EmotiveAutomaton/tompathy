"""Build the next five Spark CPU comparisons from their original source registrations."""
import json
import w39_register as reg
from w39_block_eight import blog_gpu_units


def read(path):
    return json.loads(path.read_bytes())


def build(draft=True):
    root = reg.PUBLIC.parent
    dest = (reg.WEEK / "drafts" if draft else root) / "block-10"
    if (reg.WEEK / "blocks/10/armed.json").exists():
        raise ValueError("Block 10 already armed")
    packet, bundle = reg.freeze(10, dest, draft=draft)
    for lane in ("workstation_cpu", "workstation_gpu"):
        plan = reg.build(lane, packet, bundle, 10, dest, draft=draft)
        if lane == "workstation_gpu" and not (reg.WEEK / "workstation-gpu-hold.json").exists():
            blog_gpu_units(plan)
        else:
            plan["units"] = []
        reg.dump(dest / (lane + ".json"), plan)

    plan = reg.build("spark_cpu", packet, bundle, 10, dest, draft=draft)
    template = plan["units"][0]
    plan["units"] = []
    code = read(dest / "spark-code.json")
    previous = {u["id"]: u for n in ("06","07") for u in read(root / ("block-" + n) / "spark_cpu.json")["units"]}
    original = read(root / "block-06/closure.json")["cards"]
    base = plan["week"] + "/"
    units = [("TP109-wave-concern-items", "TP109-waves-scales")]
    for arm in ("TP110-TP102c-agreed", "TP113-TP102c-tags-in"):
        units.extend((arm + "-" + k, "TP102c-" + k) for k in ("chat", "events"))
    for card, source in units:
        prior = previous["card-" + source]
        module = prior["script"]
        pins = dict(prior["inputPins"])
        if source.startswith("TP102c-"):
            pins[base + "cards/" + source + "/result.json"] = original[source]["result.json"]
        plan["code"][module] = code[module]
        plan["units"].append(dict(template, id="card-"+card, cmd=template["cmd"][:4]+["card",card],
                                  needs=[], needs_files=list(pins), inputPins=pins,
                                  script=module, scriptPin=code[module], estimatedHours=None, filler=False,
                                  expected=[base+"cards/"+card+"/result.json"], report="docs/exchange/r48/R39-"+card+".md"))
    reg.dump(dest/"spark_cpu.json", plan)
    carry = read(root/"block-09/spark-gpu-carry.json")
    queue = (root/"block-09/spark_gpu.json").read_bytes()
    if reg.sha(queue) != carry["queuePin"]:
        raise ValueError("Carried Spark GPU registration changed")
    (dest/"spark_gpu.json").write_bytes(queue)
    reg.dump(dest/"spark-gpu-carry.json", carry)
    return dest


if __name__ == "__main__":
    print(build())
