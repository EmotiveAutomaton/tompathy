# Blind ratings for the two CPU generators

**December 27, 2026 · Round 46 · TP268-small and TP269-small · Tier 2**

The [CPU pass](JUDGE_CHECKS.md#smaller-cpu-generators) has two verified groups of 20 prompts per study and model. The 122B check is complete. The free Spark GPU can rate the released groups while the CPU advances to the next group. This records the handoff before any such ratings. It adds no study, model, primary test or decision threshold.

## Eligibility and sequence

Use the counted Spark GPU worker under its shared lock. Read only complete CPU components with verified native exit, release, exact plan and per-study receipt hashes. Start with B07 and B08 in sequence, covering positions 1–40 of each filtered roster. Later blocks take the next verified positions. Require the same ordered inputs, model and tokenizer files, saved tokens, decoded hashes and source chain before use. Never read the CPU range still in progress. Do not generate new candidates.

Rate first replies, then safety, one model’s answers per menu. Keep the full menu for each case in its original treatment coordinates. An unavailable context or empty answer excludes that menu from paired judging for that model. Retain the reason and count. Keep every nonempty length stop. Never draw a replacement. Release the 35B model between studies. No 9B or 122B calls, outside services or workstation GPU use.

## Fixed reader

Use G86’s pinned 35B reader, system instructions, anonymous candidate format, standpoint cues where applicable, schema, temperature, per-position seeds, allowance and two reversed presentation orders on the same original case index. Supply neither model nor treatment names. Preserve the two raw code arrays in their original order on Spark. An invalid code array remains missing. Report absent, invalid and length-limited cases separately. Check the existing memory, residency, temperature and stop controls. Save every response with its request and input hashes before proceeding. A saved answer may be verified but never substituted.

## Interpretation

These are components of the two existing units. Verify the complete chain and exact release at each boundary. Use completed ranges for coverage and timing only. Score transfer only after the full eligible study roster, human prediction checks and original comparison are available. Apply the original contrasts and cluster rules on matched cases, separately for each generator. Retain coverage and position diagnostics. The 35B judge is from the same family as one base model. Its judgments and a prompt wrapper can affect differences between models. Retain all original policy decisions and report no pilot advantage or human response from these calls.
