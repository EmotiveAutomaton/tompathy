"""Round 45 CPU dispatch. Import a unit only in its admitted slot."""
import importlib
import os
from pathlib import Path

import word_table_lane as lane
import r45_lock as lock

def compute(w,root,name,check):
    module = "r45_" + name.lower().replace("-", "_")
    if not name.startswith("TP") or not module.isidentifier() or not Path(__file__).with_name(module+".py").exists():
        raise ValueError("Unregistered unit")
    op=importlib.import_module(module)
    if op.HOST != ("W" if os.name=="nt" else "B"):
        raise ValueError("Wrong host")
    for unit in op.NEEDS:
        rec=lane.read(root/"results"/(unit+".json"))
        if rec["unit"]!=unit or rec["identity"]!=lock.IDENTITY or not rec["result"].get("eligible"):
            raise ValueError("Unqualified input "+unit)
    return op.run(w,root,check)
