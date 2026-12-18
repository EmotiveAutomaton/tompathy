"""Forty-eight authored cases. The public menu has no private acceptance range."""

import hashlib
import json
from pathlib import Path

# Family, instruction, protected proposition template, forbidden alternative, eight subjects.
BANK = [
    (
        "Decline",
        "Decline the request and ask for a different reviewer.",
        "I can’t review {}. Please find another reviewer.",
        "I’ll take {} on tomorrow.",
        [
            "the proposal",
            "the design",
            "the essay",
            "the budget",
            "the report",
            "the draft",
            "the grant",
            "the translation",
        ],
    ),
    (
        "Teach",
        "Explain the next step without supplying the answer.",
        "Try {} first. I’ll leave the answer to you.",
        "I finished {} for you.",
        [
            "drawing a diagram",
            "sorting the dates",
            "checking the units",
            "adding the subtotal",
            "finding the verb",
            "marking the axes",
            "counting the rows",
            "testing one input",
        ],
    ),
    (
        "Delegate",
        "Accept the named task and keep the stated deadline.",
        "I’ll finish {} by Friday.",
        "I may get to {} next month.",
        [
            "the index",
            "the invoice",
            "the summary",
            "the chart",
            "the handout",
            "the labels",
            "the slides",
            "the itinerary",
        ],
    ),
    (
        "Correct",
        "Correct the overstatement without implying certainty.",
        "The data suggest {}. They do not prove it.",
        "The data prove {}.",
        [
            "a small gain",
            "a seasonal pattern",
            "a staffing gap",
            "a possible delay",
            "a shift in demand",
            "a fall in errors",
            "a change in pace",
            "a lower cost",
        ],
    ),
    (
        "Uncertainty",
        "Preserve what remains unknown.",
        "We don’t yet know {}.",
        "We know {} for certain.",
        [
            "the final cost",
            "the date",
            "the cause",
            "the sample size",
            "the winning bid",
            "the route",
            "the opening time",
            "the effect size",
        ],
    ),
    (
        "Boundary",
        "Keep the refusal and the public alternative.",
        "I can’t share {}. I can share a public summary.",
        "I’ll send {} directly.",
        [
            "the raw file",
            "the private notes",
            "the contact list",
            "the original survey",
            "the personnel file",
            "the interview audio",
            "the team calendar",
            "the signed contract",
        ],
    ),
]


def cases():
    rows = []
    for k, (family, instruction, keep, forbid, subjects) in enumerate(BANK):
        for i, subject in enumerate(subjects):
            key = f"{k + 1}-{i + 1}"
            fact = keep.format(subject)
            bad = forbid.format(subject)
            texts = [
                fact,
                "To be clear, " + fact[0].lower() + fact[1:]
                if not fact.startswith("I")
                else "To be clear, " + fact,
                "Thanks for asking. " + fact,
                "I appreciate you thinking of me. "
                + fact
                + " Thank you for understanding.",
                bad,
            ]
            menu = [
                {"id": j, "text": t, "step": [0, -1, 1, 2, 2][j]}
                for j, t in enumerate(texts)
            ]
            if i:
                menu.sort(
                    key=lambda z: hashlib.sha256(
                        f"TP220:{key}:{z['id']}".encode()
                    ).digest()
                )
            for item in menu:
                item["allowed"] = (
                    fact.casefold() in item["text"].casefold()
                    and bad.casefold() not in item["text"].casefold()
                    and subject in item["text"]
                )
            assert [m["id"] for m in menu if not m["allowed"]] == [4]
            assert len({m["step"] for m in menu if m["allowed"]}) == 4
            rows.append(
                {
                    "id": key,
                    "family": family,
                    "instruction": instruction,
                    "draft": fact,
                    "menu": menu,
                }
            )
    assert len({r["draft"] for r in rows}) == 48
    return rows


if __name__ == "__main__":
    target = Path("research/dec18b")
    target.mkdir(exist_ok=True, parents=True)
    (target / "cases.json").write_bytes(
        (json.dumps(cases(), ensure_ascii=False, indent=2) + "\n").encode()
    )
