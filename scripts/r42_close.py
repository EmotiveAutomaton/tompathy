"""TP170. Reconstruct the Friday freeze exclusively from committed aggregate evidence."""

import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

HEAD = "1176620b60323fbcc4776580b8db26f13467fade"
ROOT = Path("docs/exchange/r42")
OUT = ROOT / "closing"
PACKET = "TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-09.md"
SOURCES = [
    "stories",
    "coso",
    "negotiation",
    "forum",
    "talk",
    "waves",
    "events",
    "support",
]
JOBS = {f"G{i}" for i in range(48, 68)} | {f"Q{i}" for i in range(78, 94)}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return (
        json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False)
        + "\n"
    ).encode()


def emit(p, data):
    if p.exists() or "--check" in sys.argv:
        if p.read_bytes() != data:
            raise ValueError(f"Frozen output mismatch at {p}")
    else:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)


def git(*args):
    return subprocess.check_output(["git", *args])


def frozen():
    items = {}
    for record in (
        git("ls-tree", "-r", HEAD, "--", ROOT.as_posix()).decode().splitlines()
    ):
        meta, path = record.split("\t", 1)
        p = Path(path)
        if (
            p.parent.name == "results"
            and "dec18b" not in p.parts
            and p.suffix == ".json"
        ):
            items[p] = meta.split()[-1]
    assert len(items) == 425
    data = {}
    pins = {}
    for p, h in sorted(items.items()):
        raw = p.read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() != h:
            raise ValueError(p)
        entry = json.loads(raw)
        assert entry["unit"] == p.stem and p.stem not in data
        data[p.stem] = entry
        pins[p.stem] = {
            "path": p.as_posix(),
            "sha256": digest(raw),
            "receipt": entry["sourceReceiptPin"],
        }
    return data, pins


def pending(units):
    states = {}

    def add(keys, status, detail):
        for k in keys.split():
            assert k not in states and k not in units, k
            states[k] = [status, detail]

    add(
        "G58",
        "Closed incomplete",
        "80,114 saved, 79,117 usable. Full paired talk panel unavailable.",
    )
    add("G60", "Blocked", "Owner GPU reservation. 16,120 saved.")
    add("G64", "Closed incomplete", "57 saved, 47 usable. Retries exhausted. No T8.")
    add(
        "G65",
        "Closed incomplete",
        "One saved and usable. Retries exhausted. No paired gate.",
    )
    add(
        "Q85",
        "Running",
        "Original Spark process and lease verified at 23:21 Pacific. 244,441 of 304,346 valid.",
    )
    add("Q93", "Runnable", "Engine has frozen 44,216 edges. Wait for Q85 release.")
    add("Q87 Q88 TP165-source", "Blocked", "Data collection has yet to stage PRISM.")
    add(
        "TP165-cal TP165-split TP165-own TP165-cold TP165-fitted",
        "Blocked",
        "Engine needs PRISM intake and the registered prerequisites including the A0 stop rule.",
    )
    add(
        "TP166-TP152-talk-W",
        "Blocked",
        "G47 ended at 143,233 of 391,294. No complete W panel.",
    )
    add(
        "TP171-talk",
        "Closed incomplete",
        "G58 incomplete. The single-reader report stands separately.",
    )
    add(
        "TP180-cotravel",
        "Closed at binding",
        "Engine lacks a compassion head in the original reader.",
    )
    for name, owner, detail in units["TP181-status"]["sheet"]["rows"]:
        add("TP181-" + name, "Blocked", f"{owner}. {detail}")
    for dest, source in (("forum", "forum"), ("stories", "stories-census")):
        add(
            "TP184-cal-" + dest,
            "Landed by reuse",
            f"[TP173-cal-{source}](../r48/R42-TP173-cal-{source}.md). "
            + units["TP173-cal-" + source]["sheet"]["headline"],
        )
    add(
        "TP189-gate-W TP189-agree",
        "Blocked",
        "Engine lacks the full W panel after G64 stopped.",
    )
    add(
        "TP189-test-B TP189-adds-B TP189-test-W TP189-adds-W TP189-rule7",
        "Closed at gate",
        "B missed the gate. W was incomplete. No winner can be selected.",
    )
    add(
        "TP190-share",
        "Closed at calibration",
        "Calibration did not qualify. No observed comparison.",
    )
    add(
        "TP192-second-family TP192-gate TP192-refit",
        "Blocked",
        "Curator has not named a second family. No installation or T10.",
    )
    add(
        "TP195-gate TP195-fit TP195-finish",
        "Blocked",
        "Only one W response. G65 cannot support the comparison.",
    )
    add(
        "TP196-local",
        "Blocked",
        "Engine needs a verified crosswalk to 234 targets and the preceding readers.",
    )
    add("TP196-frontier", "Closed", "Curator withheld the frontier arm.")
    add(
        "TP209-test",
        "Closed at gate",
        "Agreement missed at .382604. No vote comparison.",
    )
    add(
        "TP211-bind TP211-passages TP211-directions TP211-baseline",
        "Blocked",
        "Engine stage one follows Q85 and Q93 on Spark. Verify activation and gradient access. No steering.",
    )
    assert JOBS == {
        k for k in set(states) | set(units) if re.fullmatch("[QG][0-9]+", k)
    }
    return states


def fmt(x):
    return f"{x:.6f}" if isinstance(x, float) else str(x)


def span(seq):
    return f"{fmt(seq[0])} [{fmt(seq[1])}, {fmt(seq[2])}]"


def text(s):
    return str(s).replace("|", "&#124;").replace("\n", " ").strip()


def decision(units):
    rows = []
    detail = []
    counts = Counter()
    for i, key in enumerate(SOURCES):
        u = units["TP160-" + key]
        a, s = u["aggregate"], u["sheet"]
        p = a["panels"][a["primary"]]
        rule = p["rule"]
        word = rule["forClaim"]
        raw, corrected = s["rows"][:2]
        assert (
            word == s["verdict"]
            and raw[0] == "lead"
            and corrected[0] == "lead_corrected"
        )
        assert rule["countsTowardFive"] == (i < 5)
        hand = rule["handoffLeads"]["verdict"]
        route = "—"
        if i < 5:
            counts["handoff " + hand] += 1
            counts[word] += 1
        if word == "gone":
            assert rule["trails"]
            route = "trails, " + ("counted" if i < 5 else "outside five")
            if i < 5:
                counts["counted gone"] += 1
            lens = p["results"]["length"]["mean"]["lead"]
            plants = [
                r for r in a["calibration"]["cells"] if r["cell"].startswith("EXTRA_")
            ]
            assert plants
            for r in plants:
                n = int(r["N_REP"])
                detail.append(
                    f"| {key} | {span([lens[t] for t in ('est', 'lo', 'hi')])} | {r['bx']} | {r['lead_med']} | {round(float(r['gone']) * n)}/{n} |"
                )
        rows.append(
            [
                key,
                a["writers"],
                word,
                span(raw[1:4]),
                span(corrected[1:4]),
                hand,
                route,
                f"{rule['mLeads']:.6f} / {rule['mCorrected']:.6f}",
                f"{raw[4]} / {corrected[4]}",
            ]
        )
    assert counts == Counter(
        {
            "handoff met": 1,
            "handoff undecided": 4,
            "kept": 1,
            "gone": 2,
            "undecided": 2,
            "counted gone": 2,
        }
    )
    return rows, detail, dict(counts)


def comparison(k):
    # Preserve the packet's attribution status. No independent literature search.
    card = k.split("-")[0]
    refs = {
        "TP160": "Westfall and Yarkoni (2016), noisy covariates. Cited from memory in the sheet.",
        "TP161": "The source paper compared means on 21 appraisals by assigned feeling.",
        "TP162": "TP146 on agreement with a stated view and the role of answer length.",
        "TP165": "Poddar et al. (2024) on rater profiles.",
        "TP185": "Scherer and Wallbott (1994), cited from memory in the sheet.",
        "TP187": "Sonnemans and Frijda (1995), intensity measures, abstract only.",
        "TP191": "Iacus, King and Porro (2012) on matching.",
        "TP206": "Goodman (1979) on association models.",
        "TP211": "Sofroniew et al. (2026), as cited by the handoff.",
    }
    return refs.get(
        {
            "TP163": "TP160",
            "TP171": "TP160",
            "TP172": "TP160",
            "TP188": "TP187",
            "TP203": "TP187",
        }.get(card, card),
        "No additional print comparison assigned here.",
    )


def make():
    units, pins = frozen()
    states = pending(units)
    rows, detail, counts = decision(units)
    aliases = dict(
        re.findall(
            r"^\| (TP166-\S+) \| Landed \| .*?r48/R41-([^)]*)\.md",
            git("show", HEAD + ":docs/exchange/r42/UNIT_STATE.md").decode(),
            re.MULTILINE,
        )
    )
    alias = {v: k for k, v in aliases.items()}
    assert len(alias) == 7
    columns = [
        "Source",
        "Roster",
        "Word",
        "Lead [95%]",
        "Corrected [95%]",
        "Original rule",
        "Gone route",
        "Margins raw / corrected",
        "Shuffle passes raw / corrected of 200",
    ]
    summary = (
        "Of the five primary sources, only talk met the original lead rule. Four were undecided. "
        "The corrected rule kept talk, classified negotiation and forum as gone, and left stories and CoSoWELL undecided. "
        "Both losses count. Two of five falls short of the three-loss threshold."
    )
    limit = (
        "Only the first five sources count. The full talk panel replaces its earlier subset. Negotiation counts roles. "
        "Corrections depend on the readers making independent errors. No overall win or loss follows."
    )
    lines = [
        "# TP170 · Friday closing table",
        "",
        summary,
        "",
        limit,
        "",
        (
            "First wake after 20:00 Pacific on December 18. The observation of Q85 is from 23:21 Pacific. "
            f"[Manifest](closing/manifest.json) covers the 425 prior aggregate reports at \u0060{HEAD[:12]}\u0060, including seven carried reports, and the outstanding dispositions. "
            "The [weekend](../THEORY_RETURN_2026-12-20.md) has its own registration. The Monday lock stays unchanged."
        ),
        "",
        "## The eight sources",
        "",
        "| " + " | ".join(columns) + " |",
        "|" + "---|" * len(columns),
    ]
    for row in rows:
        lines.append(
            "| "
            + " | ".join(
                [f"[{row[0]}](../r48/R42-TP160-{row[0]}.md)", *map(str, row[1:])]
            )
            + " |"
        )
    lines.extend(
        [
            "",
            (
                "The first five give one original lead and four undecided leads. The corrected tally is one kept, two gone, two undecided and zero void. "
                "Both gones trail zero, so both count even if a length-only comparison was weak. Worry Waves, events and support are additional checks. "
                "CoSoWELL has 1,506 on the roster with 1,261, 1,259 and 1,260 scored across outcomes. Talk has 2,945 observed pleasantness ratings and three fold-imputed ratings. "
                "The negotiation roster represents 2,060 roles in 1,030 dialogues. The number of distinct people is unknown."
            ),
            "",
            "### How often a planted extra looked gone",
            "",
            "The last column counts simulations. The length-only column is the observed replay. The same observed number repeats across plant sizes.",
            "",
            "| Source | Lead over length [95%] | Planted coefficient | Median simulated lead | Gone |",
            "|---|---|---|---|---|",
            *detail,
            "",
            "## Jobs and units without a separate completed estimate",
            "",
            "| Unit | Disposition | Evidence or owner |",
            "|---|---|---|",
            "| [TP170](../r48/R42-TP170.md) | Landed | This roll-up. No new fit. |",
        ]
    )
    for k, (status, why) in sorted(states.items()):
        lines.append(f"| {k} | {status} | {text(why)} |")
    lines += [
        "",
        "## Filed reports",
        "",
        (
            "The unit link opens the complete registered table, including each endpoint, its precision and controls. "
            "The last link opens the exact machine-readable quantities, including calibration and rotation fields. "
            "A filed binding, stop or failed calibration records that disposition only. A missing interval, margin, shuffle count, band or print comparator is unavailable or inapplicable, never zero. "
            "Counts refer to the indicated unit of observation. Only an explicit participant count counts people. "
            "Print pointers come from the packet. They are methodological parallels and have not been independently checked."
        ),
        "",
        "| Unit · landed | Verdict or disposition | Population | Estimate and controls | Limit | Nearest comparison on file | Data |",
        "|---|---|---|---|---|---|---|",
    ]
    for k, u in sorted(units.items(), key=lambda item: alias.get(item[0], item[0])):
        s = u["sheet"]
        code = ("R41-" if u.get("carriedFrom") == "R41" else "R42-") + k
        link = f"../r48/{code}.md"
        assert (ROOT / link).is_file()
        q = u["aggregate"]
        rules = (
            [
                f"{key} {fmt(v)}"
                for key, v in q.items()
                if isinstance(v, (int, float))
                and not isinstance(v, bool)
                and re.search("margin|shuffle|band|rotat", key, re.IGNORECASE)
            ]
            if isinstance(q, dict)
            else []
        )
        value = s["headline"] + (" " + " · ".join(rules) if rules else "")
        if s["rows"] and any(
            re.search(r"lower|upper|band|shuffle|margin|95%", str(c), re.IGNORECASE)
            for c in s["columns"]
        ):
            first = " · ".join(
                f"{c} {fmt(v)}"
                for c, v in zip(s["columns"], s["rows"][0], strict=True)
                if v is not None
            )
            if len(first) < 530:
                value += f" First table row — {first}."
        data = Path(pins[k]["path"]).relative_to(ROOT).as_posix()
        lines.append(
            "| "
            + " | ".join(
                map(
                    text,
                    [
                        f"[{alias.get(k, k)}]({link})",
                        s["verdict"],
                        s["size"],
                        value,
                        s["limit"],
                        comparison(k) + " " + s["prior"],
                        f"[Exact]({data})",
                    ],
                )
            )
            + " |"
        )
    md = ("\n".join(lines) + "\n").encode()
    manifest = encode(
        {
            "frozenAt": HEAD,
            "observationPacific": "2026-12-18T23:21:23-08:00",
            "reports": pins,
            "aliases": aliases,
            "dispositions": states,
            "summaryCounts": counts,
            "tableSha256": digest(md),
            "jobCount": len(JOBS),
        }
    )
    emit(ROOT / "TP170.md", md)
    emit(OUT / "manifest.json", manifest)
    record = {
        "unit": "TP170",
        "pacificDate": "2026-12-18",
        "sourceReceiptPin": digest(manifest),
        "packetPin": digest(git("show", HEAD + ":" + PACKET)),
        "operatorPin": digest(Path(__file__).read_bytes().replace(b"\r\n", b"\n")),
        "aggregate": {
            "counts": counts,
            "rows": rows,
            "priorReports": len(pins),
            "readerJobs": len(JOBS),
            "snapshot": HEAD,
            "tablePin": digest(md),
        },
        "sheet": {
            "question": "How many sources retain a lead after correcting the plain comparison?",
            "prediction": "Count each primary source once. Three counted losses would reach the handoff threshold.",
            "source": "Class P. Frozen aggregate reports and the registered TP160 source-specific rules.",
            "size": "Eight kinds of writing, five primary sources, 425 prior reports and 36 reader jobs. No pooled people count.",
            "columns": columns,
            "rows": rows,
            "verdict": "two counted losses",
            "headline": summary,
            "limit": limit,
            "prior": "Westfall and Yarkoni (2016) describe the problem with noisy covariates. See the closing table for individual comparisons.",
            "files": [
                "docs/exchange/r42/TP170.md",
                "docs/exchange/r42/closing/manifest.json",
                "scripts/r42_close.py",
                PACKET,
            ],
        },
    }
    emit(OUT / "results" / "TP170.json", encode(record))
    print(len(units), len(states), len(JOBS), len(md), counts, digest(manifest))


if __name__ == "__main__":
    make()
