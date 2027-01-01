"""Round 50 primary phase. No deadline. Keep qualification and study permits distinct."""
import hashlib
import json
import shutil
from pathlib import Path

from r50_lock import IDENTITY, PACKET

END = None


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(root, block, shared=()):
    root = Path(root).resolve()
    if (root.parts[-2:] != ("r50", "jan01a") or not block.startswith("jan01a-")
            or Path(block).name != block or "/" in block or "\\" in block):
        raise ValueError("Wrong primary identity")
    binding = json.loads((root/"STAGE1").read_bytes())
    if (binding["phase"], binding["identity"], binding["packet"], binding["end"]) != (
        "stage1", IDENTITY, PACKET, END
    ):
        raise ValueError("Registration mismatch")
    q = json.loads((root/"qualification.json").read_bytes())
    h = hashlib.sha256(json.dumps(q, sort_keys=True).encode()).hexdigest()
    if q["phase"]!="stage0" or h!=binding["qualCanonical"] or q["packet"]!=PACKET:
        raise ValueError("Qualification identity mismatch")
    if binding["lock"] != digest(Path(__file__)):
        raise ValueError("Primary lock mismatch")
    for directory in (root.parent, root, root/block, *shared):
        for name in ("STOP", "SAFETY_STOP"):
            if (Path(directory)/name).exists():
                raise RuntimeError("Owner or safety stop")
    if shutil.disk_usage(root).free < 20 * 2**30:
        raise RuntimeError("Research disk floor")
    return binding


def permit(root, plan):
    """Authorize only a reviewed component and exact local evidence chain."""
    block = plan["block"]
    reg = check(root, block)
    if (plan["phase"]!="stage1" or plan["authorization"]!=digest(root/"STAGE1")
            or reg["protocol"]!=plan["protocol"] or reg["review"]!=plan["review"]):
        raise ValueError("Unregistered primary plan")
    entry = reg["jobs"][plan["job"]]
    path = root/block/"request.json"
    if not entry["ready"] or digest(path)!=entry["plan"]:
        raise ValueError("Missing prerequisite or job request")
    request = json.loads(path.read_bytes())
    for key in ("job","lane","step","units","component","parents"):
        if request[key]!=plan[key]:
            raise ValueError("Mismatched "+key)
    for name, expected in request["parents"].items():
        if expected!=reg["parents"][name] or expected!=digest(root/"results"/(name+".json")):
            raise ValueError("Nonmatching parent")
    for name, expected in request["scripts"].items():
        if plan["scripts"][name]!=expected or expected!=reg["scripts"][name]:
            raise ValueError("Operator changed")
    return reg
