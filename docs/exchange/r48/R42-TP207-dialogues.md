# R42-TP207-dialogues · How sensitive is the reader agreement miss to individual dialogues?

**1. Question and prediction.** How sensitive is the reader agreement miss to individual dialogues? The small distance to .60 may make the classification sensitive to a single dialogue.

**2. Source and size.** Class P. CaSiNo labelled turns and saved G67 marks. 4,615 turns in 396 dialogues. 0.331 seconds.

**3. Registered quantities.**

| Position | Both yes | W only | Annotation only | Both no | Kappa | Low | High | Precision | Low | High | Recall | Low | High |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| All | 651 | 206 | 403 | 3355 | 0.5992226 | 0.5683111 | 0.6296863 | 0.7596266 | 0.7271543 | 0.7912623 | 0.6176471 | 0.5861423 | 0.6488168 |
| First or last | 229 | 99 | 63 | 400 | 0.5712422 | 0.5121042 | 0.6281814 | 0.6981707 | 0.6487301 | 0.7471288 | 0.7842466 | 0.7371924 | 0.8296302 |
| Interior | 422 | 107 | 340 | 2955 | 0.586178 | 0.5483564 | 0.6219799 | 0.7977316 | 0.7601527 | 0.8339485 | 0.5538058 | 0.5164136 | 0.5924933 |

**4. Verdict.** **exploratory.** Leaving out one dialogue gave kappa from .597020 to .601939. Of 396 deletions, 57 reached .60. Recall was .78425 at the ends and .55381 in the interior. Precision ran the other way. The full .599223 remains a miss.

**5. Limit.** Deletion sensitivity does not license removing a dialogue. Kappa also depends on prevalence. There is no confirmation in the unlabelled set. Use the first and last ordinary turns as boundaries, before checking annotations. Keep all annotated turns. Show percentile intervals from 5,000 draws of whole dialogues with fixed marks. Precision and recall take the human annotation as reference.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP207-dialogues.json](../../../docs/exchange/r42/block-133/results/TP207-dialogues.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [EXPLORATORY.md](../../../docs/exchange/r42/block-133/EXPLORATORY.md) · [w39_week42_r45_followup.py](../../../scripts/w39_week42_r45_followup.py) · [test_w39_week42_r45_followup.py](../../../scripts/test_w39_week42_r45_followup.py) · [R42-TP207-confirm.md](../../../docs/exchange/r48/R42-TP207-confirm.md) · [Report builder](../../../scripts/r48_reports.py)
