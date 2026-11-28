"""File the source-bound TP81 count interval and the two registered family tests."""

from day_land_ceilings import LIMIT, verified
from rapid_cpu_dispatch import ROOT
from rapid_family import SHEET, render
from rapid_land import PUBLIC, put
from tompathy_engine.eval.evidence import append
from word_table_lane import pin, read, write


def main():
    from day_cpu import DAY

    card = (
        "TP81-family-confirm"
        if (DAY / "TP81-family-confirm-plan.json").exists()
        else "TP81-family"
    )
    source, receipt, tests = verified(card)
    parent = read(PUBLIC / "readers-tp81-ceilings-2026-11.json")
    if receipt["source"]["sourceReceiptPin"] != parent["sourceReceiptPin"]:
        raise ValueError("Previous TP81 public result is different")
    public = PUBLIC / "readers-tp81-family-2026-11.json"
    ledger = "E-TP81-FAMILY-20261128"
    put(
        public,
        {
            "card": "TP81",
            "ledger": ledger,
            "sourceReceiptPin": source,
            "originalReceiptPin": parent["sourceReceiptPin"],
            "buildAPin": receipt["buildA"],
            "buildBPin": receipt["buildB"],
            "comparisonPin": receipt["comparison"],
            "registrationPin": receipt["registration"],
            "tests": tests,
        },
    )
    row = tests["thread"]
    append(
        PUBLIC / "EVIDENCE_LEDGER.jsonl",
        {
            "id": ledger,
            "date": "2026-11-28",
            "family": "Round 38 reader measurements",
            "claims": ["P5", "S3"],
            "question": "How uncertain is the count of output–trait ceilings below 0.20?",
            "data": public.as_posix(),
            "estimate": {"tests": tests, "sourceReceiptPin": source},
            "interval": row["interval"],
            "bar": "At least 73 or more than 100 of 145 low ceilings.",
            "verdict": "Both point predictions miss. See the one-sided tests and near-bar assessments.",
            "limit": LIMIT,
        },
    )
    file = ROOT / "TP78-measurements.json"
    measured = read(file)
    for claim, r in tests.items():
        key = "TP81." + claim
        entry = {
            "estimate": f"{r['value']:.0f} of 145 low ceilings, 95% writer interval {r['interval']}.",
            "p": r["pAboveBar"],
            "against": True,
            "verdict": "Point prediction missed. "
            + (
                "Unresolved near the bar."
                if r["nearBar"]
                else "Registered direction missed."
            ),
        }
        previous = measured.get(key, {})
        if previous.get("p") is not None and previous != entry:
            raise ValueError("Preserve a different existing family result")
        measured[key] = entry
    sheet = render(measured)
    write(file, measured)
    SHEET.write_text(sheet, encoding="utf8", newline="\n")
    print(public.as_posix(), pin(public), source)


if __name__ == "__main__":
    main()
