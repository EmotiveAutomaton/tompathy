"""Prepare the CoSoWELL atlas, talk-page prefix and registered GPU successors."""

import json

import w39_register as reg
from day_archive_jobs import AREA, FILES, WIKI
from w39_selected_field import GATE
from w39_social import SURVEY
from w39_source import ARCHIVE, COSO
from w39_standing_inputs import Q33_RECEIPT
from w39_talk_order import SALT_PIN


def build(draft=True):
    week = reg.WEEK
    if (week / "blocks/12/armed.json").exists():
        raise ValueError("Block 12 already armed")
    public = reg.PUBLIC.parent
    dest = (week / "drafts" if draft else public) / "block-12"
    packet, bundle = reg.freeze(12, dest, draft=draft)
    coso_prior = json.loads((public / "block-05/spark_cpu.json").read_bytes())
    coso_inputs = next(u["inputPins"] for u in coso_prior["units"] if u["id"] == "card-TP97a")
    for name in ("spark_cpu", "workstation_cpu", "spark_gpu", "workstation_gpu"):
        q = reg.build(name, packet, bundle, 12, dest, draft=draft)
        host = name.split("_")[0]
        code = json.loads((dest / (host + "-code.json")).read_bytes())
        template = q["units"][0]
        q["units"] = []
        root = q["week"] + "/"

        def add(label, args, output, pins, *, script=None, entry=None, waits=(), needs=(), hours=None):
            entry = entry or template["cmd"][2]
            script = script or entry
            q["code"].update({path: code[path] for path in (script, entry)})
            q["units"].append(dict(template, id=label, cmd=[*template["cmd"][:2], entry, q["week"], *args],
                                   expected=[root + output], script=script, scriptPin=code[script],
                                   inputPins=pins, needs_files=[*pins, *(root + p for p in waits)],
                                   needs=list(needs), filler=name.endswith("_gpu"), estimatedHours=hours,
                                   report="docs/exchange/r48/R39-" + label.removeprefix("card-") + ".md"))

        if name == "spark_cpu":
            pins = {k: v for k, v in coso_inputs.items()
                    if any(key in k for key in ("replay/own_cross", "sources/", "jobs/Q37/"))}
            pins.update({root + "jobs/Q37-coso-vectors/" + COSO + "/done.json":
                         "8e5b6a0b1abdc89546419260240e3de76e5cd1c11a7a23b7140aed6238175fc4",
                         (ARCHIVE / COSO / "raw/cosowell_survey_v2_numericVar.csv").as_posix(): SURVEY})
            add("card-TP109-coso-social", ["card", "TP109-coso-social"], "cards/TP109-coso-social/result.json",
                pins, script="scripts/w39_atlas.py")
            add("prepare-G27-order", ["prepare", "G27-order"], "copies/G27-order.json", {
                (AREA / WIKI).as_posix(): FILES[WIKI],
                root + "../day-20261128/archive/Q33-private-salt": SALT_PIN,
                root + "../day-20261128/archive-b/jobs/Q33/receipt.json": Q33_RECEIPT},
                script="scripts/w39_talk_order.py")
            # Reuse the source-bound TP102c inputs and original primary result from Block 10.
            prior = json.loads((public / "block-10/spark_cpu.json").read_bytes())
            for panel in ("chat", "events"):
                ref = next(u for u in prior["units"] if u["id"] == "card-TP113-TP102c-tags-in-" + panel)
                card = "TP113-TP102c-length-" + panel
                inputs = {**ref["inputPins"], root + "../rapid-20261127/inputs/inputs.json":
                          "83534f034bd19546448fad6e0437ecd4d4397ebb0b576ec9ddd3ee2ace331ce2"}
                add("card-" + card, ["card", card], "cards/" + card + "/result.json", inputs,
                    script="scripts/w39_anxiety_loss.py")
        elif name == "workstation_cpu":
            q["environment"]["W39_SPARK_SSH_CONFIG"] = (week / "blocks/11/spark.conf").as_posix()
            add("upload-G26", ["upload", "G26"], "copies/G26-uploaded.json", {},
                waits=["jobs/G26/done.json", "blocks/11/workstation_gpu/runner-exit.json"])
            add("fetch-G27-order", ["fetch", "G27-order"], "copies/G27-order.json", {})
            add("handoff-G27", ["11", "12"], "blocks/12/workstation_gpu-launch.json", {},
                entry="scripts/w39_gpu_handoff.py", needs=["fetch-G27-order"],
                waits=["jobs/G26/done.json", "blocks/11/workstation_gpu/runner-exit.json"])
        elif name == "workstation_gpu":
            add("G27", ["G27"], "jobs/G27/done.json", {}, script="scripts/w39_talk_order.py",
                waits=["copies/G27-order.json", "copies/G27-order.jsonl.gz", "jobs/G26/done.json",
                       "blocks/11/workstation_gpu/runner-exit.json"], hours=6.0)
        else:
            add("Q46", ["Q46"], "jobs/Q46/done.json", {
                root + "cards/TP101/gate/gate.json": GATE,
                root + "../rapid-20261127/Q31-registration.json":
                "6aa593aedf27e353db6751c652a166e0a76955e89185708866f45e0e51e31096",
                root + "../rapid-20261127/Q31-selection.json":
                "f6cd1441c97544f9dd2a0d921e052c7cf564707d98eeb0df84736da015a897dc"},
                waits=["jobs/Q24b/done.json", "blocks/5/spark_gpu/runner-exit.json"], hours=8.3)
        reg.dump(dest / (name + ".json"), q)
    return dest


if __name__ == "__main__":
    print(build())
