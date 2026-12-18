"""December 18 workstation exception. Every other block and job retains the owner hold."""
from hashlib import sha256


def released(week, block, job):
    hold = week / "workstation-gpu-hold.json"
    return (block.resolve() == (week/"week42/blocks/124/workstation_gpu").resolve()
            and job in {"G66", "G67"}
            and sha256(hold.read_bytes()).hexdigest() ==
            "fd8e24d6c6d7c93e7748bd8c19f43a2b1434bd699a16c8a4ff68cbb5d5a3170e"
            and not (block/"runner-exit.json").exists()
            and not (week/"jobs"/job/"done.json").exists())
