"""Register the third block and bind its continuing Spark GPU dispatcher."""

import json
from copy import deepcopy

import w39_register as reg
from w39_source import SUPPORT, WAVES

PREVIOUS = reg.PUBLIC.parent / "block-02"
DEST = reg.PUBLIC.parent / "block-03"
RECEIPTS = {
    "replay/own_cross.ok": "d546eaba3db700a19327e181ebe09166162315c322a9cdb24baf17925c0291cc",
    "replay/waves.ok": "225f6d32680d809aacaf796032151dc5a85df19943effd28240fcfc9f47f774f",
    "replay/taught.ok": "fbdce6b42129715996c225592c6a76ce34ea554b794e0e79e331a50f524ca6d5",
    "jobs/G17/done.json": "f2669f62fadb555cca02f2db0555f07a51bff7ff5f1aca32634795c94b7c2486",
    "jobs/Q38/done.json": "14393fdbc39df692acec79ec6c6509348490f93cc3845a749020614d51dc1dbf",
    "copies/events.json": "fc7525d427e87c5d212c0899392cf2d2e233c84b9c947987372c5c48a75a0228",
    "copies/foundational-need-support.json": "30636e4aa635dda150afdf598b284d6bec9cb76bee07dfc8f2c80d8cb98ef30e",
    "copies/real-world-worry-waves.json": "197f9b473857ae6dace8696820cc7a46e660361195db0b180a846b9e7965abd5"
}


def register():
    if not (reg.WEEK / "workstation-gpu-hold.json").is_file():
        raise ValueError("This registration requires the workstation GPU reservation")
    rec = json.loads((PREVIOUS / "closure.json").read_bytes())
    observed = json.loads((reg.WEEK / "block2-observed.json").read_bytes())
    packet, bundle = reg.freeze(3, DEST)

    def plan(lane):
        return reg.build(lane, packet, bundle, 3, DEST)

    cpu = plan("spark_cpu")
    pins = dict(RECEIPTS)
    for slug in (SUPPORT, WAVES):
        pins[f"sources/{slug}.json"] = rec["sources"]["source-" + slug]["receiptPin"]
        pins[f"jobs/Q37/{slug}/done.json"] = rec["jobs"]["Q37-" + slug]["sourceReceiptPin"]
    pins["copies/carry/manifest.json"] = rec["transfer"]["manifest"]
    manifest = json.loads((DEST / "spark-code.json").read_bytes())
    template = next(x for x in cpu["units"] if x["id"] == "card-TP101")
    cpu["units"] = []

    def add(card, module, inputs, needs=()):
        u = deepcopy(template)
        script = f"scripts/{module}.py"
        cpu["code"][script] = manifest[script]
        u.update(id="card-" + card, script=script, scriptPin=manifest[script],
                 cmd=[*template["cmd"][:-1], card], needs=list(needs),
                 expected=[reg.REMOTE + f"/cards/{card}/result.json"],
                 needs_files=[reg.REMOTE + "/" + key for key in inputs],
                 inputPins={reg.REMOTE + "/" + key: pins[key] for key in inputs},
                 report=f"docs/exchange/r48/R39-{card}.md")
        cpu["units"].append(u)

    def source(slug):
        return [f"sources/{slug}.json", f"jobs/Q37/{slug}/done.json"]

    add("TP94a", "w39_waves", ["replay/own_cross.ok", *source(WAVES)])
    add("TP94bcde", "w39_waves", ["replay/waves.ok", *source(WAVES)])
    add("TP107a", "w39_taught", ["replay/taught.ok", *source(WAVES)])
    add("TP107b", "w39_taught", ["replay/taught.ok", *source(SUPPORT)], ["card-TP107a"])
    add("TP107c", "w39_taught", ["replay/taught.ok", "copies/carry/manifest.json",
                                 "copies/events.json"], ["card-TP107a"])
    add("TP101", "w39_field_gate", ["jobs/G17/done.json", "jobs/Q38/done.json",
                                     "copies/carry/manifest.json"])
    reg.dump(DEST / "spark_cpu.json", cpu)
    local = plan("workstation_cpu")
    local["units"] = [u for u in local["units"] if u["id"] in ("fetch-" + SUPPORT, "fetch-" + WAVES)]
    for u in local["units"]:
        u["transferReceiptPin"] = pins["copies/" + u["cmd"][-1] + ".json"]
    reg.dump(DEST / "workstation_cpu.json", local)
    gpu = plan("workstation_gpu")
    if gpu["units"]:
        raise ValueError("The workstation GPU must stay available")
    reg.dump(DEST / "workstation_gpu.json", gpu)
    old = (PREVIOUS / "spark_gpu.json").read_bytes()
    live = observed["lanes"]["spark_gpu"]["state"]
    if reg.sha(old) != live["queuePin"] or not rec["continuingGPU"]["nativeVerified"]:
        raise ValueError("Cannot bind the active dispatcher")
    (DEST / "spark_gpu.json").write_bytes(old)
    reg.dump(DEST / "gpu-carry.json", {
        "originalQueue": "docs/exchange/r39/block-02/spark_gpu.json",
        "sha256": reg.sha(old), "dispatcher": live["owner"], "reader": observed["active"]["owner"],
        "observedUTC": rec["observedUTC"], "remaining": [u["id"] for u in json.loads(old)["units"]
            if live["units"][u["id"]]["state"] in ("running", "pending", "retry_wait")],
        "disposition": "Retain the original dispatcher for Q40, Q44 and its registered fillers. This queue is a reference and must not be launched again.",
    })


if __name__ == "__main__":
    register()
