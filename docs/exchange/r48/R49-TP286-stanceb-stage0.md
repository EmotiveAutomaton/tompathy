# R49-TP286-stanceb-stage0 · Does the unmodified chat model stop cleanly within the generation allowance?

**1. Question and registration.** Does the unmodified chat model stop cleanly within the generation allowance? Fewer than 2% missing stop tokens and no empty answers.

**2. Sample and exclusions.** Pinned Qwen2.5-1.5B-Instruct on Spark CUDA. Synthetic openings excluded from the primary comparison. 200 opening prompts in 25 batches, eight per batch. All generations count.

**3. Calibration.** Check generated token IDs for the registered stop set. Strip special tokens to check empty replies.

**4. Result.** **Calibration failed.** 18 missing stops and 0 empty replies in 200 prompts.

| Maximum new tokens | Generated tokens | Missing stops | Empty | Seconds |
| --- | --- | --- | --- | --- |
| 512 | 53934 | 18 | 0 | 714.5 |

**5. Competing explanations.** A successful stop can end an unhelpful or inaccurate reply.

**6. Engine decision.** Hold the adapter track. Keep the frozen writer independent.

**7. Scope.** This check measures generation mechanics before any preference updates.

[TP286-stanceb-stage0.json](../../../docs/exchange/r49/dec30a/results/TP286-stanceb-stage0.json) · [REGISTRATION.md](../../../docs/exchange/r49/dec30a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r49/dec30a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
