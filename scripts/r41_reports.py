"""Render registered Round 41 aggregate receipts and their nearest published comparison."""

import hashlib
import json
from pathlib import PurePosixPath

from r48_reports import P_LIMIT, table

ROOT = "docs/exchange/r41/"
PRINT_REFERENCES = {
    "TP139": "Dörendahl, Greiff and Niepel (2021) measured questionnaire motives and Big Five traits. Their largest reported correlation was .65, for Structure and Conscientiousness.",
    "TP146-made": "Sharma et al. (2023, revised 2025) found that agreement with the user can influence preference. The present constructed check measures the operator.",
    "TP148": "Hagerty et al. (1992) described belonging in terms of valued involvement and fit. Their work does not validate this proposed product.",
    "TP149": "Ashokkumar et al. (2026) studied models’ forecasts of social-science results. The present single blind call has no accuracy estimate.",
    "standing": "Sznycer et al. (2016) related shame to expected social devaluation across cultures. This panel asks whether two readers can identify a fall.",
    "standards": "Zell and Alicke (2010) documented the local dominance of comparisons in self-evaluation. The present panel keeps the three reference frames separate.",
    "hurt": "Bostan, Kim and Klinger (2020) reported Fleiss κ of .40 for the experiencer and .15 for the target in news headlines. Here each reader gives one whole-text answer.",
}
PILOT_KINDS = {
    "TP146-made": "TP146-made",
    "Q67": "standing",
    "G38": "standing",
    "Q69": "standards",
    "G40": "standards",
    "Q70": "hurt",
    "G41": "hurt",
}


def reports(store, report, *, root=ROOT, prefix="R41-"):
    for path in sorted(store.files(root)):
        if "/results/" not in path or not path.endswith(".json"):
            continue
        package = json.loads(store.read(path))
        unit = package["unit"]
        aggregate = package["aggregate"]
        if PurePosixPath(path).stem != unit or len(package["sourceReceiptPin"]) != 64:
            raise ValueError("Missing or mismatched Round 41 receipt")
        sheet = package["sheet"]
        if prefix == "R42-" and unit.startswith("TP172-") and unit.endswith(("-eight-fields", "-two-valences")):
            from w39_week42_factor_check import grid_sheet

            sheet = grid_sheet(aggregate, sheet)
        files = [path, *sheet.get("files", [])]
        for target, pin in package.get("releasedFilePins", {}).items():
            if hashlib.sha256(store.read(target)).hexdigest() != pin:
                raise ValueError(
                    "Released file differs from its result receipt: " + target
                )
        if (
            not aggregate
            or not sheet["prior"]
            or not all(
                key in sheet
                for key in (
                    "question",
                    "prediction",
                    "source",
                    "size",
                    "verdict",
                    "headline",
                    "limit",
                )
            )
        ):
            raise ValueError("Incomplete Round 41 sheet")
        quantities = table(sheet["columns"], sheet["rows"])
        if prefix == "R42-" and unit in ("TP178-waves", "TP178-waves-sensitivity"):
            quantities = (
                "**December 14 correction.** The corrected interval for the comparison adjusted "
                "for a noisy current score is withdrawn. One of its 2,000 bootstrap draws had an "
                "undefined correction factor. The primary comparison and the control treating the "
                "current score as exact have finite draws. [Verification](R42-TP178-factor-validity.md)\n\n"
                + quantities
            )
        if unit.startswith("TP139-events-"):
            pairs, assignments = [], []
            for route, results in aggregate["routes"].items():
                for j, row in enumerate(results["release5"]):
                    key = f"pair_{j}"
                    shuffle = results["shuffles"][key]
                    pairs.append(
                        [
                            route,
                            aggregate["traits"][j],
                            aggregate["needs"][j],
                            row["n"],
                            row["estimate"],
                            row["lower"],
                            row["upper"],
                            row["rotation_lower"],
                            row["rotation_upper"],
                            f"{shuffle['met']}/{shuffle['n']}",
                            results["verdicts"][key]["verdict"],
                        ]
                    )
                a = results["assignment"]
                sh = results["shuffles"]["assignment"]
                assignments.append(
                    [
                        route,
                        a["essay_rank"],
                        a["n_assign"],
                        a["essay_score"],
                        a["score_lo"],
                        a["score_hi"],
                        a["band_lo"],
                        a["band_hi"],
                        f"{sh['met']}/{sh['n']}",
                        results["verdicts"]["assignment"]["verdict"],
                    ]
                )
            quantities += "\n\n" + table(
                [
                    "Route",
                    "Trait",
                    "Paired need",
                    "People",
                    "Contrast",
                    "95% lower",
                    "95% upper",
                    "Permuted lower",
                    "Permuted upper",
                    "Shuffle passes",
                    "Operator verdict",
                ],
                pairs,
            )
            quantities += "\n\n" + table(
                [
                    "Route",
                    "Pairing rank",
                    "Possible pairings",
                    "Score",
                    "95% lower",
                    "95% upper",
                    "Permuted lower",
                    "Permuted upper",
                    "Shuffle passes",
                    "Operator verdict",
                ],
                assignments,
            )
            quantities += "\n\nThe permutation bands above shuffle trait rows across writers. The separate 200-head rotation control governs interpretation of the worry score and trained tags."
        yield report(
            ("R41-" if package.get("carriedFrom") == "R41" else prefix) + unit,
            package["pacificDate"],
            sheet["question"],
            sheet["prediction"],
            sheet["source"],
            sheet["size"],
            quantities,
            sheet["verdict"],
            sheet["headline"],
            sheet["limit"]
            + " "
            + PRINT_REFERENCES.get(
                PILOT_KINDS.get(unit, unit.split("-")[0]), sheet["prior"]
            ),
            P_LIMIT,
            files,
            **({"details": sheet} if prefix in ("R44-", "R45-", "R46-", "R47-", "R48-", "R49-", "R50-") else {}),
        )
