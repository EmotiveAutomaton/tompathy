"""Wait cheaply for a counted host CPU slot. A single actual job start ends the wait."""

import argparse
import subprocess
import sys
import time
from pathlib import Path

from rapid_cpu_dispatch import ROOT, VERIFIER, check, confirmed
from word_table_lane import identity, lease, now, pin, read, write


def capacity():
    sys.path[:0] = [str(Path("engine").resolve()), str(Path("../SoundingLine/sounding-line").resolve())]
    from runners.drive.cards.week5_policy_v2 import lease_paths, memory_reserve, shared_reservation
    from tompathy_engine.eval.back_half.resources import headroom

    paths = lease_paths()
    available = headroom()
    slots = 8 - int(shared_reservation()["active"])
    required = 14 + memory_reserve(paths)
    free = not Path(".local/bench/two-day-scoring.lock").exists()
    return {"at": now(), "headroom": available, "counted": len(paths), "capacity": slots,
            "requiredGiB": required, "localFree": free,
            "eligible": free and len(paths) < slots and min(available.values()) >= required}


def run(plan, expected):
    if pin(plan) != expected:
        raise ValueError("CPU admission registration differs")
    cfg = read(plan)
    ctl = plan.parent
    output = ROOT / (cfg["stage"] + "-" + cfg["attempt"])
    if output.exists() or (ctl/"armed.json").exists():
        raise FileExistsError("Existing bounded job or observer")
    with lease(ctl/"observer.lock"):
        owner = identity()
        write(ctl/"armed.json", {"owner":owner,"registrationPin":expected,"at":now()})
        try:
            while True:
                check()
                if (ctl/"STOP").exists():
                    raise RuntimeError("Owner stop in admission observer")
                state = capacity()
                write(ctl/"capacity.json", state)
                if state["eligible"]:
                    break
                time.sleep(120)
            for filename, digest in cfg["files"].items():
                if pin(Path(filename)) != digest:
                    raise ValueError("Registered CPU dependency changed before admission")
            subprocess.run([sys.executable,"-B","scripts/rapid_cpu.py",cfg["stage"],cfg["attempt"]],check=True)
            subprocess.run([sys.executable,str(VERIFIER),str(output),"--exit"],check=True)
            write(ctl/"complete.json",{"owner":owner,"at":now(),"sourceReceiptPin":confirmed(output)})
        except Exception as exc:
            write(ctl/"stopped.json",{"owner":owner,"at":now(),"reason":str(exc)})
            raise


if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("registration",type=Path)
    p.add_argument("sha256")
    args=p.parse_args()
    run(args.registration,args.sha256)
