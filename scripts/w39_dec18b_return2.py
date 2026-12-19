"""Release verified block two aggregates without exposing device owners or study rows."""

import json
from pathlib import Path

from w39_dec18b import PACKET, PIN, PUBLIC, REG
from w39_dec18b_reports import save, sha

BATCHES = [
    "W137",
    "W141",
    "W149",
    "B150",
    "W151",
    "W154",
    "W157",
    "W160",
    "B161",
    "W162",
    "W163",
    "B164",
]
COAUTHOR = "CoAuthor (Lee, Liang and Yang), held display logs and TP19 ledger. Local analysis and aggregate reporting only."
MADE = "Generated fixtures only, weekend B registration."
META = {
    "G68": (
        "gpu",
        "Did both frozen encoders reproduce their reference features?",
        "Each device pilot must match its reference before extraction.",
        "53,181 distinct inputs from displayed menus and 48 generated editor cases.",
        "All 208 shards verified. Maximum pilot deviations were 3.61e-7 and 2.87e-7. Each encoder truncated 1,237 inputs at 128 tokens.",
        "Two independent frozen encoders. This establishes numerical agreement on the pilots only. No PRISM records.",
    ),
    "G69": (
        "rank",
        "Do frozen readings improve joint menu loss over a compact direct model?",
        "Better option ranking may offset worse uptake prediction.",
        "1,628 five-way displays, 1,221 selections, 13 held writers and 20 prompts.",
        "Full saved .008105 nats per decision by writer, interval [−.055511, .108889]. Equal prompt weighting gave −.036567. Raw transport differences were zero.",
        "The compact baseline lacks several ordinary covariates. See TP220-replay against the stronger rival. Reversing transport retains original positions.",
    ),
    "G70": (
        "follow",
        "Can the chosen option predict later loss of inserted text?",
        "Semantic differences might flag later corrections.",
        "5,699 insertions, 75 censored, 1,199 held and observed, 220 with loss.",
        "Semantic features cost .020173 nats by writer. Gain interval [−.043749, .006182]. The task gain was −.026957.",
        "Conditional on insertion and 20 observed changes. Editing includes replacements. No counterfactual for declined options.",
    ),
    "G71": (
        "follow",
        "Does earlier choice history predict uptake beyond the last action?",
        "Longer histories could stabilize uptake predictions.",
        "1,628 decisions from 13 held writers, 12 with donor support considered.",
        "History saved .007018 nats by writer [−.002980, .016712]. Task gain .015890. Zero of 200 first-bit shuffles cleared the rule. Only 184 changed a code.",
        "The shuffle tests one flag only. The orthogonal rotation preserves predictions within 9.54e-7 and cannot establish personal specificity.",
    ),
    "G72": (
        "follow",
        "Does semantic uptake prediction transfer to withheld tasks and writers?",
        "A real transfer advantage should survive withholding both axes.",
        "1,628 held displays in five disjoint prompt buckets, 13 writers and 20 prompts.",
        "Semantic predictors cost .052473 nats by writer, gain interval [−.084768, −.014569]. Both halves and the task contrast favored direct inputs.",
        "Uptake only. Actual training counts vary by bucket. Cold and warm timings cover device calls for 32 examples, excluding fitting and the UI.",
    ),
    "TP220-replay": (
        "trace",
        "Can the frozen ranker beat the original two-part predictor?",
        "A weaker gate could erase gains from option ranking.",
        "1,628 exposed displays, 407 dismissals and 48 invented editor drafts.",
        "The full model lost .045596 nats to the ordinary predictor by writer [−.090715, −.003875]. The mask caught all five prohibited first choices.",
        "The gate and conditional averages use different denominators. A preserved commitment cannot establish the writer's intended step.",
    ),
    "TP216-visible": (
        "trace",
        "Do sparse summaries predict dismissal or the final recorded display?",
        "Direct timing and menu features may suffice.",
        "13 held writers. 1,628 known decisions and 2,004 displays with identifiable order.",
        "Sparse gain was −.011787 for dismissal [−.028757, .002475] and .000332 for the last display [−.002639, .003399].",
        "A final display in the log does not identify deliberate stopping. The remaining-time sensitivity is a post-hoc subset only. No selective impairment test.",
    ),
    "TP216-corner": (
        "roles",
        "Which sampling rule improves on random selection?",
        "High-margin cases may help less than disagreements.",
        "Six independent worlds, 800 reference and 400 additional labels, 2,400 held people per world.",
        "Conventional distance led by .00499634 nats over random. Every nonrandom rule had at least one adverse world.",
        "Sampling screen only. No threshold rounding. An independent check follows in TP216-replication.",
    ),
    "TP216-transfer": (
        "roles",
        "Can a supplied cue mapping survive role reversal?",
        "A known alignment should help an additive model under reversal.",
        "300 unseen generated people with four unseen tasks each, 300 absent observations.",
        "Aligned cues saved .180603 nats [ .150607, .209720 ] against direct additive inputs. Zero of 200 matched shuffles passed.",
        "The mapping was supplied. This does not show that it was learned. See TP216-interaction for an ordinary crossed rival.",
    ),
    "TP219-removal": (
        "roles",
        "Does earlier checking predict rework after removing a rule?",
        "Checking should fall when a penalty disappears.",
        "194 held generated people with matched 12-step histories and paired interventions.",
        "Checking fell from .628866 to .206186. History interactions saved −.000527 nats for the next check and .000951 for rework. Both intervals cross zero.",
        "Artificial rules. Identical visible histories yield identical forecasts under opposite hidden ownership. Preparation and correction remain untested.",
    ),
    "TP215-augment": (
        "augment",
        "Do frozen readings help when ordinary covariates remain available?",
        "Heavy regularization may protect the ordinary gate.",
        "1,628 exposed displays, 13 held writers, 20 prompts. Four scales tried on development.",
        "Development chose .03. Writer gain .007232 [ .002370, .013026 ]. Task gain .001824 [−.000220, .003725]. Twelve of 200 option rotations passed.",
        "Candidate rotations leave the uptake gate fixed. The exploratory gain changes with the averaging unit. No independent confirmation.",
    ),
    "TP216-replication": (
        "augment",
        "Does distance sampling retain its initial gain in fresh worlds?",
        "Its six-world lead may reflect selection.",
        "Sixty fresh paired streams per law, 400 selected labels and 2,400 test examples per stream.",
        "Distance saved .002610 [ .001271, .003894 ] nats in the original law and .003654 under the linear law.",
        "Intervals resample independent worlds. They do not establish sensitivity on human labels.",
    ),
    "TP216-interaction": (
        "augment",
        "Can ordinary source-by-role interactions account for the apparent gain?",
        "Crossed inputs can express the supplied alignment.",
        "20 fresh worlds of 300 held people each, four exchanged tasks per person.",
        "Alignment saved .181998 nats against additive inputs and −.000104 [−.000400, .000189] against ordinary interactions.",
        "Simulation only. The favorable comparison depends on restricting the rival. No specialized route established.",
    ),
    "TP215-joint": (
        "joint",
        "Does the augmented model transfer across writers and prompts together?",
        "The gain may depend on how often each prompt appears.",
        "1,628 displayed menus across 13 held writers and 20 tasks. Five prompt buckets.",
        "At .03, writer gain was .005885 [ .001179, .012179 ]. Task gain .000879 [−.000607, .002134]. Zero of 200 rotations passed.",
        "These writers and tasks were exposed in prior analyses. Only the focal option logits rotate. A task-general gain is unestablished.",
    ),
    "TP213-resolution": (
        "reserve",
        "How often would these summaries detect a known shift?",
        "Thirteen writer clusters may resolve too little.",
        "Two sign laws on the fixed 13-writer, 20-task layout. 20 pilots and 200 new panels per cell.",
        "At .005 nats the writer lower bound cleared zero in 85 and 91 of 200 panels. Both axes cleared both requirements in 53 and 45.",
        "This checks conditional precision on fixed losses, without redoing model selection. It does not qualify the detector or a negative conclusion.",
    ),
    "TP220-layout": (
        "reserve",
        "Can menu order change the filtered recommendation?",
        "Stable tie handling should make routing order invariant.",
        "Three frozen rankings, 48 authored drafts and 120 permutations per menu.",
        "No unsafe output or routing change across 17,280 layouts. The full ranker selected the strongest step in 41 of 48 distinct drafts after filtering.",
        "Reordered saved forecasts test routing. They supply no independent intentions, second readings or human outcomes.",
    ),
    "TP216-cost": (
        "reserve",
        "How do code prices change the selected memory width?",
        "A high price can suppress useful and irrelevant coordinates alike.",
        "Three memory limits, five prices, four representations, eight streams and four laws. 1,920 cells.",
        "At .02 nats per coordinate the direct model selected zero in all 24 null cells and all 24 scalar cells. In the scalar case held loss rose from .622026 to .678805.",
        "Repeated settings share streams. A code price is a modeling assumption, not a measured runtime or an inferred dimension.",
    ),
}


def build():
    from w39_dec18b import digest

    root = Path(".local/week-20261129")
    seen = set()
    for stem in BATCHES:
        n = int(stem[1:])
        base = Path(PUBLIC) / f"block-{n}"
        (plan,) = base.glob("*-plan.json")
        (inv,) = base.glob("*-code.json")
        p = json.loads(plan.read_bytes())
        inventory = json.loads(inv.read_bytes())
        assert (
            p["registration"] == REG
            and p["packetPin"] == PIN
            and sha(inv) == p["codePin"]
        )
        raw = root / f"week42/blocks/{n}/{p['lane']}.json"
        assert sha(raw) == p["queuePin"]
        full = {u["id"]: u for u in json.loads(raw.read_bytes())["units"]}
        audit = json.loads((root / f"week42/dec18b/{stem}.json").read_bytes())
        assert (
            not audit["state"]["native"]
            and audit["state"]["released"]
            and audit["exit"]["owner"] == audit["state"]["dispatcher"]
        )
        assert set(full) == set(audit["results"]) == {u["id"] for u in p["units"]}
        for u in p["units"]:
            k = u["id"]
            item = audit["results"][k]
            rec = audit["state"]["units"][k]
            assert (
                k not in seen
                and rec["state"] == "done"
                and rec["exit"] == 0
                and rec["nativeExited"]
                and not rec.get("workerNative")
            )
            seen.add(k)
            z = item["value"]
            assert (
                z["unit"] == k
                and z["packetPin"] == PIN
                and digest(full[k]) == z["planPin"]
            )
            if stem[0] == "W":
                assert sha(root / u["expected"]) == item["pin"]
                if k.startswith("G"):
                    assert audit["gpuFreeAtVerification"]
                    z.pop("owner")
                else:
                    assert rec["verifiedCountedRelease"]
            if k == "G68":
                z["columns"] = [
                    "component",
                    "width",
                    "parts",
                    "shortened",
                    "device max error",
                    "cold s",
                    "warm s",
                ]
                z["rows"] = []
                for name, features in z["features"].items():
                    a = features["pilot"]
                    z["rows"].append(
                        [
                            name,
                            features["width"],
                            len(features.pop("parts")),
                            features["truncated"],
                            a["maxError"],
                            a["cold"],
                            a["warm"],
                        ]
                    )
            assert all(len(row) == len(z["columns"]) for row in z["rows"])
            op, q, pred, size, headline, limit = META[k]
            file = f"scripts/w39_dec18b_{op}.py"
            observed = k.startswith(("G", "TP215-")) or k in (
                "TP216-visible",
                "TP220-replay",
            )
            source = COAUTHOR if observed or k == "TP213-resolution" else MADE
            if k in ["TP220-layout", "TP220-replay", "G68", "G69"]:
                source += " Includes locally authored editor cases."
            files = [
                PACKET,
                file,
                plan.as_posix(),
                "docs/exchange/r42/dec18b/SECOND_BLOCK.md",
            ]
            if op in ("joint", "augment", "reserve", "stress", "reversals"):
                files.append(f"docs/exchange/r42/dec18b/{op.upper()}.md")
            sheet = {
                "question": q,
                "prediction": pred,
                "source": source,
                "size": size + f" Elapsed {z['seconds']:.3f} seconds.",
                "columns": z["columns"],
                "rows": z["rows"],
                "verdict": "Description" if observed else "Constructed check",
                "headline": headline,
                "limit": limit,
                "prior": "No ledger row. Earlier measurements retain their original status.",
                "files": files,
            }
            if k in ["G68", "G69"]:
                sheet["files"][-1] = "docs/exchange/r42/dec18b/COMPARISONS.md"
            assert len(q.split()) <= 15
            save(
                base / "results" / (k + ".json"),
                {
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
                    "sheet": sheet,
                },
            )
    assert seen == set(META)
    print(len(seen), "source-bound reports")


if __name__ == "__main__":
    build()
