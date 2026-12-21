# TP211 · What the installed reader can expose

[December 18 packet](../../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [Spark plan](tp211AccessA-plan.json) · [Operator](../../../../scripts/w39_week42_tp211.py) · [Checks](../../../../scripts/test_w39_week42_tp211.py)

The curator opened stage one on Spark after Q93. Only the installation check and a known-answer exercise used the Spark CPU. No request for a completion, hidden state or altered output was made. The weekly stop still applies. The model work needs a readable, compatible representation of the pinned 9B reader with layer and gradient access.

## Passage design

[The passages](TP211-passages.tsv) are original first-person sentences written for this check. Each row gives eleven versions of one setting. The [split](TP211-split.json) keeps whole settings together, with 40 for fitting and 20 held out. Only the sentence itself is an input. Repeated language and similar everyday activities could still make this task easier. A successful ranking could reflect the language used to write the examples.

| Label | Intended contrast |
| --- | --- |
| RAGE | Sustained opposition until an obstruction stops |
| FEAR | Vigilance, freezing, or increasing distance |
| SADNESS | Calling for someone, protesting a loss, or withdrawing |
| SHAME | Yielding a challenge, looking away, or going quiet |
| CARE | Feeding, shielding, comforting, teaching, or mending |
| SEEKING | Following a clue or directing attention to a question |
| neutral | An ordinary action in the same setting |
| pleasant, unpleasant | Opposite evaluations |
| stirred, calm | Opposite levels of activation |

## What a later read would measure

For each layer use the state at the last passage token, with the same framing for every passage. Compute the six class means relative to neutral on the fitting scenes. For a corner, subtract the mean of the five other classes, then remove the span of the five rival centres and both evaluation and activation contrasts by least squares. An unidentifiable residual stops that comparison.

For each centre and corner, rank the 20 held passages of its channel against the 100 held passages of the other five channels. Ties count half. Retain the AUC, 200 equal-length isotropic controls and centre-to-corner cosine for every layer. Feature scaling, layer choice and directions must never be fitted on held scenes. The implementation makes no threshold decision.

The separate baseline uses the log probability difference for two fixed first tokens, “Yes” and “No”. Bind distinct single-token IDs in the actual template before use. The comparison directions keep the signed component parallel to the gradient, then use equally long random draws in the orthogonal subspace to fill the remaining length. A zero gradient or zero remaining radius cannot provide the comparison. The synthetic check uses an analytic three-logit example. It leaves all real steering questions open.

## Reproducibility

Run `python scripts/test_w39_week42_tp211.py` in the study environment to check the scene split, projections, held-set reversal and matched controls. An initial test swapped two held labels and inadvertently made four of five comparisons numerical ties. The final test reverses one held target, giving an exact expected AUC of zero. The separate tie test expects one half. This correction changed only the test fixture.

The binding and the toy gradient use one shared Spark receipt. Count the fixture once. The numerical checks cannot show that any direction changes a model's behavior.
