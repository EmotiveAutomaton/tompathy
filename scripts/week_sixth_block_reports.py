"""Human-readable R48 results, bound to the verified Block 6 aggregate files."""

from week_second_block_reports import EVENTS, PRIVATE, reviewed

FOLDER = "docs/exchange/r39/block-06/"
SOURCE = FOLDER + "closure.json"
PIN = "5b6df04d3f9752b83435806bac225b66822760e0840d954327adbb9d0972df51"

DETAILS = {
    "TP100-events": (
        "Does adding need labels improve a chat-trained rule on recalled events?",
        "Several needs should improve transfer for every channel. The rival expects little gain for PLAY, CARE and DISGUST.",
        EVENTS,
        "B used 16,739 chat reports and 4,467 events. W used 17,092 and 4,730.",
        "mixed",
        "Multiple needs improved seven of nine event channels for B and all nine for W. The readers differed on RAGE and SADNESS. SHAME had no event head.",
    ),
    "TP102c-chat": (
        "Does named loss distinguish SADNESS within situations labelled anxious?",
        "SADNESS should rise with named loss. Assigned anxious words should read sadder than fear words with no higher FEAR.",
        "EmpatheticDialogues, CC BY-NC 4.0, research only.",
        "24,850 situations from 810 writers, including 1,382 anxious situations.",
        "mixed",
        "Named loss met for B and W. Assigned-word SADNESS was undecided for both. FEAR met its no-higher rule.",
    ),
    "TP102c-events": (
        "Does named loss distinguish SADNESS among writers with high anxious self-ratings?",
        "SADNESS should be higher for named loss after matching need.",
        "Crowd-enVENT, CC BY 4.0.",
        "6,600 recalled events from 2,379 writers, including 2,401 reports with high anxious self-description.",
        "met",
        "The matched SADNESS difference cleared zero for both readers. The anxiety rating describes the writer across situations.",
    ),
    "TP106": (
        "Does rated skill add to audience valuation as a predictor of pride?",
        "Descriptive regression with no registered direction.",
        "Sznycer and colleagues, published country-item summaries, 2017.",
        "400 country-items, 25 items in 16 countries.",
        "descriptive",
        "Valuation predicted pride for both readers. Both skill intervals spanned zero.",
    ),
    "TP108a-observed": (
        "Do writers with higher site standing have higher conversation-adjusted Respect scores?",
        "Respect should be above its rotated band and above Belonging.",
        "Wikipedia Talk Pages, ConvoKit, CC BY-SA 4.0.",
        "391,294 messages across 125,292 conversations and 38,462 speakers. 325,402 messages had another speaker.",
        "descriptive",
        "Respect correlated negatively with both administrator status and edit count. The rotated comparison remains open.",
    ),
}


def figures(card, t):
    if card == "TP100-events":
        for label, row in t.items():
            v = row["result"]
            yield f"{label}: several minus none {v['diff_SEV_NONE']:.4f} [{v['diff_SEV_NONE_lo']:.4f}, {v['diff_SEV_NONE_hi']:.4f}], several minus one {v['diff_SEV_ONE']:.4f} [{v['diff_SEV_ONE_lo']:.4f}, {v['diff_SEV_ONE_hi']:.4f}]. {row['disposition']}."
    elif card.startswith("TP102"):
        for label, row in t.items():
            v = row["result"]
            yield f"{label}: adjusted difference {v['strat']:.4f} [{v['strat_lo']:.4f}, {v['strat_hi']:.4f}], matched groups {v['n_a']} and {v['n_b']}. {row['verdict']['word']}."
    elif card == "TP106":
        for role, fit in t["regressions"].items():
            for i, k in enumerate(t["columnOrder"]):
                yield f"{role}/{k}: {fit['coefficients'][i]:.4f} [{fit['lower'][i]:.4f}, {fit['upper'][i]:.4f}]."
    else:
        for v in t["allCells"]["cells"]:
            yield f"{t['groups'][v['j']]}/{t['targets'][v['q']]}: {v['rho']:.4f} [{v['lo']:.4f}, {v['hi']:.4f}], {v['n']} speakers."


def reports(store, report):
    if SOURCE not in store.files(FOLDER):
        return
    c = reviewed(store, SOURCE, PIN)
    for card, (q, g, s, n, v, h) in DETAILS.items():
        path = FOLDER + "results/" + card + ".json"
        data = reviewed(store, path, c["aggregatePins"][card])
        if data["hashes"] != c["cards"][card]:
            raise ValueError("Result source differs")
        r = data["result"]
        yield report(
            "R39-" + card,
            "2026-12-01",
            q,
            g,
            s,
            n,
            "\n".join("- " + x for x in figures(card, r["tables"])),
            v,
            h,
            r["limit"],
            PRIVATE,
            [path, SOURCE],
        )
    for name, n, origin, units in (
        (
            "prepare-key-timing",
            "31,450 reports",
            "Saved original sentence marks and W need marks.",
            c["localCpu"],
        ),
        (
            "upload-key-timing",
            "Two hash-verified files",
            "Numeric timing and need inputs.",
            c["localCpu"],
        ),
        (
            "prepare-TP108-inputs",
            "391,294 original messages",
            "ConvoKit Wikipedia Talk Pages, CC BY-SA 4.0.",
            c["units"],
        ),
    ):
        row = units[name]
        yield report(
            "R39-" + name,
            "2026-12-01",
            "Did the registered input preparation finish?",
            "Retain the exact source order and file bindings.",
            origin,
            n,
            f"Exit {row['exit']} after {row['seconds']:.2f} seconds.",
            "completed",
            "Verified the registered input handoff.",
            "Coverage alone supplies no scientific verdict.",
            PRIVATE,
            [SOURCE],
        )
