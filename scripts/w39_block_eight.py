"""Prepare the eighth block's successor units without starting a runner."""

import json

import w39_register as reg

PREVIOUS = reg.PUBLIC.parent / "block-07"


def blog_gpu_units(gpu):
    """Select the registered G24 then G25 fillers on an owner-released GPU."""
    base = gpu["week"] + "/"
    template = next(u for u in gpu["units"] if u["id"] == "G13r")
    gpu["units"] = [dict(template, id="G24", cmd=template["cmd"][:4] + ["G24"],
                         expected=[base + "jobs/G24/done.json"],
                         report="docs/exchange/r48/R39-G24.md", estimatedHours=3.6,
                         needs=[], needs_files=[base + "copies/blog-order.json"],
                         inputPins={base + "copies/blog-order.json":
                                    "279324d0c42f716ab95b1c2fabc523c582cb6f85fbe577f317e75d131746197c"})]
    g25_inputs = {
        base + "cards/TP101/gate/gate.json": "d035a3cef7ed613bc2b1d9dd00e180cc01f35ed6d0eb2975be7f35c10743c429",
        base + "../rapid-20261127/Q31-registration.json": "6aa593aedf27e353db6751c652a166e0a76955e89185708866f45e0e51e31096",
    }
    gpu["units"].append(dict(template, id="G25", cmd=template["cmd"][:4] + ["G25"],
                             expected=[base + "jobs/G25/done.json"], estimatedHours=9.9,
                             needs=[], needs_files=list(g25_inputs), inputPins=g25_inputs,
                             report="docs/exchange/r48/R39-G25.md"))


def build(draft=True):
    dest = (reg.WEEK / "drafts" if draft else reg.PUBLIC.parent) / "block-08"
    if (reg.WEEK / "blocks/8/armed.json").exists():
        raise ValueError("Block 8 already armed")
    packet, bundle = reg.freeze(8, dest, draft=draft)
    old = json.loads((PREVIOUS / "spark_cpu.json").read_bytes())
    sources = {r["id"]: r for r in old["units"]}
    cpu = reg.build("spark_cpu", packet, bundle, 8, dest, draft=draft)
    code = json.loads((dest / "spark-code.json").read_bytes())
    example = cpu["units"][0]
    remote = cpu["week"] + "/"
    module = "scripts/w39_isear_agreement.py"
    cpu["code"][module] = code[module]
    cpu["units"] = [dict(example, id="card-TP77-isear",
                         cmd=example["cmd"][:4] + ["card", "TP77-isear"],
                         expected=[remote + "cards/TP77-isear/result.json"], needs=[],
                         needs_files=[remote + "copies/isear-agreement.json"],
                         script=module, scriptPin=code[module], filler=False, estimatedHours=None,
                         report="docs/exchange/r48/R39-TP77-isear.md")]
    for card, source in (("TP109-support-items", "TP109-support-balances"),
                         ("TP110-TP100-agreed", "TP113-TP100-tags-in")):
        prior = sources["card-" + source]
        unit = dict(prior, id="card-" + card, cwd=cpu["cwd"],
                    cmd=prior["cmd"][:-1] + [card],
                    expected=[cpu["week"] + "/cards/" + card + "/result.json"],
                    report="docs/exchange/r48/R39-" + card + ".md",
                    scriptPin=code[prior["script"]])
        cpu["code"][unit["script"]] = unit["scriptPin"]
        cpu["units"].append(unit)
    reg.dump(dest / "spark_cpu.json", cpu)

    local = reg.build("workstation_cpu", packet, bundle, 8, dest, draft=draft)
    example = local["units"][0]
    base = local["week"] + "/"
    pins = json.loads((dest / "workstation-code.json").read_bytes())
    local["units"] = []
    for kind in ("prepare", "upload"):
        key = kind + "-isear-agreement"
        script = module if kind == "prepare" else "scripts/w39_cpu.py"
        local["code"][script] = pins[script]
        prepared = base + "copies/isear-agreement.json"
        files = {base + "jobs/G23/done.json": "9b0ebd37c17ea38fab20c0daf1a7c899c95ab86a80424625083db41882c5cb79",
                 base + "../rapid-20261127/verified-Q29-87208aafd6bc/receipt.json":
                 "87208aafd6bc6345d6a8a3babf98e648d323b93823289b617d01cceb7c66653e"}
        local["units"].append(dict(example, id=key, cmd=example["cmd"][:4] + [kind, "isear-agreement"],
                                   script=script, scriptPin=pins[script], inputPins=files if kind=="prepare" else {},
                                   needs_files=list(files) if kind=="prepare" else [prepared],
                                   needs=[] if kind=="prepare" else ["prepare-isear-agreement"],
                                   expected=[prepared if kind=="prepare" else base+"copies/isear-agreement-uploaded.json"],
                                   filler=False, estimatedHours=None, report=f"docs/exchange/r48/R39-{key}.md"))
    reg.dump(dest / "workstation_cpu.json", local)

    gpu = reg.build("workstation_gpu", packet, bundle, 8, dest, draft=draft)
    if (reg.WEEK / "workstation-gpu-hold.json").is_file():
        if gpu["units"]:
            raise ValueError("Workstation GPU reservation requires an empty queue")
        reg.dump(dest / "workstation_gpu.json", gpu)
        return dest
    blog_gpu_units(gpu)
    reg.dump(dest / "workstation_gpu.json", gpu)
    return dest


if __name__ == "__main__":
    print(build())
