"""Durable serial map for the unchanged Round 43 pf_adds table builder."""

import hashlib
import importlib
import json
import os
import sys
from contextlib import nullcontext
from pathlib import Path


def encode(x):
    return json.dumps(x, sort_keys=True, allow_nan=False).encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def publish(path, value):
    temp = path.with_suffix(".pending")
    with temp.open("wb") as handle:
        handle.write(encode(value))
        handle.flush()
        os.fsync(handle.fileno())
    temp.replace(path)


class Worlds:
    def __init__(self, folder, identity):
        self.folder, self.identity = folder, identity

    def map(self, one, jobs, chunksize):
        jobs = list(jobs)
        d = self.folder / "worlds"
        d.mkdir(exist_ok=True)
        manifest = dict(self.identity, order=digest(encode(jobs)), total=len(jobs))
        pin = digest(encode(manifest))
        binding = d / "binding.json"
        if not binding.exists():
            if any(d.glob("*.json")):
                raise ValueError("Unbound calibration checkpoints")
            publish(binding, manifest)
        if digest(binding.read_bytes()) != pin:
            raise ValueError("Changed calibration inputs or code")
        results = []
        for i, job in enumerate(jobs):
            path = d / f"{i:05d}.json"
            if path.exists():
                saved = json.loads(path.read_bytes())
                result = saved["result"]
                if saved["pin"] != digest(encode([pin, result])):
                    raise ValueError("Changed calibration checkpoint")
            else:
                result = one(job)
            if tuple(result[:2]) != tuple(job):
                raise ValueError("Calibration checkpoint order mismatch")
            fresh = not path.exists()
            if fresh:
                publish(path, {"result": result, "pin": digest(encode([pin, result]))})
            results.append(result)
            if fresh or i + 1 == len(jobs):
                publish(self.folder / "progress.json",
                        {"rows": i + 1, "total": len(jobs), "binding": pin})
        return results


def run(bundle, dependencies):
    if os.environ["PF_PROCS"] != "1":
        raise ValueError("Only serial calibration is authorized")
    sys.path[:0] = [str(bundle), str(bundle / "ops")]
    model = importlib.import_module("pf_adds")
    inputs = [Path(x.__file__).resolve() for x in (model, model.pf_lead, model.op_lead)]
    expected = [bundle / x for x in ("pf_adds.py", "pf_lead.py", "ops/op_lead.py")]
    if inputs != expected:
        raise ValueError("Wrong calibration source")
    identity = {
        "dependencies": dependencies,
        "code": {p.name: digest(p.read_bytes()) for p in [*inputs, Path(__file__)]},
        "settings": {k: v for k, v in os.environ.items() if k.startswith("PF_") and k != "PF_OUT"},
        "numpy": model.np.__version__,
        "python": sys.version,
    }
    worlds = Worlds(Path(os.environ["PF_OUT"]).parent, identity)
    original = model.Pool
    model.Pool = lambda _: nullcontext(worlds)
    try:
        model.main()
    finally:
        model.Pool = original


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(), json.loads(sys.argv[2]))
