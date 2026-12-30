# R48-TP283-test · Can time-resolved vocal features predict a partner’s next response beyond words?

**1. Question and registration.** Can time-resolved vocal features predict a partner’s next response beyond words? After calibration, test against text alone and 200 matched voice swaps, with independent disjoint-sentence checks.

**2. Sample and exclusions.** Constructed panels and the authorized workstation feature archive. The extended 1,000 panels include the first 200. The archive contains 20,399 utterance summaries.

**3. Calibration.** Use coordinate standardization without isotropic whitening. Check actual formants and temporal coverage before testing conversational transfer.

**4. Result.** **Held.** The planted-signal check passed. The joint speech test lacks time-local WavLM features and measured SUBESCO formants.

| Check | Observation |
| --- | --- |
| Initial recovery | 198/200 |
| Extended recovery | 994/1,000 |
| Pitch and continuum false calls in full bank | 0 and 2 |
| Partner response | Unmeasured |

**5. Competing explanations.** Pooled utterance features cannot identify what was audible at each 250 ms decision.

**6. Engine decision.** Keep the speech comparison, voice pairs, atlas and live display closed. Enter one for multiplicity only.

**7. Scope.** The archive limitation leaves the vocal effect unknown. No audio was decoded.

[TP283-test.json](../../../docs/exchange/r48/dec29a/results/TP283-test.json) · [REGISTRATION.md](../../../docs/exchange/r48/dec29a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r48/dec29a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
