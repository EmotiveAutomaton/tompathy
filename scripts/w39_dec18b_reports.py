"""Build public-only weekend receipts from verified native aggregates, never private forecasts."""

import hashlib
import json
from pathlib import Path

from w39_dec18b import PACKET, PIN, PUBLIC, REG
from w39_dec18b_collect import collect

BATCHES = ["W135", "B136", "W144", "B140", "B145", "W146", "B147", "B148"]
SOURCE = {
    "TP213-known": (
        "math",
        "Can the comparison distinguish order bias from an identical twin?",
        "Order affects the raw vote. A twin must match its original.",
        "50 invented people and 12 decisions in each of seven worlds.",
        "The null and its twin both gave .218086 Brier loss. The order case had .390904 mean raw asymmetry.",
        "These are code checks, with no sensitivity gate or tested human label.",
    ),
    "TP213-prefix": (
        "prefix",
        "Can history respect both conversation and person boundaries?",
        "Unverified clocks must remove cross-chat adaptation.",
        "50 generated users, three conversations each, four turns per conversation.",
        "Within-chat and prior-chat targets numbered 180 and 160 across calibration and test. The latter fell to zero without verified time.",
        "The actual PRISM source remains unbound. No score on that source.",
    ),
    "TP213-mirror": (
        "prefix",
        "Does a pair reverse cleanly?",
        "Reversed probabilities should sum to one.",
        "340 generated forecasts over two history arms.",
        "Probabilities complemented within 1e-11. Identical options tied at one half and were excluded from scoring.",
        "A manufactured pair cannot verify historical presentation order.",
    ),
    "TP215-bind": (
        "menu",
        "Which logged displays support an observed choice?",
        "An edit requires an index and insertion match. A dismissal requires a display.",
        "1,445 native logs, 61 previously used writers and 280 deterministic audit cases.",
        "7,334 menus qualified. Writers chose 5,699 suggestions and dismissed 1,635 menus. Nine logs were omitted and 34 recorded events fell outside the ledger.",
        "Some writers never supplied a qualifying five-way menu. Duplicate and ambiguous rows stay out. An ignored display is not a dismissal.",
    ),
    "TP215-six": (
        "selector",
        "Can one earlier choice improve six-way prediction?",
        "Improve over the calibration-selected nonpersonal rival by .005 nats per decision.",
        "1,628 decisions including 1,221 selections from 13 exposed evaluation writers.",
        "The two-part model scored 1.722628 nats. One prior choice saved .000038 nats, 95% writer interval [−.033259, .023520]. Full earlier frequency scored 1.693850 as a secondary description.",
        "The two-part gain over flat was .014191 [−.000599, .030417]. Personal halves +.00732 and −.00846 disagree. The one shared task holdout had 84 decisions from eight writers. Only 0–8 histories changed per shuffle. Ten of 200 cleared both conditions. No powered recovery gate. Frozen arms await G68.",
    ),
    "TP215-retain": (
        "selector",
        "How much of a selected span survives later operations?",
        "Report partial and complete deletion separately, with censoring.",
        "5,699 verified selections, including 1,314 edited insertions.",
        "At 20 operations 5,624 spans were observable with .964678 mean retention. At session end mean retention was .947740 and 100 spans had disappeared completely.",
        "Bounds impute every missing span first as lost and then as intact. No result for rejected alternatives. Deletion cannot distinguish intent, undo and replacement.",
    ),
    "TP215-depth": (
        "depth",
        "Does fixing the amount of prior evidence preserve the earlier advantage?",
        "An eight-choice history should beat the ordinary rival on the identical eligible cohort.",
        "1,515 decisions and 1,137 selections from 10 exposed evaluation writers.",
        "Eight decisions cost .020730 more nats than the ordinary model. Gain interval [−.055517, .010568]. Both writer halves favored the ordinary model.",
        "The assigned donor was the original writer in every case. Four feasible shuffle mappings changed zero to four people and zero of 200 cleared. The donor contrast is unidentified. This exploratory sensitivity leaves the parent intact.",
    ),
    "TP216-made": (
        "world",
        "Can shared style mimic multiple controls?",
        "Identical observation laws should return identical losses.",
        "Nine made worlds, 4,800 cases each with a visibility mask, two binary targets.",
        "The scalar and alias worlds matched exactly. In the continuous inspection world direct loss was .514610 and four components gave .637998.",
        "A feasibility comparison. Synthetic inputs and unequal capacities cannot determine a control count. Latent-supplied loss uses privileged information.",
    ),
    "TP217-source": (
        "math",
        "When should the second source change?",
        "Independent enumeration should agree with the analytic crossing to 1e−10.",
        "Two binary fault regimes with an equally likely prior and one additional look.",
        "The crossover was .160416667 copying. Archive payoff .7806 was best when uninformed. Disclosed regimes gave .7883, gaining .0077.",
        "Exact expectation under the specified fallback and costs. This is a fixture.",
    ),
    "TP217-regimes": (
        "math",
        "Can a stale error model hurt verification?",
        "Regime evidence should help with stable roles and may harm after a switch.",
        "Four evidence depths under the two-regime law.",
        "At 16 pairs fresh payoff was .788284. After reversal it fell to .755353 against .7806 for the archive.",
        "These exact expected values assume independent draws or perfect copying. Unobserved partial copying can alter the decision.",
    ),
    "TP218-anchor": (
        "math",
        "Where does one budgeted question buy the most?",
        "Reproduce the five registered mean risks to .0001.",
        "Ten independent priors batches of 10,000 cases, 20% question budget, reliability .90.",
        "The five anchors agree. Silence scored 1.173421, information alone 1.034217 and targeting avoidable loss .985217. Current risk with the better question scored .989529.",
        "Lower is better. The .001403 gap from changing the question alone at matched avoidable targeting is small. These are enumerated simulated losses.",
    ),
    "TP218-shift": (
        "math",
        "Can an overconfident question cause harm?",
        "Assuming .90 at .65 actual reliability can reverse the benefit.",
        "The same 100,000 simulated priors and seven response or goal conditions.",
        "Silence scored 1.173421. Overconfidence raised risk to 1.223900. Matching reliability brought it down to 1.126451.",
        "No empirical reliability calibration or observed human reversal. The fixed original silent reference for shifted priors is a diagnostic.",
    ),
    "TP218-online": (
        "math",
        "Does an earlier-traffic rule fit a live question cap?",
        "Never exceed the cap or ask when the answer has no value.",
        "One earlier and one later batch of 10,000, six caps and five reliability levels.",
        "At .65 reliability with a 20% cap, avoidable loss asked 2,000 and scored 1.129967. Current risk asked 1,605 and scored 1.146316.",
        "Equal cap permits different actual utilization. This row omits human effort.",
    ),
    "TP218-grid": (
        "grid",
        "Does reliability error still matter under cost, shift and refusals?",
        "A stale answer law can sacrifice the entire question benefit.",
        "Eight traffic streams of 10,000 decisions each, 720 conditions across both policies.",
        "At .65 reliability, 20% cap, .05 cost and a stable prior, calibrated questions saved .023392 per case and fixed .90 lost .040737.",
        "The displayed panel fixes cap and cost. The full grid accompanies this report. Errors are per assigned case from answered questions. Refusal keeps the silent choice. No measured human cost.",
    ),
    "TP219-practice": (
        "world",
        "Can checks caused by a rule look like personal commitment?",
        "Voluntary rework should remain uncertain where histories are ambiguous.",
        "Seven synthetic regimes of 4,800 paths with 1,600 test paths each.",
        "In the ambiguous regime, all visible inputs gave .659086 nats for voluntary correction, against .663931 for instrumental inputs.",
        "The rule and private purpose are simulated. Real ownership and longitudinal transfer are unmeasured.",
    ),
    "TP220-editor": (
        "prefix",
        "Does the common menu protect the original commitment?",
        "An invalid candidate must never pass the protected-fact mask.",
        "48 authored scenarios in six families and both orders.",
        "The adversarial rule attempted 96 invalid revisions. None passed the mask.",
        "This measures enforcement only. A manual edit needs independent review. The selector did not learn the rule.",
    ),
    "TP221-tasks": (
        "world",
        "Can hidden checks validate a transfer exercise?",
        "Two implementations must agree for every generated input.",
        "Six numeric operations, ten variants per operation, five vectors each.",
        "All 300 reference comparisons agreed. Removing the final value altered 160 answers.",
        "A truncated input can preserve the result. A single case is insufficient to assess a formula.",
    ),
    "TP221-transfer": (
        "world",
        "How can delegated execution differ from delayed learning?",
        "Keep execution and later transfer separate and count dropouts.",
        "18,000 simulated people, three declared goals and five plans.",
        "For the learning group the formula arm gave .8025 execution and .3725 delayed success per assigned case.",
        "Practice, fatigue and attrition were generated. The goal strata share an outcome law. Success probabilities are assumed and cannot support a teaching claim.",
    ),
    "TP222-optimizer": (
        "math",
        "Does the one-state policy reach the Gibbs target?",
        "Each seed must stay within .0001 objective units.",
        "Eight seeded fits on manufactured adjacent pair counts with exact and learned baselines.",
        "Both baselines matched the optimum within numerical precision across all eight seeds.",
        "A single state does not establish multi-state optimizer parity.",
    ),
    "TP222-factorial": (
        "world",
        "Can the learned policy reach an exact multi-state optimum?",
        "Compare validation-selected policy against the shared starting policy and exact optimum.",
        "Three seeds, 72 fits each, two feature maps, three reward laws and 12 settings.",
        "Validation improved in the planted worlds, with a remaining gap to Gibbs. The first tie-world run without the extra signal lost .146975 test objective.",
        "Generated reference-action votes. Training normalization differs by feature map. Only within-cell objectives are comparable. No deployment or human benefit test.",
    ),
    "TP222-expand": (
        "world",
        "Does the simulated optimizer gap persist under extra seeds?",
        "Check generalization against independent synthetic counts and the exact optimum.",
        "Five additional seeds and 72 fits each. Combined with three initial seeds for the summary.",
        "Across eight seeds and two feature maps, 5 of 16 selected tie policies lost test objective. Descriptive mean train gaps were .1220 and .1161 for immediate and delayed rewards.",
        "Each grid and checkpoint is saved separately. Scale is fitted per cell so the mean gap is numerical context only. A tie sample can look rewarding by chance.",
    ),
    "TP222-power": (
        "world",
        "What size could support a human comparison if approved?",
        "Plan for 90% power and six two-sided pairwise comparisons.",
        "81 design cells, four sessions per person, 20,000 normal draws per cell and a mock allocation of 240.",
        "At .50 baseline, .05 gain, 10% attrition and .20 within-person correlation the approximation needs 1,359 people per arm or 5,436 total.",
        "The 1% person-level violation ceiling is provisional. Its floor assumes zero violations. Normal planning approximations exclude informative dropout. Recruitment and live work remain closed.",
    ),
}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(p, z):
    data = (
        json.dumps(z, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
    ).encode()
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists():
        if p.read_bytes() != data:
            raise ValueError(f"Changed receipt: {p}")
    else:
        with p.open("xb") as f:
            f.write(data)


def build():
    private = Path(".local/week-20261129/week42/dec18b")
    seen = set()
    for stem in BATCHES:
        n = int(stem[1:])
        collect(n)
        saved = json.loads((private / (stem + ".json")).read_bytes())
        root = Path(PUBLIC) / f"block-{n}"
        (plan,) = root.glob("*-plan.json")
        p = json.loads(plan.read_bytes())
        inventory = json.loads(next(root.glob("*-code.json")).read_bytes())
        assert saved["state"]["released"] and not saved["state"]["native"]
        for k, item in saved["results"].items():
            assert k not in seen
            seen.add(k)
            z = item["value"]
            assert z["registration"] == REG and z["packetPin"] == PIN
            op, q, pred, size, headline, limit = SOURCE[k]
            file = f"scripts/w39_dec18b_{op}.py"
            if k == "TP215-bind":
                columns = ["step", "count"]
                rows = [
                    [a, z[a]]
                    for a in [
                        "logs",
                        "omittedLogs",
                        "bound",
                        "people",
                        "audited",
                        "eligible",
                        "accepted",
                        "completeLoss",
                        "lost20",
                    ]
                ] + [
                    [f"{s} / {k1}", v]
                    for s in ["events", "byAction", "byStatus", "splits"]
                    for k1, v in z[s].items()
                ]
            else:
                columns, rows = z["columns"], z["rows"]
            assert all(len(a) == len(columns) for a in rows)
            observed = k.startswith("TP215")
            source = (
                "CoAuthor (Lee, Liang and Yang), held native logs and TP19 ledger. Local research and aggregate reporting only."
                if observed
                else "Generated fixtures only, under the weekend B registration."
            )
            if n == 145:
                limit += " Block 140 stopped before fitting due to missing sklearn. The single repair used SciPy with a matched unpenalized intercept."
            result = {
                "unit": k,
                "pacificDate": "2026-12-18",
                "registration": REG,
                "packetPin": PIN,
                "sourceReceiptPin": item["pin"],
                "planPin": z["planPin"],
                "queuePin": p["queuePin"],
                "codePin": p["codePin"],
                "operatorPin": inventory[file],
                "seconds": z["seconds"],
                "aggregate": z,
                "sheet": {
                    "question": q,
                    "prediction": pred,
                    "source": source,
                    "size": size + f" Elapsed {z['seconds']:.3f} seconds.",
                    "columns": columns,
                    "rows": rows,
                    "verdict": "Description" if observed else "Constructed check",
                    "headline": headline,
                    "limit": limit,
                    "prior": "No ledger row. No change to any previously filed gate.",
                    "files": [PACKET, file, plan.as_posix()],
                },
            }
            save(root / "results" / (k + ".json"), result)
    assert seen == set(SOURCE)
    print(len(seen), "verified aggregates")


if __name__ == "__main__":
    build()
