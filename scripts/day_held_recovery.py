"""Bind and reuse the released TP87 control prefix without rescoring an orientation."""

import hashlib
import json

ORIGINAL = "08d4997a51241c35c8e723146a24416f9910f0f16fcd517fa87f6746f7d200e0"
INPUTS = "3f61479699caaf3f347a514262828dd8fa7155981c5eeeda37522f5547b2797c"


def file_pin(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def registrations(day, original):
    prior = day / (original + "-plan.json")
    old = day / (original + "-a")
    admission = day / (original + "-admission")
    armed = json.loads((admission / "armed.json").read_bytes())
    if armed["plan"] != file_pin(prior) or not (admission / "stopped.json").is_file():
        raise ValueError("Original registration or observer termination differs")
    files = {p.name for p in old.iterdir()}
    info = {
        "originalPlan": file_pin(prior),
        "observerStop": file_pin(admission / "stopped.json"),
    }
    if original != "TP87-held-controls":
        if files != {"STOP"}:
            raise ValueError("A superseded successor already started")
        return info
    if info["originalPlan"] != ORIGINAL:
        raise ValueError("Unexpected original TP87 controls registration")
    names = {
        f"{b}-{f}-{i:04d}.npz"
        for b in "ab"
        for f, n in (("trained", 1), ("iso", 40), ("rot", 40))
        for i in range(n)
    }
    metadata = {
        "exit-verification.json",
        "owner.json",
        "released.json",
        "failed.json",
        "bound-inputs.json",
        "progress.json",
    }
    if files != metadata | names:
        raise ValueError("Stopped control inventory changed")

    def read(name):
        return json.loads((old / name).read_bytes())

    if not all(
        read("exit-verification.json").get(k) is True
        for k in (
            "nativeExited",
            "releaseMatches",
            "localLeaseAbsent",
            "sharedLeaseAbsent",
        )
    ):
        raise ValueError("Missing original native release")
    owner = read("owner.json")["native"]
    if (owner["pid"], owner["created_ticks"]) != (151560, 134403815254334296) or read(
        "released.json"
    )["native"] != owner:
        raise ValueError("Unrecognized stopped worker")
    progress = read("progress.json")
    if (
        (progress["pairedSets"], progress["lastIndex"], progress["lastFamily"])
        != (81, 39, "iso")
        or not read("failed.json")["reason"].startswith("Resource gate:")
        or read("bound-inputs.json")["inputs"] != INPUTS
    ):
        raise ValueError("Different stopping boundary or source")
    info["prefixFiles"] = {name: file_pin(old / name) for name in sorted(names)}
    info["metadata"] = {name: file_pin(old / name) for name in sorted(metadata)}
    return info


def reserve_pending_reload(state, journal):
    """A paused workstation reader can reclaim its measured footprint on resume."""
    if not journal.is_file():
        return
    records = journal.read_bytes().splitlines()
    if not records:
        return
    last = json.loads(records[-1])
    if last["state"] == "pause":
        reserve = last["residentGiB"]
        required = state["requiredGiB"] + reserve
        state["readerReloadGiB"] = reserve
        state["requiredWithReloadGiB"] = required
        state["eligible"] = (
            state["eligible"] and state["headroom"]["commitGiB"] >= required
        )


def restore_pair(old, out, names, pins, trained):
    import io

    import numpy as np

    copied = []
    for name in names:
        raw = (old / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != pins[name]:
            raise ValueError("Saved control bytes changed")
        with np.load(io.BytesIO(raw), allow_pickle=False) as f:
            if set(f.files) != ({"stats", "corr"} if trained else {"stats"}):
                raise ValueError("Unexpected saved fields")
            arrays = {key: f[key] for key in f.files}
        if (
            arrays["stats"].shape != (101, 2, 23)
            or (trained and arrays["corr"].shape != (19, 19))
            or not all(np.isfinite(v).all() for v in arrays.values())
        ):
            raise ValueError("Incomplete saved control")
        copied.append((name, raw, arrays))
    for key, first in copied[0][2].items():
        if not np.allclose(first, copied[1][2][key], rtol=0, atol=0.001):
            raise ValueError("Preserved independent controls disagree")
    for name, raw, _ in copied:
        with (out / name).open("xb") as stream:
            stream.write(raw)
        if file_pin(out / name) != pins[name]:
            raise ValueError("Copied control differs")
