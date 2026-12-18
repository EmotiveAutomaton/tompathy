# R42-TP207-confirm · Can reader W reproduce the small-talk annotations?

**1. Question and prediction.** Can reader W reproduce the small-talk annotations? Agreement must reach .60 before testing the proposed association.

**2. Source and size.** Class P. CaSiNo annotations and G67. 4,615 labelled turns across 396 dialogues. 0.360 seconds.

**3. Registered quantities.**

| Compared | Missing in gate | W positives | Reference positives | Kappa | Shuffle low | Shuffle median | Shuffle high |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 4615 | 0 | 857 | 1054 | 0.5992226 | -0.03129425 | 0.000359918 | 0.02668355 |

**4. Verdict.** **gate failed.** Agreement was 0.599222640, below .60. The unlabelled confirmation was withheld.

**5. Limit.** The 7,304 rows without a comparable annotation include three turns in annotated dialogues. They are outside the gate. The original TP198 association has no new confirmation. Require unrounded Cohen kappa of at least .60. Compare complete pairs only. Show the 2.5th, 50th and 97.5th percentiles after 200 permutations. The shuffle interval describes chance agreement.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP207-confirm.json](../../../docs/exchange/r42/block-132/results/TP207-confirm.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [w39_week42_r45_reader.py](../../../scripts/w39_week42_r45_reader.py) · [R42-G67.md](../../../docs/exchange/r48/R42-G67.md) · [R42-TP207-bind.md](../../../docs/exchange/r48/R42-TP207-bind.md) · [w39_week42_r44_gate.py](../../../scripts/w39_week42_r44_gate.py) · [Report builder](../../../scripts/r48_reports.py)
