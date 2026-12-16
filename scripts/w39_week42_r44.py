"""Round 44 registration and receipts within the existing counted lanes."""
import hashlib
import subprocess
import sys
from zipfile import ZipFile

import word_table_lane as lane
from rapid_gpu import require_pin

PACKET = "TOMPATHY_0.3_ENGINE_PACKET_2026-12-15.md"
ADDENDUM = "TOMPATHY_0.3_ENGINE_ADDENDUM_2026-12-15_B.md"
BUNDLE = "PREFLIGHT_2026-12-15.zip"
PACKET_PIN = "e532684343c7dabb678a03d825c6ae11859a0e7bfb5fab8e4058a65159d23545"
ADDENDUM_PIN = "696d21d42afded9337381932eb33c8df2894a841b8f985be4b6340d20426c54d"
BUNDLE_PIN = "5a160168e1bac31e3a3ca8a4358fbdd04ec0065181488d898c340a3e4325743c"
READER_JOBS = {"Q91", "Q92", "G64", "G65"}


def is_unit(name):
    stem = name.partition("-")[0]
    return name in READER_JOBS or name == "TP181-status" or (
        stem.startswith("TP") and stem[2:].isdigit() and 183 <= int(stem[2:]) <= 196
    )


def registration(root):
    commit = subprocess.check_output(
        ["git", "log", "--diff-filter=A", "-1", "--format=%H", "--", PACKET],
        cwd=root, text=True,
    ).strip()
    for path, pin in [(PACKET, PACKET_PIN), (ADDENDUM, ADDENDUM_PIN),
                      ("docs/exchange/" + BUNDLE, BUNDLE_PIN)]:
        require_pin(root / path, pin)
        blob = subprocess.check_output(["git", "show", commit + ":" + path], cwd=root)
        if not commit or hashlib.sha256(blob).hexdigest() != pin:
            raise ValueError("Round 44 registration differs: " + path)
    return commit


def qualify(week, dest, check):
    from w39_leg40_bundle import unpack
    from w39_week42 import suite

    archive = week / "week42/intake" / BUNDLE
    require_pin(archive, BUNDLE_PIN)
    with ZipFile(archive) as bundle:
        readme = bundle.read("PREFLIGHT_2026-12-15/README.txt")
    unpack(week, archive, pin=BUNDLE_PIN, folder="bundle44", prefix="PREFLIGHT_2026-12-15",
           handoff="README.txt", handoff_pin=hashlib.sha256(readme).hexdigest())
    result = {}
    for label, mode in [("selftests", "--selftests"), ("replay", "--all"), ("calls", "--calls")]:
        folder = dest / label
        folder.mkdir(exist_ok=True)
        receipt = folder / "receipt.json"
        if receipt.exists():
            row = lane.read(receipt)
            if row["mode"] != mode or row["bundlePin"] != BUNDLE_PIN:
                raise ValueError("Unbound qualification receipt")
        else:
            row = suite(week, folder, mode, check, round44=True)
            lane.write(receipt, row)
        result[label] = row
    return result


def measure(week, name, dest, check):
    sys.path.insert(0, str(week / "bundle44/ops"))
    if name in ("TP183-qualify-spark", "TP183-qualify-workstation"):
        data = qualify(week, dest, check)
    elif name == "TP184-reread":
        from w39_week42_r44_reread import measure as reread
        data = reread(week, check)
    elif name == "TP195-cal":
        from w39_week42_r44_clarity import calibrate as clarity_cutoff
        data = clarity_cutoff(week, check)
    elif name == "TP186-bind":
        from w39_week42_r44_inputs import onlookers
        data = onlookers(week, check)
    elif name in ("TP187-build", "TP188-build", "TP191-build"):
        from w39_week42_r44_builds import build
        data = build(week, name, check)
    elif name in ("TP193-traits", "TP190-build"):
        from w39_week42_r44_shares import build, traits
        data = (traits if name == "TP193-traits" else build)(week, check)
    elif name in ("TP190-bind", "TP193-blogfields", "TP193-dated"):
        from w39_week42_r44_inventory import blogs, diary, singles
        data = {"TP190-bind": lambda: singles(week, check),
                "TP193-blogfields": lambda: blogs(week, check),
                "TP193-dated": lambda: diary(check)}[name]()
    elif name in ("TP195-list", "TP195-length"):
        from w39_week42_r44_inputs import length, list_pairs
        data = list_pairs(week, dest, check) if name.endswith("-list") else length(week, check)
    elif name == "TP193-early-late":
        from w39_week42_r44_chronology import measure as chronology
        data = chronology(week, dest, check)
    elif name in ("TP189-gate-B", "TP189-gate-W"):
        from w39_week42_r44_gate import measure as gate
        data = gate(week, name, check)
    elif name.startswith(("TP184-cal-", "TP185-cal-", "TP186-cal-")) or name in ("TP189-cal", "TP186-b-cal"):
        from w39_week42_r44_cal import calibrate

        data = calibrate(week, name, dest, check)
    else:
        from w39_week42_r44_bind import bind

        data = bind(week, name, dest, check)
    return dict(data, unit=name, packetPin=PACKET_PIN, bundlePin=BUNDLE_PIN,
                addendumPin=ADDENDUM_PIN)
