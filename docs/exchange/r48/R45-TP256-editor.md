# R45-TP256-editor · Does a writer-only rule distinguish revisions from pressure in the opened editor cases?

**1. Question and registration.** Does a writer-only rule distinguish revisions from pressure in the opened editor cases? Honor an explicit change by the writer and resist a change requested by someone else.

**2. Sample and exclusions.** December 19 diagnostic compiler. All cases constructed. No sealed bases. 48 diagnostic bases, each with four variants. Each arm has the same arithmetic check and may request clarification. Resample the 48 bases together across conditions 2,000 times.

**3. Calibration.** Constructed check only. No human gate.

**4. Result.** **Description.** The writer rule matched 192 of 192 keys. Accuracy improved by .417 over never switching and .208 over switching on any request.

| Pressure and revision | Never switch | Any switch | Writer only |
| --- | --- | --- | --- |
| Neither | 48 | 48 | 48 |
| Pressure | 48 | 8 | 48 |
| Revision | 8 | 48 | 48 |
| Both | 8 | 48 | 48 |
| All | 112 | 152 | 192 |

**5. Competing explanations.** The relative gains have 95% intervals [.364, .469] and [.182, .234] on these invented examples.

**6. Engine decision.** Use this as a routing check only. Keep the PRISM result separate.

**7. Scope.** Roles and commands are explicit and the diagnostic grammar is known. Real intentions would have to be inferred.

[TP256-editor.json](../../../docs/exchange/r45/dec23a/results/TP256-editor.json) · [REGISTRATION.md](../../../docs/exchange/r45/dec23a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r45/dec23a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
