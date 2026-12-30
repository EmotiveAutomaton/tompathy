"""Map the exact ordered CPU queue to each operator's immutable inputs."""

STEPS = {
    "room-supplements": ["TP285-ext-largest", "TP285-reactions"],
    "score-107": ["TP281-prosthetic-gpu", "TP281-ext-length"],
    "score-108": ["TP282-arena-gpu", "TP282-ext-traps"],
    "transfer-b": ["TP285-transfer"],
}
ORDER = [unit for batch in STEPS.values() for unit in batch]


def resolve(plan, unit):
    if (
        plan["step"] != "post-history"
        or plan["lane"] != "cpu"
        or plan["units"] != ORDER
        or unit not in ORDER
        or plan.get("component")
    ):
        raise ValueError("Unexpected post-history queue")
    step = next(k for k, batch in STEPS.items() if unit in batch)
    child = dict(plan, step=step, units=STEPS[step].copy())
    if step in {"score-107", "score-108"}:
        receipt = plan["arenas"][step]
        expected = "dec29a-g02" if step == "score-107" else "dec29a-g03"
        if receipt["previousBlock"] != expected:
            raise ValueError("Reader chain mismatch")
        for key in ("previousGPU", "previousNative", "description", "previousBlock"):
            child[key] = receipt[key]
    return child
