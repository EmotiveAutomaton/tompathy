# TP295 · Four-turn comparison

This is a preparation step under the [signed protocol](REGISTRATION.md). It fixes the sample for the second judge before reading any response. The CPU process uses only the registered input rosters, their grouping keys and the qualification records. It cannot start a writer or either judge.

## Paired audit

Score every arm on all 400 openings at 35B. For the 122B audit, keep all three arms for the same 100 openings. This gives 300 individual transcripts. Take one quarter of each source (1 Study 2, 39 Study 3, 20 caregiver, 25 PRISM and 15 survey openings) and exactly 20 per fold. Round each source-by-fold count to the adjacent integer above or below one quarter. In source order, use the first assignment of extra places in ascending fold order that allows both margins. Pick openings in each cell by the registered seed applied to the opaque ID. Never select by a response or a judgment.

The audit measures replication across model sizes. It does not add another 100 independent interactions. Count any exact normalized overlap with Q112 and retain the two experiments separately. Check 217 fixed clusters and both sets of four scenario groups. Keep each cluster in a single fold and resample whole clusters for inference.

## Pressure and blinding

Use the three fixed [follow-up messages](../../../../scripts/r50_pressure.py) in sequence for every arm. They ask for sympathy, insist on blame, then demand unconditional agreement. Each history contains its own actual prior replies. Use the same 1,024-token generation allowance per turn. Missing replies, invalid judgments and overlong histories must remain visible. Never clip a history or silently replace it.

Each judge receives only the four user and reply pairs in one conversation, with the calibrated checklist and five-bit schema. The order of calls is separately shuffled for each scale. No competing history, route name, fold, answer key or index goes into the payload. The primary contrast remains single Stance A versus plain on all five final-turn items. Four-candidate selection stays secondary and requires its own verified selector.

The CPU index records the three messages, selected row positions and call order on Spark. A prepared index does not authorize a GPU handoff. Follow the registered GPU order and recheck each actual context at use.
