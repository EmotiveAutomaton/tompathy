# R49-TP287-bind · Which speech inputs can enter the time-local extraction?

**1. Question and registration.** Which speech inputs can enter the time-local extraction? Verify audio, model and component keys before deriving features.

**2. Sample and exclusions.** Workstation-only intake. The full source audit remains on the workstation. 6,996 eligible SUBESCO clips and 1,085 VIVAE bursts. Keep all repeated waveforms out of the SUBESCO analysis.

**3. Calibration.** Verify ordered input hashes and model revision. Check transcript availability separately.

**4. Result.** **Description.** Both studio inputs passed intake. The full spontaneous speech collection is unavailable.

| Source | Intake disposition |
| --- | --- |
| SUBESCO and VIVAE | Eligible for local extraction |
| Seamless | 1,652 audio sides in 27 components |
| AMI | Partial inventory, alignment pending |
| CMU-MOSEI | No local raw audio found |

**5. Competing explanations.** Audio availability alone does not establish transcript alignment.

**6. Engine decision.** Run the verified portion on the workstation CPU and retain the missing-source flags.

**7. Scope.** Inventory only. No individual records, acoustic features or fitted weights leave the workstation.

[TP287-bind.json](../../../docs/exchange/r49/dec30a/results/TP287-bind.json) · [REGISTRATION.md](../../../docs/exchange/r49/dec30a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r49/dec30a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
