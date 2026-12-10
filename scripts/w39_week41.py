"""Round 41 registration, operator precedence and guarded card dispatch."""

import os
import sys
from pathlib import Path

from w39_leg40_bundle import unpack

PACKET = "TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-05.md"
PACKET_PIN = "71651cac1b000de999b6b0707056382246a510c0a29b4a9386796c111b1ae0fc"
BUNDLE_PIN = "57cd0bad6451f4b4b0196780f8fb17b4f4ec2364e17ddc3308555c099e18db33"
HANDOFF_PIN = "c4882151bff4a76a62f24c7dbadc0b852f66a60e41dd5f0562d28a9e47641826"
FILLERS = {"G33", "G35", "G45", "G46", "G47", "Q74", "Q75", "Q76", "Q77"}
JOBS = {
    "G37": "blind", "Q63": "writing-sentences", "Q64": "cmv-utterances",
    "Q65": "negotiation-reasons", "Q66": "source-vectors",
    "Q67": "standing", "G38": "standing", "Q68": "standing-expanded", "G39": "standing-expanded",
    "Q69": "standards", "G40": "standards", "Q70": "hurt", "G41": "hurt",
    "Q71": "hurt-expanded", "G42": "hurt-expanded", "Q72": "battle-pilot", "G43": "battle-pilot",
    "Q73": "battle-expanded", "G44": "battle-expanded", "Q74": "replies", "G45": "replies",
    "Q75": "turns", "G46": "turns", "Q76": "uncapped-blogs", "Q77": "talk-pages", "G47": "talk-pages",
    "G33": "carried-need", "G35": "carried-timing",
}
CARDS = dict(zip(range(135, 160), (
    "bursts", "setpoint", "awards", "awards", "trait_need", "dyad", "topics_extra",
    "standing", "standards", "hurt", "values", "votes", "money", "product", "blind",
    "essay", "own_choice", "topics_extra", "halves", "second-reader", "grids",
    "plain-features", "atlas", "made-worlds", "rotations",
), strict=True))


def install(week, archive):
    unpack(week, archive, pin=BUNDLE_PIN, folder="bundle41", prefix="PREFLIGHT_2026-12-05",
           handoff="THEORY_HANDOFF_R41.md", handoff_pin=HANDOFF_PIN)


def use_operators(week, names=("bundle41", "bundle40", "bundle")):
    folders = [str((week / name / "ops").resolve()) for name in names]
    sys.path[:] = folders + [p for p in sys.path if p not in folders]
    original = os.environ.get("PYTHONPATH", "").split(os.pathsep)
    os.environ["PYTHONPATH"] = os.pathsep.join(folders + [p for p in original if p and p not in folders])
    for name, module in sys.modules.copy().items():
        if name.startswith("op_"):
            source = next((Path(p) / (name + ".py") for p in folders if (Path(p) / (name + ".py")).is_file()), None)
            if source is not None and Path(module.__file__).resolve() != source:
                raise RuntimeError(f"Previously imported a different {name}")
    return Path(folders[0])


def card(week, name, check):
    import word_table_lane as lane
    from w39_leg40 import selftests

    use_operators(week)
    if name == "selftests":
        return selftests(week, check, install=use_operators, dest_folder="week41", bundle=BUNDLE_PIN, count=16)
    from w39_week41_cards import work

    result = work(week, name, check)
    check()
    lane.write(week / "cards" / name / "result.json", result)
    return 0


if __name__ == "__main__":
    install(Path(sys.argv[1]), Path(sys.argv[2]))
