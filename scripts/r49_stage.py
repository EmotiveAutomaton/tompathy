"""Round 49 receipt boundaries. A second phase is never a second study unit."""

import hashlib
import json

UNIT = "TP287-cones-and-words"
PHASE = "projection"


def split_request(arguments):
    args = list(arguments)
    if PHASE in args:
        if args != [UNIT, PHASE]:
            raise ValueError("only the standalone speech projection has a second phase")
        return [UNIT], PHASE
    if not args or len(set(args)) != len(args):
        raise ValueError("missing or repeated unit")
    return args, None


def result_path(root, unit, phase=None):
    if phase is None:
        return root / "results" / (unit + ".json")
    if unit != UNIT or phase != PHASE:
        raise ValueError("unregistered phase")
    return root / "results" / PHASE / (unit + ".json")


def pin(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def verified(root, unit, phase=None):
    """Read only the exact signed receipt after the native release verifier has run."""
    path = result_path(root, unit, phase)
    row = read(path)
    block = row["block"]
    directory = root / block
    verification = read(root / (block + "-verified.json"))
    plan = read(directory / "plan.json")
    owner = read(directory / "owner.json")
    if (
        not verification["ok"]
        or not verification["nativeExited"]
        or verification["block"] != block
        or verification["plan"] != plan
        or verification["released"]["native"] != owner["native"]
        or verification["released"] != read(directory / "released.json")
        or verification["results"][unit] != [row, pin(path)]
        or row["plan"] != pin(directory / "plan.json")
        or row["unit"] != unit
        or row["owner"] != plan["owner"]
        or row["identity"] != "r49/dec30a"
        or plan["identity"] != row["identity"]
        or plan["block"] != block
        or unit not in plan["units"]
        or plan.get("phase") != phase
        or plan["registration"] != pin(root / "registration.json")
    ):
        raise ValueError("parent lacks a verified release or matching pins")
    return row["result"]


def prepare(root, arguments):
    """Fail closed before reserving a block name. The native lease stays authoritative."""
    units, phase = split_request(arguments)
    allowed = read(root / "registration.json")["units"]
    if any(k not in allowed for k in units):
        raise ValueError("unregistered unit")
    if any(result_path(root, k, phase).exists() for k in units):
        raise FileExistsError("phase already has a receipt")
    if (root.parents[1] / "bench/two-day-scoring.lock").exists():
        raise RuntimeError("workstation CPU lease occupied")
    if phase is not None:
        parent = verified(root, UNIT)
        if (
            parent["phase"] != "support"
            or not parent["partial"]
            or not parent["bank"]["passed"]
            or not parent["empirical"]
            or parent["distilled"]
        ):
            raise ValueError("support did not qualify a projection")
        expected = {"supported": "discrete", "against": "continuous"}.get(
            parent["sources"]["seamless"]["status"]
        )
        if expected is None or expected != parent["eligibleTarget"]:
            raise ValueError("target route mismatch")
    else:
        if "TP287-swap-cal" in units:
            verified(root, "TP287-extract")
        if "TP287-infoloss-audit" in units:
            verified(root, "TP287-swap-cal")
        if "TP287-ext-formants" in units:
            if "TP287-infoloss-audit" in units:
                if units.index("TP287-infoloss-audit") > units.index(
                    "TP287-ext-formants"
                ):
                    raise ValueError("formant audit must come before its companion")
            else:
                verified(root, "TP287-infoloss-audit")
        if UNIT in units:
            for name in ("TP287-infoloss-audit", "TP287-ext-formants"):
                verified(root, name)
            for name in ("TP287-cal", "TP287-supportgate-cal"):
                if not verified(root, name)["passed"]:
                    raise ValueError("failed synthetic prerequisite")
    return units, phase
