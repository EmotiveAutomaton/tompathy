"""Publish only completed aggregate receipts whose exact native owners and pins verified."""

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from w39_dec18b_reports import save, sha
from w39_dec19c import (
    ABLATIONS,
    CARRY,
    CLOUDS,
    CPU_VIEWS,
    DEPTH,
    DEVICE_VIEWS,
    GAP,
    OBSERVATION,
    OMISSIONS,
    PACKET,
    PIN,
    PUBLIC,
    RATE,
    RECOVERY,
    REG,
    ROTATIONS,
    TIES,
    TRANSPORT,
    TURN_TRANSFER,
    digest,
    view_name,
)

ROOT = Path(".local/week-20261129")
CO = "CoAuthor display logs (Lee, Liang and Yang). Exposed panel, local processing and aggregate reporting."
AR = "LMArena Arena Human Preference 55K, Apache 2.0. Two previously studied conversation panels."
STORY = "Crowd-enVENT and ISEAR, held locally for research. No response, story, writer key or state released."


def summary(k, z):
    if k == "TP233-support":
        return (
            "support",
            "Did writers with more training transitions benefit from a personal forecast?",
            "Compare the same next-post predictions by number of earlier training pairs. Count matching writer and starting-state observations.",
            "Blog Authorship Corpus, Schler et al. (2006). Previously scored Q85 marks and calendar, held locally.",
            "39,080 pairs on 4,139 additional writers. The dependent union has 45,304 pairs on 4,697 writers. Ties and missing marks break chains.",
            "Seen state pairs count test cases with at least one matching training transition. Positive gain favors the personal forecast in nats. Intervals use 2,000 writer draws.",
            "Groups with fewer than 11 writers have counts only. Writers with different history sizes may differ for other reasons. These are reader marks.",
        )
    if k == "TP229-session":
        return (
            "support",
            "Does counting earlier sessions equally improve the acceptance forecast?",
            "Replace display counts with session counts, first keeping the original rate and then averaging rates equally across sessions.",
            CO,
            "6,646 eligible displays across 42 writers and 20 prompts. Same 688 exclusions as the parent.",
            "Displays uses full history. Reduced uses the session count at the display rate. Sessions also weights each session equally. Gains in nats favor the candidate. Intervals use 2,000 writer and prompt draws.",
            "Observed menus only. Session frequency may reflect task or opportunity. No value or benefit claim.",
        )
    if k == "TP228-length-balance":
        return (
            "sunday",
            "Does relative answer length explain the difference between short and long pairs?",
            "Give shorter, similar and longer finished answers equal weight among opposite marks. Compare the short and long gains.",
            AR,
            "4,046 decisive opposite-mark pairs on draw two and 1,572 in the overlapping pooled panel. Counts on equal bands show the underlying ballots.",
            "Win share is the proportion choosing the finished answer. Gain is the reduction in log loss in nats from adding finish information. Intervals resample whole prompts 2,000 times.",
            "Equal weighting changes the mix of relative lengths only. Content, model and opportunity to finish can still differ. Exploratory, no causal claim.",
        )
    if k == "TP229-weight":
        return (
            "sunday",
            "Do more earlier choices help through the estimated rate or its weight?",
            "Replace the recent-four rate with the all-history rate at fixed weight four. Then change only the weight. Check the reverse order.",
            CO,
            "6,646 of 7,334 displays on 42 writers and 20 prompts. Require eight earlier displays outside the held task fold and unambiguous boundaries.",
            "First term identifies the rate, second the weight. Positive nats favor the candidate. Fixed forecasts are resampled 2,000 times by writer and by prompt.",
            "Recent-full deliberately treats four observations as strongly as the full history. Subsets overlap. No benefit, endorsement or selection inference.",
        )
    if k == "TP233-full":
        c = z["coverage"]
        return (
            "full",
            "Does a writer's transition estimate help on the additional writers?",
            "Compare against development-selected simple forecasts on future months. Separate additional writers from the dependent union.",
            "Blog Authorship Corpus, Schler et al. (2006). Q85 reader ratings and relative calendar. Held locally.",
            (
                f"Earlier panel 852 writers. Added {c['newWriters']} writers, {c['addedWriterDays']} writer-days and {c['addedCalendarDays']} calendar dates. "
                f"{c['additionalOldWriterRows']} more openings on earlier writers. {c['unscoredSlots']} unscored calendar slots, {c['offCalendar']} unmatched answers and one missing mark. "
                f"Tied openings in additional writers and union {c['additional writers']['tied']} and {c['dependent union']['tied']}."
            ),
            "A positive writer gain favors personal transitions. Loss averages test pairs. Intervals resample writers 2,000 times. Returns count another dated opening under the archive cap.",
            "Reader marks only. Ties and missing marks break chains. The union overlaps both panels. Earlier misses against stronger rivals stand.",
        )
    if k == "TP229-recency":
        return (
            "recency",
            "Does recent acceptance history outperform equally many older choices?",
            "Compare the latest four and earliest four eligible prior displays. Hold current suggestion odds and shrinkage fixed.",
            CO,
            f"{z['eligible']} eligible displays and {z['excluded']} exclusions from 7,334. Earlier tasks outside the target task fold only.",
            "Positive paired log-loss gains favor the first named history in each comparison. The primary row is recent vs early across all eligible displays.",
            "Writer and prompt intervals use fixed forecasts. History content and timing can both change. No causal or selection claim.",
        )
    if k == GAP:
        return (
            "gap",
            "Does the mix of completion marks explain the length difference?",
            "Compare the original short-minus-long gain with equal weighting of matching and opposite observed marks.",
            AR,
            "Decisive distinct pairs only. Long means at least one answer exceeds 2,048 characters.",
            "Gains are reduced minus full log loss in nats. The difference subtracts long from short. Equal mix uses the counts of all fully marked pairs.",
            "Exploratory. Joint intervals resample whole prompt groups 2,000 times on fixed forecasts. Report only comparisons with at least 11 groups per side. Split panels overlap. No causal interpretation or decision threshold.",
        )
    if k in RATE + CLOUDS:
        from w39_dec19c_blind import description

        return description(k, z, STORY)
    if k == "TP229-propensity":
        return (
            "propensity",
            "Does knowing past positions help beyond knowing how often the writer accepts?",
            "Compare the six-way history forecast with an acceptance-only update that preserves the ordinary option odds.",
            CO,
            "7,334 displays on 60 writers and 20 tasks. The conditional outcome uses chosen displays only.",
            "Gains favor the candidate. Uncertainty groups fixed predictions by writer and by prompt. Drop limits omit one prompt at a time.",
            "Observed history is not exchangeable across writers, tasks or ordered suggestions. No randomization claim. The request groups and four depths overlap.",
        )
    if k in CARRY:
        assert z["layer"] == CARRY[k][0] and z["outerRead"] is False
        return (
            "carry",
            "Do continuous and sparse features reconstruct stories in a different archive?",
            "Subtract native reconstruction from strict and recentered transfer at each width and support.",
            STORY,
            f"{z['pairs']} paired dictionaries from masked layer {z['layer']}. Every pairing runs in both directions.",
            "Reuse both fitted bases without changing weights. Restore each original development score before comparing transfer.",
            "Repeated development folds share reports. Similar scores cannot establish shared human states or performance on the sealed outer groups.",
        )
    if k in ROTATIONS:
        assert not z["outerRead"] and z["view"] == ROTATIONS.index(k) + 1
        return (
            "orientation",
            "Do sparse rotations recover directions when only the shared space looks stable?",
            "Preserve reconstruction exactly. Compare PCA, independent random rotations and varimax on disjoint halves.",
            STORY,
            f"{z['fits']} varimax fits using " + view_name((z["view"], 4, 0)) + ".",
            "Overlap measures the shared space independently of direction. Matches summarize absolute cosines after pairing.",
            "Each width shares its observations and reconstruction with every rotation. Counts at the iteration limit are disclosed. No named directions or outer scores.",
        )
    if k in TURN_TRANSFER:
        return (
            "ties",
            "Do prompt interactions learned on single turns help on longer conversations?"
            if k == TURN_TRANSFER[0]
            else "Do prompt interactions learned on longer conversations help on single turns?",
            "Save .005 nats with a positive lower endpoint. Void at 21 false passes.",
            AR,
            "Decisive usable ballots only. Train and tune in one dialogue-length group. Score entirely in the other.",
            "Compare pooled features to the same features plus prompt interactions and overlap with 200 whole-prompt sign controls.",
            "Previously studied panels overlap. A dialogue contributes one ballot. Changes in topic and model mix could also affect transfer.",
        )
    if k in TIES:
        return (
            "ties",
            {
                "TP228-tie-text": "Can answer wording predict ties beyond style and identical answers?",
                "TP228-tie-context": "Do prompt features improve tie forecasts beyond wording and style?",
                "TP228-tie-words": "Can word differences alone improve the style model for ties?",
                "TP228-tie-grams": "Can character differences improve the style model for ties?",
                "TP228-tie-overlap": "Does shared prompt vocabulary add information about ties beyond the other cues?",
                "TP228-tie-products": "Do prompt and style interactions help beyond shared prompt words?",
            }[k],
            "Expanded forecast must save .005 nats with positive lower endpoint. Void at 21 false passes.",
            AR,
            "All usable ballots, including identical pairs. Full dialogue is the unit. No separate tie subtypes.",
            "Compare tie against any decision. Swap only the added features across matched whole prompt groups in 200 refits.",
            "Both panels were previously seen. Conditional forecast differences say nothing about personal indifference, answer quality or voter history.",
        )
    if k in OMISSIONS:
        return (
            "omission",
            {
                "TP228-completion": "Does the finished mark add information beyond text and style?",
                "TP228-size": "Do explicit length measures help when both text representations remain?",
                "TP228-subwords": "What do character trigrams add beyond words and style?",
                "TP228-words": "What do words and their prompt overlap add beyond character trigrams?",
                "TP228-layout": "Does visible formatting contribute after controlling for length and text?",
                "TP228-tone": "Do punctuation and refusal prefixes add information beyond text?",
                "TP228-diction": "Can style and prompt interactions recover the full text forecast?",
                "TP228-presentation": "What does presentation add beyond lexical, refusal and completion cues?",
            }[k],
            "Full forecast must save .005 nats with a positive lower endpoint. Void at 21 false passes.",
            AR,
            "Decisive ballots on distinct usable pairs only. Subsets and splits overlap.",
            "Compare the saved full forecast to a refitted reduced model. Retune 200 sign controls per split on the omitted block only.",
            "Exploratory. Fixed-forecast 95% intervals resample prompt groups 2,000 times. Correlated cues can substitute for each other. No causal or welfare claim.",
        )
    if k in RECOVERY:
        return (
            "recovery",
            "How much does a short-sighted policy lose when an instruction can change?",
            "Compare exact and learned utility per decision. Withhold parity above .001 on any seed.",
            "Invented, fully observed two-action system. No human data. Both actions always available.",
            f"35 settings, eight searches per setting. Price {z['price']}, seeds {z['firstSeed']} to {z['firstSeed'] + 7}.",
            f"Maximum regularized gap per decision {z['maxGap']:.8f}. The table separates the immediate policy from exact planning.",
            "Known dynamics and exact evaluation favor the optimizer. Seeds measure numerical sensitivity. No evidence of human preference, no human trajectory and no change to the original parity failure.",
        )
    if k in ABLATIONS:
        return (
            "ablation",
            {
                "TP228-overlap": "Do shared prompt words improve the vote forecast?",
                "TP228-interaction": "Do prompt and style interactions improve the vote forecast?",
                "TP228-finish-free": "Does context help without the finished mark?",
            }[k],
            "Require .005 nats and a positive lower endpoint. Withhold at 21 false passes.",
            AR,
            "Decision counts exclude ties and identical or unusable answers. Split and subgroup rows overlap.",
            "Ablation against the development-selected rival. The two split summaries each have 200 refitted prompt-group sign controls.",
            "Exploratory. Two thousand resamples of prompt groups on fixed predictions. Feature orientation is a falsification check. A ballot need not reflect the questioner's aims.",
        )
    if k in OBSERVATION:
        reappears = k in (
            "TP233-observation",
            "TP233-balanced",
            "TP233-cadence",
            "TP233-innovation",
            "TP233-hazard",
        )
        primary = z["diagnostics"]["7"]
        if reappears:
            detail = f"{primary['seen']} recorded returns in the seven-day test window. Calendar and posting history versus adding readings."
        else:

            def tail(key):
                item = primary.get(key)
                if not item:
                    return key + " withheld for sparse coverage"
                value, lo, hi = item["change"]
                return f"{key} tail, {item['count']} pairs from {item['writers']} writers, change {value:.6f} [{lo:.6f}, {hi:.6f}]"

            detail = (
                "Next recorded reading within seven days. "
                + tail("low")
                + ". "
                + tail("high")
                + "."
            )
        if k == "TP233-endpoints":
            detail = "Separate endpoint indicators at one and five. " + detail
        if k in ("TP233-cadence", "TP233-hazard"):
            detail = (
                "The control includes recent posting counts and the share of short completed gaps. "
                + detail
            )
        if k == "TP233-innovation":
            detail = f"{primary['seen']} recorded returns. Add only the current deviation from earlier readings to the posting and reading history."
        if k == "TP233-hazard":
            detail = "Logistic probabilities for both losses. " + detail
        if k in OBSERVATION[4:]:
            path = ", ".join(f"{n:.6f}" for n in primary["weightPath"])
            detail += f" Seven-day gain as writer weight varies with post count to powers 0, .25, .5, .75 and 1 is {path}."
        if k in ("TP233-balanced", *OBSERVATION[4:]):
            detail = "Both fits give each training writer equal total weight. " + detail
        return (
            "observation",
            "Does the latest reading predict whether another opening appears?"
            if reappears
            else "Do extreme readings add information beyond linear reversion?",
            "Seven-day log loss needs .005 nats and a positive writer interval. Withhold at 21 false passes.",
            "Blog Authorship, previously examined 852-writer opening panel. All measurements remain on Spark.",
            "Only untied origins. Counts in the table use future months. " + detail,
            "Refit 200 rotations of the added features per window. Test losses average openings. Paired gains weight writers equally.",
            "Exploratory. Intervals use 2,000 writer resamples of fixed predictions. "
            + (
                "Missing posts can reflect the limits of the archive. No inference about actual silence."
                if reappears
                else "A later opening is required. Deviations can shrink by regression to the mean. No emotion label."
            ),
        )
    if k == "TP233-memory":
        return (
            "memory",
            "Does decaying history help beyond the latest reading and a running average?",
            "Require .005 nats and positive lower limit for the first seven-day binary forecast.",
            "Previously exposed Blog Authorship panel, fixed TP233-opening scores and dates.",
            "852 writers before exclusions. Counts condition on an observed later opening.",
            "Compare timing and running history with four jointly fitted recency features. Each clock has 200 within-writer and period rotations.",
            "Exploratory. Only the recency features rotate. At 21 false passes the corresponding screen is void. Two thousand paired resamples of writers on fixed forecasts. No human emotion inference.",
        )
    if k == "TP233-context":
        return (
            "context",
            "Does the last post help after timing, season and history?",
            "Save .005 nats with a positive writer interval at the next seven-day observation.",
            "Open Blog Authorship priority panel. Previous Q57 vectors and TP233-opening. Local aggregates only.",
            "852 writers before date and clock exclusions. Each test denominator appears in the table.",
            "Paired losses compare history alone with history plus a frozen text vector. There are 200 rotated controls per clock.",
            "Exploratory, previously read panel. Conditional on observed follow-up. Each control rotates text inside writer and period. At 21 false passes withhold the associated contrast. No inference about human affect.",
        )
    if k.startswith("TP233-"):
        title, finding = {
            "TP233-opening": (
                "Does the frozen blog panel match the relative calendar?",
                "Verified all 138,829 keys and the historical TP193 prefix. Tied days are excluded from ordered transitions.",
            ),
            "TP233-chronology": (
                "How much dated transition evidence survives strict ordering?",
                "Transition counts use strictly increasing unique dates, including every intervening opening. Boundary-crossing pairs are excluded.",
            ),
            "TP233-change": (
                "Do personal transition residuals improve future pleasantness forecasts?",
                "The first seven-day lag is primary. The comparison uses the simplest development winner and future months only.",
            ),
            "TP233-donor": (
                "Can a different writer's transition residual mimic the result?",
                "Each screen uses 200 locally matched donor permutations. At 21 false passes the corresponding interpretation is void.",
            ),
        }[k]
        return (
            "time",
            title,
            "Predict the next reading within seven days against persistence, static writer, population or additive rivals.",
            "Previously studied Blog Authorship openings and fixed Q85 pleasantness readings. Local aggregate use.",
            "852 priority writers. A capped and incomplete panel. No demographic fields.",
            finding,
            "Threshold and transition estimates use the first months only. The primary gain is .005 nats with a positive lower limit. Intervals resample whole writers 2,000 times on fixed forecasts. Donors preserve the outcomes and the baseline. Later openings depend on observation. This is a reader score. No human state or independent replication.",
        )
    if k in ("G77", "G78", *DEPTH):
        view = (
            "raw simplex and cone"
            if k == "G77"
            else ("length-control" if k == "G80-control" else "masked")
            + f" sparse and continuous tied autoencoders at layer {z.get('layer', 4)}"
        )
        if k in DEVICE_VIEWS:
            assert (z["view"], z["layer"], z["pool"]) == DEVICE_VIEWS[k]
            view = "sparse and continuous autoencoders using " + view_name(
                DEVICE_VIEWS[k]
            )
        return (
            "dictionary",
            "Which reconstructions survive an independent writer split?",
            "Check reconstruction and half-match with all outer outcomes sealed.",
            STORY,
            f"6,600 and 7,666 stories. {z['fits']} development fits of {view}.",
            "Each fit holds the outer writer groups out. The table summarizes its inner development and stability comparisons.",
            "Hybrid CPU and verified DirectML matrix products. Same training grid across matched views. No selected basis, outer test or inferred human state."
            if k in DEVICE_VIEWS
            else "Hybrid CPU and verified DirectML matrix products. The mask and raw comparisons use different methods. No cross-view advantage, selected basis or inferred human state.",
        )
    if k == "TP235-fit":
        return (
            "editor",
            "Do the editor's forecasts match independent scalar calculations?",
            "Match all 24 generated menus to numerical tolerance.",
            CO,
            "The head fits only the earlier training split. The editor uses invented menus.",
            "The batch and scalar calculations agreed on all 24 menus.",
            "Arithmetic check only. Menus are illustrative and the display has no human outcome.",
        )
    if k == "TP229-history":
        return (
            "history",
            "Can earlier choices by this writer improve a new prompt forecast?",
            "Compare six-way losses with ordinary forecasts and matched donors. Retain both writer and prompt intervals.",
            "CoAuthor. Same previously studied displays as TP229-click. No new exposure.",
            f"{z['displays']} displays and {z['sessions']} sessions. Rows require the indicated earlier history. Missing donors stay missing.",
            "Positive gains favor own history. Overall loss decomposes into the gate and the chosen option conditional on acceptance. Intervals resample fixed forecasts 2,000 times.",
            "Exploratory. Both writer and prompt buckets held out. Earlier closed sessions only. Grouped donor recency and opportunity are approximate. No policy or personalization claim.",
        )
    if k == "TP229-rework":
        return (
            "joint",
            "Can the chosen option and its later survival be predicted together?",
            "Compare ordinary with the frozen addition on both grouping axes.",
            CO,
            f"7,334 menus. {z['observed']} observed selections and {z['unknown']} censored selections.",
            "The table separates joint event loss from the conditional loss for selected text.",
            "Fixed forecasts, 2,000 writer or task resamples. Bounds are option-weighted. A zero for an unchosen option means the joint event did not happen. How it would have survived if selected is unknown.",
        )
    if k == "TP231-key":
        return (
            "transfer",
            "Does the visible action grammar recover every development key?",
            "Require exact decoding and correct reversal of option order.",
            "Authored rules and generated menus.",
            "240 training and 24 development bases, four variants per base.",
            "The action parser recovered the keys. No held case was needed.",
            "A grammar check supplies no evidence of open-ended generation.",
        )
    if k == "TP228-transfer":
        return (
            "transfer",
            "Can penalty heads beat the vote scorer and direct verification?",
            "Compare raw success and record each common-filter change.",
            AR + " Authored instruction cases.",
            f"{z['cases']} menus across 48 bases. {z['missing']} require clarification.",
            "The six scores face the same five options per case. Estimates are prefilter changes in the probability of success.",
            "Diagnostic only. Intervals use 2,000 fixed-score resamples of 48 whole bases. The parser knows the authored grammar. Filtered wins cannot establish a selector advantage. The remaining 192 bases stay sealed.",
        )
    if k == "TP228-parity":
        return (
            "parity",
            "How closely does PPO approach the known optimum?",
            "Check the KL objective against its exact maximum with identical support.",
            "Uniform binary reference and simulated signed reward differences.",
            "Two scales on the same 2,000 test states, three temperatures and eight seeds.",
            f"Largest objective gap {z['maxGap']:.6f}.",
            "The underlying states are reused. Withhold comparative PPO claims unless the known-world check qualifies.",
        )
    if k == "TP229-replay":
        z["columns"] = [
            "assigned",
            "eligible",
            "test displays",
            "writer gain",
            "prompt gain",
        ]
        z["rows"] = [
            [z["assigned"], z["split"], z["test"], z["writerGain"], z["taskGain"]]
        ]
        return (
            "choice",
            "Can the original joint scores be recovered from the saved forecasts?",
            "Recompute both weighted differences within 1e-11.",
            CO,
            "7,334 eligible decisions from 60 of the 61 assigned writers.",
            "Both saved differences reproduced on the same 13 test writers.",
            "One training writer had no eligible display. This is a checksum of the exposed result.",
        )
    if k == "TP229-survival":
        return (
            "choice",
            "How much selected text is still present after fifty edits?",
            "Count literal survival above or equal to 80% at each clock.",
            CO,
            "5,699 selections and 1,635 dismissals. 7,867 other sizes, 1,547 ambiguous, 62 ignored and 45 duplicate records excluded.",
            "5,257 met the threshold at 50 operations. With 134 censored, the possible share spans 92.24% to 94.60%.",
            "End-of-session loss of any amount differs from complete removal. Selection and editing were observed. Alternative outcomes and endorsement are unknown.",
        )
    if k == "TP229-click":
        return (
            "choice",
            "Do the frozen features improve prediction for unseen writers and tasks?",
            "Look for .005 nats saved over ordinary two-part choice on both axes.",
            CO,
            "7,334 decisions, 60 eligible writers, 20 tasks and all 25 intersections. Each fit excludes the target writers and tasks.",
            "The .03 addition saved .003168 nats with equal writer weights and .001118 with equal task weights. Both missed .005.",
            "Intervals use 2,000 resamples of each axis with forecasts fixed. Calibration and inputs were previously studied. The richer text score replaces the option model only. No personal or causal claim.",
        )
    if k == "TP228-arena":
        return (
            "policy",
            "Do both original vote draws still match their blind sides?",
            "Reconcile every original key and both answer sequences.",
            AR,
            "40,000 distinct dialogues with one ballot each.",
            "The two draws contained 13,759 and 13,843 decisive ballots before eligibility checks.",
            "Unusable and identical flags may overlap with ties. The source release combines the two kinds of tie. There is no linked voter history.",
        )
    if k == "TP228-votes":
        return (
            "policy",
            "Do prompt interactions improve prediction beyond the best ordinary reward?",
            "Save .005 nats on second-draw choices against the development-selected rival.",
            AR,
            "40,000 conversations. The second draw has 13,784 usable distinct decisive pairs. Both draws were exposed.",
            "Adding context saved .000353 nats on draw two (95% interval −.000695 to .001299). On pooled grouped testing it cost .000801 (gain interval −.002509 to .000880).",
            "2,000 paired prompt-cluster resamples of fixed scores. Three-way loss includes ties. Word and character features are capped at 512 words and 2,048 characters. Shared normalized first 32 words approximate duplicate groups. No estimate for new model families, flattery or individual welfare.",
        )
    if k == "TP228-optimizer":
        return (
            "policy",
            "Can the learned policy attain the exact two-choice reward optimum?",
            "Compare utility at each fixed penalty against the reference-weighted exponential solution.",
            AR,
            "13,784 transport decisions, three temperatures, eight PPO seeds and a uniform two-answer reference.",
            "PPO fell short of the exact optimum at all three temperatures. Its largest discrepancy is at the lowest temperature.",
            "The learned head rescales a fixed vote reward. DPO uses strict preference pairs and has a different objective. Comparison remains diagnostic pending known-world parity. No end-to-end assistant was trained.",
        )
    if k in TRANSPORT:
        assert z["view"] == TRANSPORT.index(k) + 1 and z["outerRead"] is False
        return (
            "transport",
            "Do directions learned in one archive reconstruct stories in the other?",
            "Compare native, imported and locally recentered reconstructions against the same target training mean.",
            STORY,
            f"{z['pairs']} paired dictionaries in both directions with "
            + view_name((z["view"], 4, 0))
            + ".",
            "Each row averages development fits. Both differences subtract native reconstruction. Recentering changes only the mean.",
            "Outer folds stayed sealed. Paired fits share stories. Direction similarity is descriptive and does not establish common psychological categories.",
        )
    if k in CPU_VIEWS:
        null = k == "TP225-smooth"
        return (
            "geometry",
            "Can a smooth cloud reproduce the observed direction stability?"
            if null
            else "Does development reconstruction survive a change of layer, masking or pooling?",
            "Compare development reconstruction and half-split matching at fixed width and method.",
            STORY,
            f"{z['fits']} fits using "
            + (
                "simulated draws with training covariance in expectation."
                if null
                else view_name(CPU_VIEWS[k]) + "."
            ),
            "A covariance control can reproduce stable axes without discrete groups."
            if null
            else "Each row summarizes inner validation with outer folds sealed.",
            "Simulated data only. The generator uses training moments within each split."
            if null
            else "The same stories recur across fits. These are paired sensitivity checks with no new outcome, selection or category claim.",
        )
    if k.startswith("TP225-"):
        n = z["fits"]
        source = (
            "These are held-vector diagnostics."
            if k in ("TP225-blind", "TP225-shapes", "TP225-shapes-wide")
            else (
                "Length-control, layer four, content mean."
                if "control" in k
                else "Masked, layer four, content mean."
            )
        )
        return (
            "geometry",
            "Does a small dictionary reconstruct events from new writer groups?",
            "Compare reconstruction with the training mean and match directions across disjoint halves.",
            STORY,
            f"6,600 and 7,666 reports. {n} development fits with each outer fold sealed.",
            "Development reconstruction and direction matching are recorded separately. No dictionary has been selected.",
            source
            + " One inner validation partition per outer split. Sparse and continuous controls, matched nulls, transport and a blind freeze remain required. Centroids and labels are unavailable to this fit.",
        )
    if k in ("G73", "G74", "G75", "G76"):
        z["columns"] = [
            "tokens",
            "rows",
            "DirectML max error",
            "10 single checks max error",
            "device seconds",
            "wall seconds",
            "bytes",
        ]
        z["rows"] = [
            [
                r["cap"],
                z["total"],
                r["parity"]["maxError"],
                r["checks"],
                r["device"],
                r["wall"],
                r["bytes"],
            ]
            for r in z["devicePasses"]
        ]
        return (
            "states",
            "Can the local encoder reproduce its CPU reference at three depths?",
            "Require max absolute deviation below .001 and exact identity under a zero hook.",
            {"G73": STORY, "G74": STORY, "G75": CO, "G76": AR}[k],
            f"{z['total']:,} {z['source']} records. Final content token and content mean at layers 2, 4 and 5.",
            "Both lengths passed. The layer-four perturbation changed a downstream coordinate and the zero hook preserved all states.",
            "First 128 or 512 tokens. This encoder has no generation logits. Random mask controls match length and suffix approximately, without validated part-of-speech matching. Device seconds measure synchronous calls. These are engineering checks only.",
        )
    if k in ("TP228-refit", "TP228-null"):
        return (
            "audit",
            "How often does the contextual model clear the positive screen?",
            "Check refitting variability and the 21-in-200 false-pass threshold separately.",
            AR,
            f"{z['draws']} repetitions using {z['generator']}.",
            f"{z['passes']} repetitions cleared .005 with a positive interval. Median gain was {z['quantiles'][2]:.6f} nats.",
            "Refits overlap. Simulated outcomes condition on the pooled reward. Neither gives randomization inference on actual votes.",
        )
    raise ValueError(k)


def build():
    seen = set()
    for path in sorted((ROOT / "week42/dec19c").glob("[BW][0-9]*.json")):
        stem = path.stem
        if not stem[1:].isdigit():
            continue
        n = int(stem[1:])
        base = Path(PUBLIC) / f"block-{n}"
        (plan,) = base.glob("*-plan.json")
        (inv,) = base.glob("*-code.json")
        p = json.loads(plan.read_bytes())
        inventory = json.loads(inv.read_bytes())
        raw = ROOT / f"week42/blocks/{n}/{p['lane']}.json"
        assert (
            p["registration"] == REG
            and p["packetPin"] == PIN
            and sha(inv) == p["codePin"]
            and sha(raw) == p["queuePin"]
        )
        full = {u["id"]: u for u in json.loads(raw.read_bytes())["units"]}
        audit = json.loads(path.read_bytes())
        assert (
            not audit["state"]["native"]
            and audit["state"]["released"]
            and audit["exit"]["owner"] == audit["state"]["dispatcher"]
        )
        assert set(audit["results"]) == {
            k for k, v in audit["state"]["units"].items() if v["state"] == "done"
        }
        if n in (195, 197, 198, 200, 209, 210, 211, 212, 213, 214, 215) or set(audit["results"]) & (
            TIES.keys() | set(TURN_TRANSFER) | set(RATE + CLOUDS) | {GAP}
        ):
            proof = json.loads((path.parent / f"{n}-followup-check.json").read_bytes())
            assert proof["block"] == n and proof["released"] == audit["exit"]["at"]
            assert {k: v["source"] for k, v in proof["results"].items()} == {
                k: v["pin"] for k, v in audit["results"].items()
            }
        for u in p["units"]:
            k = u["id"]
            if k not in audit["results"]:
                continue
            rec = audit["state"]["units"][k]
            item = audit["results"][k]
            z = item["value"]
            assert (
                k not in seen
                and rec["exit"] == 0
                and rec["nativeExited"]
                and not rec.get("workerNative")
            )
            assert (
                z["unit"] == k
                and z["packetPin"] == PIN
                and digest(full[k]) == z["planPin"]
            )
            if stem[0] == "W":
                assert sha(ROOT / u["expected"]) == item["pin"]
                if k.startswith("G"):
                    assert (
                        audit["gpuFreeAtVerification"]
                        and (path.parent / f"{n}-gpu-check.json").is_file()
                    )
                    z.pop("owner")
                else:
                    assert rec["verifiedCountedRelease"]
            seen.add(k)
            op, q, pred, source, size, headline, limit = summary(k, z)
            file = f"scripts/w39_dec19c_{op}.py"
            assert len(q.split()) <= 15
            files = [PACKET, file, plan.as_posix(), PUBLIC + "/REGISTRATION.md"]
            if k in ("TP233-full", "TP229-recency"):
                files.append(PUBLIC + "/COMPLETE_PANEL.md")
            if op == "sunday":
                files.append(PUBLIC + "/SUNDAY_CONTROLS.md")
            if op == "support":
                files.append(PUBLIC + "/SUPPORT.md")
            if k == GAP:
                files.extend(
                    [
                        PUBLIC + "/FINISH_GAP.md",
                        PUBLIC + "/block-197/results/TP228-completion.json",
                    ]
                )
            if op == "audit":
                files.append(PUBLIC + "/AUDIT.md")
            if op == "memory":
                files.append(PUBLIC + "/MEMORY.md")
            if op == "observation":
                files.append(PUBLIC + "/OBSERVATION.md")
            if (
                k in CARRY
                or k in OMISSIONS
                or k in DEVICE_VIEWS
                or k in TRANSPORT
                or k in CPU_VIEWS
                or k in ROTATIONS
            ):
                files.append(PUBLIC + "/RESERVE.md")
            if k == "TP229-propensity":
                files.append(PUBLIC + "/PROPENSITY.md")
            if k in RATE + CLOUDS:
                files.append(PUBLIC + "/BLIND.md")
            if k in TIES or k in TURN_TRANSFER:
                files.append(PUBLIC + "/TIES.md")
            if op == "ablation" or k in OBSERVATION[2:]:
                files.append(PUBLIC + "/RIVALS.md")
            if k in ("G80-wide", "TP225-shapes-wide"):
                files.append(PUBLIC + "/BOUNDARY.md")
            if k in (
                "G80-control",
                "TP233-cadence",
                "TP233-innovation",
                "TP233-hazard",
                "TP229-history",
            ):
                files.append(PUBLIC + "/NEXT.md")
            if op == "recovery":
                files.append(PUBLIC + "/RECOVERY.md")
            date = (
                datetime.fromisoformat(rec["ended"])
                .astimezone(timezone(timedelta(hours=-8)))
                .date()
                .isoformat()
            )
            elapsed = f" Elapsed {z['seconds']:.3f} seconds."
            if k == "G80-wide" and n == 207:
                pause = ROOT / "week42/dec19c/gear1-dec19-1403-verified.json"
                assert (
                    sha(pause)
                    == "5b43e51075ed7ca50dc189caf7d84c16fe27bbb703f4d1e07d12ed67b41f3443"
                )
                prior = json.loads(pause.read_bytes())
                assert prior["studyFits"] == 718 and z["fits"] == 800
                spent = prior["rawState"][k]["seconds"]
                elapsed = (
                    f" Block 199 used {spent:.3f} seconds of dispatcher time before the owner pause."
                    f" Block 207 reused all 718 fits and six pilots and took {z['seconds']:.3f} worker seconds."
                )
            sheet = {
                "question": q,
                "prediction": pred,
                "source": source,
                "size": size + elapsed,
                "columns": z["columns"],
                "rows": z["rows"],
                "verdict": "Description" if op != "states" else "Engineering check",
                "headline": headline,
                "limit": limit,
                "prior": "No ledger row. Earlier exposures and missing evidence remain in force.",
                "files": files,
            }
            save(
                base / "results" / (k + ".json"),
                {
                    "unit": k,
                    "pacificDate": date,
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
    print(len(seen), "verified reports", sorted(seen))


if __name__ == "__main__":
    build()
