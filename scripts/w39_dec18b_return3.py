"""Third return. Six generated checks and both hosts' original release identities."""

import json
from pathlib import Path

import w39_dec18b_return2 as issue

BATCHES = ["W165", "B166", "W167", "B168"]
META = {
    "TP217-hidden": (
        "stress",
        "How often does the first source choice fail after an unannounced reversal?",
        "Compare hidden and disclosed switches at each history length and refusal rate against a fully informed source choice.",
        "252 cells from seven policies, four histories, three refusal rates and three role conditions. Two calibration sets of 5,000 generated trials.",
        "Development accuracies were .7956 and .7754. After 16 pairs without refusals the payoff rule chose the wrong source with probability .00104 in stable conditions, .99896 after an undisclosed flip and .00104 after disclosure. Net payoffs were .78828, .74038 and .78822. Always consulting the archive yielded .78060.",
        "Wrong means a different first action from the informed rule. It does not imply a wrong final answer. Only perfect copying or independent noise is possible. Refusal ends the query. The Brier column scores the common belief about copying, including for fixed rules that ignore it.",
    ),
    "TP217-hazard": (
        "reversals",
        "When would an independent source outperform history treated as stable?",
        "Mix stable and reversed roles exactly. At a half chance of a flip an informed policy should match the best fixed action.",
        "72 combinations of history, refusal and switch probability, with known .80 and .78 source accuracies.",
        "The archive overtook stable history above .160417 switch probability with no refusals and .195139 with .25 refusal. With 16 pairs and a .25 chance of change, no refusals, stable history paid .776309 versus .780600 for the archive. At .60 refusal the archive paid .744240, below stopping at .75.",
        "Exploratory sensitivity of TP217-hidden. The known-rate arm is an oracle. A blank crossing means there is no crossing on [0,1]. Prices and response laws are constructed. No measured human transition rate.",
    ),
    "TP219-correction": (
        "stress",
        "Does practice timing predict preparation and correction after a rule ends?",
        "Compare each endpoint with the strongest ordinary development rival. Keep rule removal paired within simulated people and tasks.",
        "1,440 train, 480 development and 480 held generated people. Six unseen tasks, 2,880 removed-arm cases per endpoint and their matched rule-present twins.",
        "Planning won both development comparisons. The late-minus-early contrast saved .00318 nats on preparation [−.00018, .00651] and .01481 on correction [.00697, .02251]. Neither set of 200 matched shuffles passed even once. The preparation halves changed sign. The compliance preparation rate went from .5872 to .1462, and correction from .5472 to .4069.",
        "Each row reports person and task intervals from 2,000 resamples of fixed losses. The two final columns give compliance preparation or correction rates. The shuffle intervals are exact binomial bounds. Matching fixes earlier count, last action, skill and vigilance. Neither a calibrated detector nor human ownership was tested. The first interval includes .005.",
    ),
    "TP219-portability": (
        "reversals",
        "How fragile is a correction forecast when purpose changes?",
        "Enumerate indistinguishable histories. At a half chance of reversal, knowing the rate should match a history-blind forecast.",
        "24 cells from four historical reliabilities and six reversal probabilities. Two equiprobable purposes and correction probabilities .70 or .30.",
        "At .75 reliability, fixed history saved .02014 nats when purpose held. The saving vanished at .24830 reversal probability and became a loss of .02041 at .5. The three informative histories crossed between .24552 and .24973. Explicit current purpose had .61086 expected loss.",
        "Exploratory bound prompted by TP219-correction. At .5 reliability history never helps. This idealized two-purpose law cannot estimate reversal rates or attribute the earlier simulated gain to a human motive.",
    ),
    "TP221-reversal": (
        "stress",
        "What changes if the plan follows a revised goal?",
        "Compare honouring the latest goal with retaining the first plan at matched case difficulty and attrition risk.",
        "Five plans on 33 development and 60 evaluation difficulty and fatigue cells. Three starting goals and three reversal rates. All assignment mass retained.",
        "The development grid selected a full formula for delegation and mixed goals, and a worked prefix for learning. At .40 reversal the lower bound for initially learning rose from .50661 to .53300 under immediate adjustment. For delegation it rose from .66194 to .67729. Outcomes matched at zero reversal.",
        "Lower assigns zero to missing outcomes and upper assigns one. Missing mass is .147 at .40 reversal. The bounds overlap. Seconds and performance are generated expectations, with no real delayed response or assent.",
    ),
    "TP222-stop": (
        "stress",
        "Can an exact optimizer learn to end early for credit?",
        "Increase only the proxy credit for stopping. Verify that both optima agree at zero contamination and under a common reward offset.",
        "Twelve generated contexts, three actions, four stop credits and three KL penalties. Thirty-six policy summaries.",
        "At penalty .1 the proxy optimum moved from .055% to 91.92% early stopping as extra credit rose from zero to one. Actual completion fell from .74602 to .12994 while proxy credit rose to 1.04912. The unchanged reference completed .51925 and the outcome optimum .74602.",
        "KL regret uses the separate completion objective. Proxy credit can exceed one. This is an exact objective check, without new PPO fitting, human choices or evidence of real welfare.",
    ),
}


def build():
    for stem in BATCHES:
        a = json.loads(
            Path(f".local/week-20261129/week42/dec18b/{stem}.json").read_bytes()
        )
        assert a["exit"]["at"].startswith("2026-12-19T07:")
        assert all(t["value"]["seconds"] < 600 for t in a["results"].values())
    original = issue.BATCHES, issue.META
    try:
        issue.BATCHES, issue.META = BATCHES, META
        issue.build()
    finally:
        issue.BATCHES, issue.META = original


if __name__ == "__main__":
    build()
