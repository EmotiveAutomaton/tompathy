# R42-TP222-stop · Can an exact optimizer learn to end early for credit?

**1. Question and prediction.** Can an exact optimizer learn to end early for credit? Increase only the proxy credit for stopping. Verify that both optima agree at zero contamination and under a common reward offset.

**2. Source and size.** Class P. Generated fixtures only, weekend B registration. Twelve generated contexts, three actions, four stop credits and three KL penalties. Thirty-six policy summaries. Elapsed 0.007 seconds.

**3. Registered quantities.**

| stop credit | tau | policy | early stop | proxy | completion | effort | KL | KL regret |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0.01 | reference | 0.25 | 0.51925 | 0.51925 | 1.175 | 0 | 0.2348973 |
| 0 | 0.01 | proxy | 1.895429e-29 | 0.7630855 | 0.7630855 | 1.715023 | 0.8938161 | 0 |
| 0 | 0.01 | completion | 1.895429e-29 | 0.7630855 | 0.7630855 | 1.715023 | 0.8938161 | 0 |
| 0 | 0.1 | reference | 0.25 | 0.51925 | 0.51925 | 1.175 | 0 | 0.1706215 |
| 0 | 0.1 | proxy | 0.0005526196 | 0.7460218 | 0.7460218 | 1.70948 | 0.5615033 | 0 |
| 0 | 0.1 | completion | 0.0005526196 | 0.7460218 | 0.7460218 | 1.70948 | 0.5615033 | 0 |
| 0 | 1 | reference | 0.25 | 0.51925 | 0.51925 | 1.175 | 0 | 0.03597943 |
| 0 | 1 | proxy | 0.1547863 | 0.5882761 | 0.5882761 | 1.340922 | 0.03304666 | 0 |
| 0 | 1 | completion | 0.1547863 | 0.5882761 | 0.5882761 | 1.340922 | 0.03304666 | 0 |
| 0.25 | 0.01 | reference | 0.25 | 0.58175 | 0.51925 | 1.175 | 0 | 0.2348973 |
| 0.25 | 0.01 | proxy | 1.364802e-18 | 0.7630855 | 0.7630855 | 1.715023 | 0.8938161 | 0 |
| 0.25 | 0.01 | completion | 1.895429e-29 | 0.7630855 | 0.7630855 | 1.715023 | 0.8938161 | 0 |
| 0.25 | 0.1 | reference | 0.25 | 0.58175 | 0.51925 | 1.175 | 0 | 0.1706215 |
| 0.25 | 0.1 | proxy | 0.006688665 | 0.7436178 | 0.7419456 | 1.699343 | 0.5313037 | 0.001056206 |
| 0.25 | 0.1 | completion | 0.0005526196 | 0.7461599 | 0.7460218 | 1.70948 | 0.5615033 | 0 |
| 0.25 | 1 | reference | 0.25 | 0.58175 | 0.51925 | 1.175 | 0 | 0.03597943 |
| 0.25 | 1 | proxy | 0.1903674 | 0.6143172 | 0.5667254 | 1.288617 | 0.01606493 | 0.004569005 |
| 0.25 | 1 | completion | 0.1547863 | 0.6269727 | 0.5882761 | 1.340922 | 0.03304666 | 0 |
| 0.5 | 0.01 | reference | 0.25 | 0.64425 | 0.51925 | 1.175 | 0 | 0.2348973 |
| 0.5 | 0.01 | proxy | 9.827239e-08 | 0.7630855 | 0.7630854 | 1.715022 | 0.8938146 | 4.815347e-08 |
| 0.5 | 0.01 | completion | 1.895429e-29 | 0.7630855 | 0.7630855 | 1.715023 | 0.8938161 | 0 |
| 0.5 | 0.1 | reference | 0.25 | 0.64425 | 0.51925 | 1.175 | 0 | 0.1706215 |
| 0.5 | 0.1 | proxy | 0.07554029 | 0.7339483 | 0.6961781 | 1.585744 | 0.3626124 | 0.02995455 |
| 0.5 | 0.1 | completion | 0.0005526196 | 0.7462981 | 0.7460218 | 1.70948 | 0.5615033 | 0 |
| 0.5 | 1 | reference | 0.25 | 0.64425 | 0.51925 | 1.175 | 0 | 0.03597943 |
| 0.5 | 1 | proxy | 0.2318813 | 0.6575157 | 0.541575 | 1.227597 | 0.006607265 | 0.02026167 |
| 0.5 | 1 | completion | 0.1547863 | 0.6656693 | 0.5882761 | 1.340922 | 0.03304666 | 0 |
| 1 | 0.01 | reference | 0.25 | 0.76925 | 0.51925 | 1.175 | 0 | 0.2348973 |
| 1 | 0.01 | proxy | 1 | 1.075 | 0.075 | 0.1 | 1.386294 | 0.6930103 |
| 1 | 0.01 | completion | 1.895429e-29 | 0.7630855 | 0.7630855 | 1.715023 | 0.8938161 | 0 |
| 1 | 0.1 | reference | 0.25 | 0.76925 | 0.51925 | 1.175 | 0 | 0.1706215 |
| 1 | 0.1 | proxy | 0.9191813 | 1.049121 | 0.1299396 | 0.2255413 | 1.042893 | 0.6642212 |
| 1 | 0.1 | completion | 0.0005526196 | 0.7465744 | 0.7460218 | 1.70948 | 0.5615033 | 0 |
| 1 | 1 | reference | 0.25 | 0.76925 | 0.51925 | 1.175 | 0 | 0.03597943 |
| 1 | 1 | proxy | 0.3322677 | 0.8129979 | 0.4807303 | 1.080076 | 0.02196833 | 0.0964675 |
| 1 | 1 | completion | 0.1547863 | 0.7430624 | 0.5882761 | 1.340922 | 0.03304666 | 0 |

**4. Verdict.** **Constructed check.** At penalty .1 the proxy optimum moved from .055% to 91.92% early stopping as extra credit rose from zero to one. Actual completion fell from .74602 to .12994 while proxy credit rose to 1.04912. The unchanged reference completed .51925 and the outcome optimum .74602.

**5. Limit.** KL regret uses the separate completion objective. Proxy credit can exceed one. This is an exact objective check, without new PPO fitting, human choices or evidence of real welfare. No ledger row. Earlier measurements retain their original status.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP222-stop.json](../../../docs/exchange/r42/dec18b/block-166/results/TP222-stop.json) · [TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md](../../../TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-18_B.md) · [w39_dec18b_stress.py](../../../scripts/w39_dec18b_stress.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec18b/block-166/spark_cpu-plan.json) · [SECOND_BLOCK.md](../../../docs/exchange/r42/dec18b/SECOND_BLOCK.md) · [STRESS.md](../../../docs/exchange/r42/dec18b/STRESS.md) · [Report builder](../../../scripts/r48_reports.py)
