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
PACKET45 = "TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md"
PIN45 = "e66856cd8f9a5c70fec3ff83e12c712ae7f2b1184ae02b6910642bcf431e9c27"
JOBS45 = {"G66", "G67", "Q93"}
READER_JOBS = {"Q91", "Q92", "G64", "G65"} | JOBS45


def new45(name):
    return name in JOBS45 or name.partition("-")[0] in {f"TP{i}" for i in range(202, 213)}


def registration45(root):
    require_pin(root / PACKET45, PIN45)
    rev = subprocess.check_output(["git","log","--diff-filter=A","-1","--format=%H","--",PACKET45],cwd=root,text=True).strip()
    if not rev or hashlib.sha256(subprocess.check_output(["git","show",rev+":"+PACKET45],cwd=root)).hexdigest()!=PIN45:
        raise ValueError("December 18 registration changed")
    return rev

SHEET16 = "TOMPATHY_0.3_ENGINE_PACKET_2026-12-16.md"
PIN16 = "a50a050b904209d184f48943ed2e12e95e44ab83513db664b8aa591beb623c8c"
LINE_PIN = "a9670189771d0f06064262da193ec5c41fc67fa7e6ce1325977fdc1a3f677043"
LOCAL16 = {"TP197-line", "TP197-cal-line", "TP197-signs", "TP197-table", "TP197-name",
           "TP200-find", "TP200-confirm", "TP198-cal", "TP198-next"}


def is_unit(name):
    stem = name.partition("-")[0]
    if new45(name) or name in LOCAL16 or name in ("TP197-bind", "TP198-bind"):
        return True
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
    if new45(name):
        from w39_week42_r45 import study
        require_pin(week.parents[1]/PACKET45,PIN45)
        return dict(study(week,name,dest,check),unit=name,packetPin=PIN45,bundlePin=BUNDLE_PIN)
    if name in ("TP183-qualify-spark", "TP183-qualify-workstation"):
        data = qualify(week, dest, check)
    elif name in ("TP198-cal", "TP198-next"):
        from w39_week42_negotiation16 import measure as negotiation16
        require_pin(week.parents[1] / SHEET16, PIN16)
        data = dict(negotiation16(week, name, dest, check), packet16Pin=PIN16)
    elif name in LOCAL16:
        from w39_week42_line16 import measure as local16
        require_pin(week.parents[1] / SHEET16, PIN16)
        data = dict(local16(week, name, dest, check), packet16Pin=PIN16)
    elif name == "TP184-reread":
        from w39_week42_r44_reread import measure as reread
        data = reread(week, check)
    elif name in ("TP197-bind", "TP198-bind"):
        from w39_week42_interrupt import measure as binding
        data = binding(week, name, check)
    elif name in ("TP185-halves", "TP185-replay"):
        from w39_week42_r44_pairs import crosscheck
        data = crosscheck(week, name, check)
    elif name.startswith("TP186-b-") and name not in ("TP186-b-cal", "TP186-b-bind"):
        from w39_week42_r44_isear import measure as isear_contrasts
        data = isear_contrasts(week, name, dest, check)
    elif name == "TP185-coping":
        from w39_week42_r44_pairs import coping
        data = coping(week, dest, check)
    elif name in ("TP185-cause", "TP185-expect"):
        from w39_week42_r44_next import answers
        data = answers(week, name, check)
    elif name == "TP187-nearest":
        from w39_week42_r44_next import nearest
        data = nearest(week, check)
    elif name == "TP191-match":
        from w39_week42_r44_next import matched
        data = matched(week, check)
    elif name.startswith(("TP185-first-", "TP185-table-")):
        from w39_week42_r44_pairs import description
        data = description(week, name, check)
    elif name == "TP187-cal":
        from w39_week42_r44_gradient import calibrate as gradient_controls
        data = gradient_controls(week, dest, check)
    elif name in ("TP187-gradient", "TP187-gradient-halves"):
        from w39_week42_r44_corners import measure as observed_gradient
        data = observed_gradient(week, name, check)
    elif name in ("TP188-cal-first", "TP188-cal-second"):
        from w39_week42_r44_strength import calibrate as strength
        data = strength(week, name, dest, check)
    elif name.startswith("TP188-lattice-") or (name.startswith("TP188-") and name.endswith("-first")):
        from w39_week42_r44_ranking import measure as rank_intensity
        data = rank_intensity(week, name, dest, check)
    elif name == "TP191-cal":
        from w39_week42_r44_match import calibrate as match_controls
        data = match_controls(dest, check)
    elif name == "TP195-cal":
        from w39_week42_r44_clarity import calibrate as clarity_cutoff
        data = clarity_cutoff(week, check)
    elif name in ("TP194-arm", "TP194-raw"):
        from w39_week42_r44_forecast import measure as forecast
        data = forecast(week, name, dest, check)
    elif name in ("TP190-cal", "TP190-share"):
        from w39_week42_r44_shares import measure as need_shares
        data = need_shares(week, name, check)
    elif name in ("TP186-full", "TP186-full-halves", "TP186-on", "TP186-on-without", "TP186-second") or (
            name.startswith("TP188-") and name.endswith("-second")):
        from w39_week42_r44_panels import measure as panels
        data = panels(week, name, dest, check)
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
    elif name == "TP193-drift":
        from w39_week42_r44_drift import measure as drift
        data = drift(week, check)
    elif name == "TP193-early-late":
        from w39_week42_r44_chronology import measure as chronology
        data = chronology(week, dest, check)
    elif name == "TP193-early-late-rot":
        from w39_week42_r44_chronology import rotations
        data = rotations(week, dest, check)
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
