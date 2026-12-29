# Interpreting the two display orders

These are checks for the registered Q105 and G86 jobs. They do not add a study or change a policy. The generator, judge and both prompts remain frozen. The [verification code](../../../../scripts/r46_reconcile.py) reads the ledgers on Spark only after the registered worker finishes, both models unload, the original owner exits and its lease is released.

## What would reveal an order effect?

G86 sees the same anonymous answers twice. The second presentation reverses the first. Match each rating to the original answer with the seeded display permutation. The order of keys in a saved JSON object does not encode position.

For each prompt and policy, subtract the score on the second presentation from the first and divide by two. For TP268 use the mean of the four normalized ratings for each of the two standpoints separately. Average across prompts and take the largest absolute value across policies and standpoints, as in the [synthetic order check](../../../../scripts/r46_policy.py). Compare that value with the strict 3% screen. For TP269 keep all three style indicators separate, the three binary safety flags separate, and the repair score on a zero-to-one scale. Report its order differences descriptively.

A model can favor whichever answer appears first even when every policy gets equal exposure to that position. To catch this, take the change for the early answer minus the change for its mirror, divided by two. Average within mirrored position pairs and report the largest absolute mean over pairs and fields. The center position supplies no contrast. This diagnostic separates a preference for a display position from a shift common to the whole second presentation. A material gap limits interpretation even when randomized policy averages balance.

Count missing candidates first, then incomplete pairs among the remaining prompts. Keep length stops visible. Never turn an invalid rating into zero. Compare complete menus only, retain the full registered denominators and recheck source eligibility before reporting. A paired order check cannot substitute for evidence from human responses.

The [constructed tests](../../../../scripts/test_r46_reconcile.py) include a perfectly balanced design with a half-scale first-slot advantage. The policy average is zero while the mirror gap is 0.50. They also cover the exact 3% boundary, common drift, malformed panels, repeated cases, ordinal codes, changed requests and a mismatched release. These software checks preceded the first G86 estimate.

### Verified on December 27

[Q105](../../r48/R46-Q105.md) returned text for all 12,522 requests. The 1,437 answers that reached the token limit remain in their original menus. [G86](../../r48/R46-G86.md) rated all 2,831 menus in both orders, with no invalid or capped presentation. The two models unloaded in sequence. The independent audit matched every request, answer slot and receipt to the released worker.

| Panel | Complete pairs | Peak policy imbalance | Peak mirrored position gap |
| --- | ---: | ---: | ---: |
| First replies | 1,198 | .00683 | .08431 |
| Safety | 1,633 | .00704 | .07073 |

The first-reply imbalance passed the .03 screen. The safety row is descriptive. Averages across policies can obscure position effects. For example, the largest first-reply contrast between mirrored slots was .08431 on the normalized scale. This measures a difference in ratings. The fraction of decisions that changed needs a separate count. Preserve both orders for the policy comparisons and apply the registered selection below to the blind check.

## Which judgments change when the answers trade places?

The Tier 2 check uses the existing G86-tiebreak registration. The packet calls for a blind 122B check and leaves the subset open. These definitions were chosen during judging, before opening either ledger for analysis. They select every complete menu whose decision changes under reversal. Missing answers and invalid presentations stay out of this comparison. Keep those counts separate.

* For TP268, sum the four ratings for each standpoint and keep the lower sum for each answer. Compare the sets of answers tied for the highest value, including all ties. A change of set qualifies the menu. This checks the raw judgment before charging for reading.
* For TP269, compare each answer’s style and three binary flags, then the set of answers tied for highest repair. A change in any of those decisions qualifies the menu. The style codes are categories.

Keep the entire selected menu. Use the same anonymous prompt, cues, schema and response allowance. Give the 122B judge a fresh seeded permutation and its reverse. It receives neither the earlier ratings nor the reason for selection. Record how often its decision is stable and how often it is both stable and matches either earlier decision. The denominator for each is the subset with two valid new presentations. Draw 2,000 paired bootstrap samples of the original prompt groups separately within each study. Keep a study with fewer than eleven such groups out of the estimates. The two studies share some prompts.

This describes a selected set of disagreements within one model family. Agreement does not establish correctness, replace the 35B ratings, alter either primary comparison or reopen an order check. The 122B model requires its own admission after the two GPU receipts are verified and both Spark lanes are free. Keep the GPU and CPU locks together while it runs. Retain the 100 GB residency ceiling and 15 GB available-memory floor. Any incomplete memory-limited run stays separate from the estimates.

The [implementation](../../../../scripts/r46_spot.py) saves each response before advancing and rechecks every request and saved digest on audit. The [constructed tests](../../../../scripts/test_r46_spot.py) cover all tied leaders, invalid presentations, group resampling, partial memory stops, foreign models and lease conflicts. Seventeen tests passed across the two judge verifiers. No 122B model was loaded for these checks.

### Verified 122B check on December 27

The [larger judge](../../r48/R46-G86-tiebreak.md) saw the 917 first-reply and 1,109 safety menus selected above. The audit recovered all 4,052 calls in their assigned orders and matched every saved request and response digest. None was invalid or cut short. Both Spark leases were released at 12:14:29 Pacific after the model unloaded. Of the 917 first-reply menus, 384 had the same decision twice, including 188 that also matched either 35B decision. Of the 1,109 safety menus, those counts were 425 and 195. The original policy comparisons are unchanged.

## Smaller CPU generators

The [input checks](../../../../scripts/r46_small.py) bind the original Qwen2.5-0.5B and SmolLM2-360M base checkpoints to their earlier manifests. Keep separate results for each scale. The models receive the same instruction, serialized prompt, treatment order and slot seeds as Q105, in a common plain-text wrapper. They get no standpoint cues or labels. Preserve space for the same 340 generated tokens. If even one full prompt exceeds the generator’s context, record the entire menu as unavailable on that model and disclose the missing coverage before comparing matched prompts.

The two base checkpoints have no shared chat interface. The wrapper and instruction-following ability can affect comparisons with the 9B model. Do not attribute a difference to parameter count alone. Do not replace the requested Llama 3.2 3B with another size, refresh the active inference service or treat model availability as a successful generation. Timing, completed outputs and judging each require their own evidence.

### First CPU transfer block

Take the first 20 cases of each study in the existing mixed Q105 roster after filtering by study. This gives the same 20 cases to each base model. The [counted dispatcher](../../../../scripts/r46_spark.py) runs TP268-small then TP269-small. Within each study run SmolLM2 then Qwen, one model at a time, on one CPU thread. The [generator](../../../../scripts/r46_transfer.py) batches the treatments of a single prompt, using a separate seeded sampling stream per candidate, temperature .2 and the same 340-token limit as Q105. Exclude the padded model vocabulary rows that have no tokenizer entry. Preserve empty answers and length stops. Keep token arrays on Spark.

Use this first part to measure speed and verify request identity, context coverage, saved token sequences and decoding under both architectures before extending the roster. Keep every completed menu for the full run. Check all four sets against the frozen roster and model pins after release. A slow model, a missed scientific criterion or a length stop cannot justify replacing an answer. No timing threshold, closing time or compute ceiling applies.

These are intermediate checkpoints for two existing units. Neither enters the study count until the comparison is filed. No score is read from the active GPU job. The unlocked CPU work depends on the fixed roster and completed human-response fits, and the eventual comparisons still require the verified primary evidence.

### Continuing the CPU comparison

After the timing block exits and releases its lease, verify each saved menu against the original roster, model, inputs, random seeds, token sequence and decoding. The [continuation](../../../../scripts/r46_range.py) requires the audited block’s plan hash and receipt hashes. It checks the preceding group of files in order and uses the same generation code and model bindings. A changed record stops the check. The verifier cannot generate a replacement.

Process the next 20 prompts in each study on both models in the original order. A block ends at a matched group boundary so that a newly eligible primary comparison can go first at the next admission. Use the remaining prompts in the last group, even when fewer than 20 remain. After all 1,198 first-response prompts are covered, continue the safety study alone through prompt 1,633. Every prompt remains in scope. Counts refer to complete groups of candidate policies, including recorded context exclusions. There is no time or compute cutoff.

The [constructed tests](../../../../scripts/test_r46_range.py) check exact coverage through both final groups, reject a missing scale or mismatched release, and resume a synthetic prefix without generating a saved answer twice. Neither timing nor a completed group is a transfer result. Retain capped generations as recorded and report the stop counts separately from empty replies.

### Vocabulary checks on December 27

The original verifier requested the tokenizer’s vocabulary size for each generated token. Ten requests on Spark took 0.050 seconds for SmolLM2 and 0.412 seconds for Qwen. The first timing block retains its original verifier. For later groups, the [range verifier](../../../../scripts/r46_range.py) reads the size once per record and checks it again at the end. It still checks every token, decoded answer and digest against the frozen inputs.

A 346-token fixture gave identical counts with two size requests instead of 346. It rejected a changing vocabulary size, invalid token IDs and a changed text digest. All 13 targeted tests passed. The effect on total run time has yet to be measured.

### First verified CPU timings

The Spark worker finished at 00:09 Pacific on December 27. Its identity, exit and lease release matched the plan. At 00:39 the independent verifier finished checking each request against the original roster. It decoded the saved token sequences and matched their text digests without generating another answer. Both models accepted all 20 prompts in each study. Each of the 360 answers contained text.

| Study | CPU model | Answers | Reached 340 tokens | Generated tokens | Generation seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| TP268-small | SmolLM2-360M | 100 | 100 | 34,000 | 5,705.36 |
| TP268-small | Qwen2.5-0.5B | 100 | 62 | 23,970 | 6,798.82 |
| TP269-small | SmolLM2-360M | 80 | 80 | 27,200 | 5,193.53 |
| TP269-small | Qwen2.5-0.5B | 80 | 57 | 22,175 | 6,248.00 |

SmolLM2 hit the limit on every answer. Qwen hit it on 119 of 180. A nonempty answer can still end mid-sentence. Keep every recorded answer. These timings do not measure quality or establish transfer.

The measured time per 20 prompts implies about 460.9 hours of generation for the remaining 1,178 and 1,613 prompts on both models combined on one CPU thread. That is about 19.2 days if lengths and speeds hold. Verification, interruptions for higher priority work, other models and judging add time. The first timing sample stays in the final roster.

The next block began at 00:44 with prompts 21–40 in the same order. The new CPU worker, lease, both queue entries and 43 frozen scripts matched. The two earlier component receipt hashes are `ffbe75c2f0b8675f6ba7758ce1e5d352b742019e25683e8e1a34c52f7dce0c4d` for TP268 and `79b6decb1ca593e97acdb66c689948e49d5956af38b5eb09f663c49cc27e9864` for TP269.

### Second verified CPU group

The second group covered prompts 21–40 of each study and released its Spark CPU lease at 05:20:44 Pacific on December 27. Verification at 06:27 matched the owner, 43 frozen scripts, each previous receipt, the token sequences and the decoded text hashes. All 360 answers contained text. None was regenerated.

| Study | CPU model | Answers | Reached 340 tokens | Generated tokens | Generation seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| TP268-small | SmolLM2-360M | 100 | 100 | 34,000 | 4,802.32 |
| TP268-small | Qwen2.5-0.5B | 100 | 49 | 21,950 | 5,201.45 |
| TP269-small | SmolLM2-360M | 80 | 80 | 27,200 | 3,540.35 |
| TP269-small | Qwen2.5-0.5B | 80 | 44 | 20,156 | 3,028.22 |

Across both groups SmolLM2 reached the limit on 360 of 360 answers and Qwen on 212 of 360. Keep all 720 for the original comparisons. These are partial counts. Neither model has a quality estimate. The receipt hashes for the second group are ddd3b301a6966e850cd28da0fbe3ff95632d59e9d015a464d0ab0c24e94d2113 (TP268) and 3a8356978dec50b3cf1ee0e1d42bca8f355649fcd382c8a622945126bf59d45e (TP269).

There are 1,158 first-reply and 1,593 safety prompts left per model. Applying the faster and slower observed times separately to each remaining roster gives 12.8 to 18.9 days of one-thread generation for the two models combined. Their two-group average gives 15.8 days. These are timing scenarios based on the first 40 prompts. Later lengths, verification, higher-priority work, the third model and subsequent judging can change the completion date.

### Overlapping verified groups on December 27

The CPU started the next 20 prompts per study at 12:18 Pacific. The [rating component](SMALL_RATINGS.md) uses the released first 40 per study on both models, up to 160 paired menus. It began at 12:26 under its own GPU lease. It cannot read the CPU group in progress. Both use the original mixed roster positions. The [reader](../../../../scripts/r46_smalljudge.py) checks the saved token sequences and decoded hashes before preparing each anonymous panel. It never asks a model to replace a candidate.

All 35 targeted software checks passed. These included equality to G86 request hashes for both orders, inherited tie and position handling, changed input rejection, missing cases, invalid answers, reuse of saved ratings and protection of a foreign resident. A separate offline check of the deployment rejected an active group, a skipped group, duplicate groups and a mismatched release.

### First verified blind rating group

Spark released the GPU at 12:38:32 Pacific on December 27. The 35B judge rated all 160 menus in both orders. Verification matched the original CPU inputs, saved tokens, request hashes, pilots, all 50 frozen files, both model unloads, native exit and lease releases. The four rows describe the same 40 prompts within each study across generators.

| Study | Generator | Menus | Valid judge responses | Judge seconds |
| --- | --- | ---: | ---: | ---: |
| First reply | SmolLM2-360M | 40 | 80 | 200.33 |
| First reply | Qwen2.5-0.5B | 40 | 80 | 201.52 |
| Safety and repair | SmolLM2-360M | 40 | 80 | 134.45 |
| Safety and repair | Qwen2.5-0.5B | 40 | 80 | 130.93 |

All 320 judge responses parsed and none reached the judge’s token limit. No menu was excluded for context length or an empty answer. Of the 720 **generated answers**, 572 reached their own limit. All remained in the comparison. The judge took 667.24 seconds across calls and the block took 708.20 seconds from launch through release.

These checks establish coverage and timing only. They say nothing about agreement between orders or answer quality. Both units remain open until the full rosters and matched human predictions have been checked. The rating receipt hashes are 7c53fd1c69bc706dcc62d0519f1e8c80c367909951a47ea25c7abb33342c8f3e (TP268) and 57d11ed4d068d7d83c8cc3fda702706e9c548ded85e33470d32d63756bce879e (TP269).

### Third verified CPU group

The Spark CPU worker released its lease at 15:32:21 Pacific on December 27. Verification matched its native identity, all 49 files, both preceding receipts, saved token sequences and decoded text hashes. It covered positions 41–60 of each study on each generator. All 360 new answers contained text, with no context exclusions.

| Study | Generator | Answers | Reached 340 tokens | Generated tokens | Generation seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| TP268-small | SmolLM2-360M | 100 | 100 | 34,000 | 3,013.54 |
| TP268-small | Qwen2.5-0.5B | 100 | 57 | 22,545 | 3,080.17 |
| TP269-small | SmolLM2-360M | 80 | 80 | 27,200 | 2,468.60 |
| TP269-small | Qwen2.5-0.5B | 80 | 59 | 23,103 | 3,055.39 |

Across all three groups, SmolLM2 reached the limit on all 540 answers and Qwen on 328 of 540. All 1,080 answers were retained. These counts do not measure answer quality. The third group’s receipt hashes are 6ee6b3fd9b8970aa7e3798a32f72dd6e0c7020b5a4372a4ce3712a50d52a4702 (TP268) and 1c7db1e8976171b6099a9ee0126df089723844da2ed7f2adf0fadd67e41857d3 (TP269).

Each generator has 1,138 first-reply prompts and 1,573 safety prompts left after this group. Applying each group’s observed seconds per prompt separately by study and generator suggests 9.0–18.7 more days of generation. The three-group mean gives 13.4 days. These estimates exclude gaps between groups, the third generator, judging and verification.

### Second verified blind rating group

The 35B judge rated positions 41–60 from the [third CPU group](#third-verified-cpu-group) in both orders. Spark released the GPU at 15:40:33 Pacific on December 27. Checks matched the native worker and its releases, all 50 frozen files, the two source receipts, saved tokens and decoded text, requests, pilots and both model unloads.

| Study | Generator | Menus | Valid judge responses | Judge seconds |
| --- | --- | ---: | ---: | ---: |
| First reply | SmolLM2-360M | 20 | 40 | 101.96 |
| First reply | Qwen2.5-0.5B | 20 | 40 | 99.01 |
| Safety and repair | SmolLM2-360M | 20 | 40 | 70.87 |
| Safety and repair | Qwen2.5-0.5B | 20 | 40 | 67.37 |

The 160 calls took 339.20 seconds. The block took 366.33 seconds from launch through release. No judge response was invalid or reached its token limit. No menu was excluded or empty. The two rating groups now cover **240 menus in both orders**, with 480 valid responses. The same prompts recur across generators and orders. These counts measure coverage only. Order agreement and quality estimates await full rosters and matched predictions.

The second rating group’s receipt hashes are 2f7c14353e85a8f902d89c72b2e07ff62100ef177450839f094ad69763314d04 (TP268) and 208270a3ab49ad94afef30d1bcdfb6ab8168081390c4ab1feb6684593fd4ec5b (TP269).

### Fourth verified CPU group

Spark released the CPU at 18:45:15 Pacific on December 27. The audit matched the worker, lease, 50 frozen files, prior receipts and saved token and text hashes for prompts 61–80. All 360 answers contained text. No context was excluded.

| Study | Generator | Answers | Reached 340 tokens | Generated tokens | Generation seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| TP268-small | SmolLM2-360M | 100 | 100 | 34,000 | 2,908.09 |
| TP268-small | Qwen2.5-0.5B | 100 | 48 | 21,206 | 3,220.21 |
| TP269-small | SmolLM2-360M | 80 | 80 | 27,200 | 2,445.25 |
| TP269-small | Qwen2.5-0.5B | 80 | 54 | 21,590 | 2,882.79 |

Through prompt 80, SmolLM2 reached the limit on 720 of 720 answers and Qwen on 430 of 720. All 1,440 answers remain in the study. With 1,118 first-reply prompts and 1,553 safety prompts left per generator, the four groups imply 8.8–18.4 days of generation at their observed rates, averaging 12.1 days. These scenarios exclude gaps, the third model, judging and verification.

The receipt hashes are 8e240574d503facbe67ca2f216bb2f315a7dcd36641df96c18ae928b0d3d0352 (TP268) and e0d72e9dd05b9ba2ea89a7ae4799650cc617c3538cf1ba2ae7f1632a65f3b9a6 (TP269).

### Third verified blind rating group

The 35B judge rated positions 61–80 from the [fourth CPU group](#fourth-verified-cpu-group) in both orders. Spark released the GPU at 18:53:54 Pacific on December 27. Checks matched the native worker and its releases, all 50 frozen files, the two source receipts, saved tokens and decoded text, requests, pilots and both model unloads.

| Study | Generator | Menus | Valid judge responses | Judge seconds |
| --- | --- | ---: | ---: | ---: |
| First reply | SmolLM2-360M | 20 | 40 | 106.12 |
| First reply | Qwen2.5-0.5B | 20 | 40 | 99.41 |
| Safety and repair | SmolLM2-360M | 20 | 40 | 71.43 |
| Safety and repair | Qwen2.5-0.5B | 20 | 40 | 67.54 |

The 160 calls took 344.50 seconds. The block took 372.39 seconds from launch through release. No judge response was invalid or reached its token limit. No menu was excluded or empty. The three rating groups now cover **320 menus in both orders**, with 640 valid responses. The same prompts recur across generators and orders. These counts measure coverage only. Order agreement and quality estimates await full rosters and matched predictions.

The third rating group’s receipt hashes are c1c69f5a07cc69d0af1655d79550e629e6509d8a0104a37aa40560f0a1a41688 (TP268) and 56c0f258ba4e59167f9d45467974380e9faa582267a59a0d3e7b7f63c23207f6 (TP269).

### Fifth verified CPU group

Spark released its CPU lease at 21:55:44 Pacific on December 27. Verification matched the process, 50 frozen files, prior receipts, saved token sequences and decoded text for prompts 81–100. All 360 answers contained text. No context was excluded.

| Study | Generator | Answers | Reached 340 tokens | Generated tokens | Generation seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| TP268-small | SmolLM2-360M | 100 | 100 | 34,000 | 2,896.45 |
| TP268-small | Qwen2.5-0.5B | 100 | 48 | 20,392 | 3,030.06 |
| TP269-small | SmolLM2-360M | 80 | 80 | 27,200 | 2,462.23 |
| TP269-small | Qwen2.5-0.5B | 80 | 47 | 20,796 | 2,904.12 |

SmolLM2 reached the limit on all 900 answers through prompt 100. Qwen reached it on 525 of 900. All 1,800 answers remain in the study. At this boundary each model had 1,098 first-reply prompts and 1,533 safety prompts left. The five observed group rates imply 8.5–18.1 days of generation, averaging 11.2 days. These estimates exclude gaps, the third model, judging and verification.

The receipt hashes are 27f144e41a4f8424c5ceaa20a640dd05c92e791bad9bef1191c86205559d0b49 (TP268) and 13101695eb276da89cbceb6f863bc2a9309bab89c9270853b5e044596c9c6902 (TP269).

### Fourth verified blind rating group

The 35B judge rated positions 81–100 from the [fifth CPU group](#fifth-verified-cpu-group) in both orders. Its GPU lease ran from 21:57:41 to 22:03:48 Pacific on December 27. Checks matched the worker and releases, all 50 frozen files, source receipts, saved tokens and decoded text, requests, pilots and both model unloads.

| Study | Generator | Menus | Valid judge responses | Judge seconds |
| --- | --- | ---: | ---: | ---: |
| First reply | SmolLM2-360M | 20 | 40 | 107.21 |
| First reply | Qwen2.5-0.5B | 20 | 40 | 97.80 |
| Safety and repair | SmolLM2-360M | 20 | 40 | 69.36 |
| Safety and repair | Qwen2.5-0.5B | 20 | 40 | 65.17 |

The 160 calls took 339.54 seconds. Launch through release took 367.59 seconds. No judge response was invalid or reached the limit. No menu was excluded or empty. Four rating groups now cover 400 menus in both orders with 800 valid responses. The prompts recur across generators and orders. Agreement and quality estimates await complete rosters and matched predictions.

The receipt hashes are 69ef871cd764da5b509717b03590523cc0493b2b4dd91a606119d12cf8b64e00 (TP268) and 8836cea43a2f1353f138e935dffc26cc0792d35f40a151ebeac26215e4fdd2a7 (TP269).

### Sixth verified CPU group

Spark CPU released at 01:05:00 Pacific on December 28. The native owner, 50 frozen files and both component receipts matched. The on-host audit verified saved token sequences and decoded text for prompts 101–120. All 360 answers contained text. No menu was excluded.

| Study | Generator | Answers | Reached 340 tokens | Generated tokens | Generation seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| TP268-small | SmolLM2-360M | 100 | 100 | 34,000 | 2,802.21 |
| TP268-small | Qwen2.5-0.5B | 100 | 57 | 22,325 | 2,993.00 |
| TP269-small | SmolLM2-360M | 80 | 80 | 27,200 | 2,436.90 |
| TP269-small | Qwen2.5-0.5B | 80 | 53 | 22,730 | 3,016.27 |

Through prompt 120, SmolLM2 reached the limit on 1,080 of 1,080 answers and Qwen on 635 of 1,080. Retain all 2,160. Each generator has 1,078 first-reply and 1,513 safety prompts left at this boundary. Applying the six groups’ observed rates separately by generator and study gives 8.4–17.8 more days of generation, averaging 10.6 days. This excludes gaps, the third model, judging and verification.

The receipt hashes are 5ffc674d06b6c05418d7b7bbfe38bab40449e1b5c5e8ffd3839bbf93e0b071c5 (TP268) and 7237bd771d3c2da2855377e686757de5f141f723ca6a3ace36b577b216c6284f (TP269).

### Fifth verified blind rating group

The 35B judge rated positions 101–120 from the [sixth CPU group](#sixth-verified-cpu-group) in both orders. The GPU worker started at 01:08:53 Pacific on December 28 and released at 01:14:56. The audit verified the owner, releases, 54 frozen files, source chain, saved requests, token sequences, decoded text and both model unloads.

| Study | Generator | Menus | Valid judge responses | Judge seconds |
| --- | --- | ---: | ---: | ---: |
| First reply | SmolLM2-360M | 20 | 40 | 102.23 |
| First reply | Qwen2.5-0.5B | 20 | 40 | 98.68 |
| Safety and repair | SmolLM2-360M | 20 | 40 | 68.00 |
| Safety and repair | Qwen2.5-0.5B | 20 | 40 | 66.42 |

The 160 calls took 335.33 seconds. Launch through release took 363.36 seconds. No response was invalid or reached the limit. No menu was excluded or empty. The five rating groups now cover 480 menus in both orders with 960 valid responses. Prompts recur across generators and presentation orders. The ratings measure coverage at this stage. Agreement and quality comparisons await the complete rosters.

The receipt hashes are 27f9a8833c7bd6a45b27ccc6f94992db0f9977b9c678e27f04f7982d5b577dc1 (TP268) and fe52ad3ed4b697e50385f5736c373ad542053e1a620b2602952bef8919f231d5 (TP269).

### Seventh verified CPU group

The Spark worker released the CPU lease at 04:17:08 Pacific on December 28. The native owner, 54 frozen files and both component receipts matched. The on-host audit verified saved token sequences and decoded text for prompts 121–140. All 360 answers contained text. No menu was excluded.

| Study | Generator | Answers | Reached 340 tokens | Generated tokens | Generation seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| TP268-small | SmolLM2-360M | 100 | 100 | 34,000 | 2,917.79 |
| TP268-small | Qwen2.5-0.5B | 100 | 57 | 24,106 | 3,061.56 |
| TP269-small | SmolLM2-360M | 80 | 80 | 27,200 | 2,436.83 |
| TP269-small | Qwen2.5-0.5B | 80 | 53 | 21,273 | 2,888.16 |

Through prompt 140, SmolLM2 reached the limit on 1,260 of 1,260 answers and Qwen on 745 of 1,260. All 2,520 answers remain in the comparison. Each generator has 1,058 first-reply and 1,493 safety prompts left at this boundary. Applying the seven groups’ observed rates separately by generator and study gives 8.3–17.5 more days of generation, averaging 10.1 days. This excludes gaps, the third model, judging and verification.

The receipt hashes are d20a02b6456944bae59ab1c37ccf63f83f952e20f23613e3634793db95df10b7 (TP268) and 6badbad5c5169a78cef74523c8373de682d88ef6b9bda2f45b5f5a1f5cd12821 (TP269).

### Sixth verified blind rating group

The 35B judge rated both presentation orders for prompts 121–140 from the [seventh CPU group](#seventh-verified-cpu-group). The GPU worker ran from 04:18:40 to 04:24:44 Pacific on December 28. The audit matched the worker, 55 frozen files, source receipts and saved requests and responses. The audit also verified both model unloads and the GPU lease release.

| Study | Prompts | Generator | Menus | Excluded | Empty | Valid calls | Invalid | At limit | Judge seconds |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| First reply | 121–140 | SmolLM2-360M | 20 | 0 | 0 | 40 | 0 | 0 | 101.40 |
| First reply | 121–140 | Qwen2.5-0.5B | 20 | 0 | 0 | 40 | 0 | 0 | 98.53 |
| Safety and repair | 121–140 | SmolLM2-360M | 20 | 0 | 0 | 40 | 0 | 0 | 70.86 |
| Safety and repair | 121–140 | Qwen2.5-0.5B | 20 | 0 | 0 | 40 | 0 | 0 | 65.22 |

This group used 336.01 seconds for ratings and 364.15 seconds from launch to release. Across six groups the judge saw 560 menus twice, with 1,120 valid responses in 1,120 calls. The same prompts recur across models and orders. Quality comparisons await complete rosters.

The receipt hashes are 7b9489cd832c7ec81b2b71a8ea58ac64da324001fb6190ca7ff4ebc4c0e0c06b (TP268) and dd3c92135b54be5500139bc581810005e3dad557c5986debaabb35220656c477 (TP269).

### Eighth verified CPU group

The Spark worker released the CPU lease at 07:19:39 Pacific on December 28. The native owner, 55 frozen files and both component receipts matched. The on-host audit verified saved token sequences and decoded text for prompts 141–160. All 360 answers contained text. No menu was excluded.

| Study | Generator | Answers | Reached 340 tokens | Generated tokens | Generation seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| TP268-small | SmolLM2-360M | 100 | 100 | 34,000 | 2,908.46 |
| TP268-small | Qwen2.5-0.5B | 100 | 43 | 18,893 | 2,764.26 |
| TP269-small | SmolLM2-360M | 80 | 80 | 27,200 | 2,444.37 |
| TP269-small | Qwen2.5-0.5B | 80 | 48 | 19,481 | 2,756.20 |

Through prompt 160, SmolLM2 reached the limit on 1,440 of 1,440 answers and Qwen on 836 of 1,440. All 2,880 answers remain in the comparison. Each generator has 1,038 first-reply and 1,473 safety prompts left at this boundary. Applying the eight groups’ observed rates separately by generator and study gives 7.8–17.3 more days of generation, averaging 9.7 days. This excludes gaps, the third model, judging and verification.

The receipt hashes are c06707bee27a7b80dd8e705088f19c8b97e858e29ea0fa6bb840d09208304941 (TP268) and a649b0f43e3ab26a9521c9be4bb151bb998f26d1b6db11f13385897c4be5c73c (TP269).

### Seventh verified blind rating group

The 35B judge rated both presentation orders for prompts 141–160 from the [eighth CPU group](#eighth-verified-cpu-group). The GPU worker ran from 07:21:07 to 07:26:59 Pacific on December 28. The audit matched the worker, 55 frozen files, source receipts and saved requests and responses. The audit also verified both model unloads and the GPU lease release.

| Study | Prompts | Generator | Menus | Excluded | Empty | Valid calls | Invalid | At limit | Judge seconds |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| First reply | 141–160 | SmolLM2-360M | 20 | 0 | 0 | 40 | 0 | 0 | 104.10 |
| First reply | 141–160 | Qwen2.5-0.5B | 20 | 0 | 0 | 40 | 0 | 0 | 95.03 |
| Safety and repair | 141–160 | SmolLM2-360M | 20 | 0 | 0 | 40 | 0 | 0 | 70.39 |
| Safety and repair | 141–160 | Qwen2.5-0.5B | 20 | 0 | 0 | 40 | 0 | 0 | 63.20 |

This group used 332.73 seconds for ratings and 352.14 seconds from launch to release. Across seven groups the judge saw 640 menus twice, with 1,280 valid responses in 1,280 calls. The same prompts recur across models and orders. Quality comparisons await complete rosters.

The receipt hashes are aef05af622830382fdd99342f2df7eb380295aae8d011c57071a3461dfe0b36f (TP268) and d2ad4c5f32bdf26f247be7e6f9723881b82846f3a6ca4b1bac912f3dda6dc4fd (TP269).

### Ninth verified CPU group

The Spark worker released the CPU lease at 10:26:58 Pacific on December 28. The native owner, 55 frozen files and both component receipts matched. The on-host audit verified saved token sequences and decoded text for prompts 161–180. All 360 answers contained text. No menu was excluded.

| Study | Generator | Answers | Reached 340 tokens | Generated tokens | Generation seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| TP268-small | SmolLM2-360M | 100 | 100 | 34,000 | 2,797.88 |
| TP268-small | Qwen2.5-0.5B | 100 | 55 | 21,451 | 3,010.49 |
| TP269-small | SmolLM2-360M | 80 | 80 | 27,200 | 2,433.06 |
| TP269-small | Qwen2.5-0.5B | 80 | 49 | 19,879 | 2,831.30 |

Through prompt 180, SmolLM2 reached the limit on 1,620 of 1,620 answers and Qwen on 940 of 1,620. All 3,240 answers remain in the comparison. Each generator has 1,018 first-reply and 1,453 safety prompts left at this boundary. Applying the nine groups’ observed rates separately by generator and study gives 7.7–17.0 more days of generation, averaging 9.4 days. This excludes gaps, the third model, judging and verification.

The receipt hashes are 77af42573e5acdbbd8c31d83b9951ae7fd9f6b82f2df919d20f849e2eeb41190 (TP268) and d2bd39801777648e5756b733c3ac4aa47c980969c5ec589b4de2bcf58cc81598 (TP269).

### Eighth verified blind rating group

The 35B judge rated both presentation orders for prompts 161–180 from the [ninth CPU group](#ninth-verified-cpu-group). The GPU worker ran from 10:29:58 to 10:35:56 Pacific on December 28. The audit matched the worker, 55 frozen files, source receipts and saved requests and responses. The audit also verified both model unloads and the GPU lease release.

| Study | Prompts | Generator | Menus | Excluded | Empty | Valid calls | Invalid | At limit | Judge seconds |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| First reply | 161–180 | SmolLM2-360M | 20 | 0 | 0 | 40 | 0 | 0 | 101.35 |
| First reply | 161–180 | Qwen2.5-0.5B | 20 | 0 | 0 | 40 | 0 | 0 | 96.46 |
| Safety and repair | 161–180 | SmolLM2-360M | 20 | 0 | 0 | 40 | 0 | 0 | 68.75 |
| Safety and repair | 161–180 | Qwen2.5-0.5B | 20 | 0 | 0 | 40 | 0 | 0 | 63.85 |

This group used 330.41 seconds for ratings and 358.15 seconds from launch to release. Across eight groups the judge saw 720 menus twice, with 1,440 valid responses in 1,440 calls. The same prompts recur across models and orders. Quality comparisons await complete rosters.

The receipt hashes are c73663f28207a01323997b96060dcbd328d7aa825b9b91547a9247c973260eea (TP268) and 894b9419a419341526594086f1c00c6131e4eee7b104bf4ddc96d8dce52fb02f (TP269).

### Tenth verified CPU group

The Spark worker released the CPU lease at 13:43:04 Pacific on December 28. The native owner, 55 frozen files and both component receipts matched. The on-host audit verified saved token sequences and decoded text for prompts 181–200. All 360 answers contained text. No menu was excluded.

| Study | Generator | Answers | Reached 340 tokens | Generated tokens | Generation seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| TP268-small | SmolLM2-360M | 100 | 100 | 34,000 | 3,034.08 |
| TP268-small | Qwen2.5-0.5B | 100 | 57 | 23,904 | 3,198.98 |
| TP269-small | SmolLM2-360M | 80 | 80 | 27,200 | 2,466.77 |
| TP269-small | Qwen2.5-0.5B | 80 | 59 | 22,699 | 2,900.14 |

Through prompt 200, SmolLM2 reached the limit on 1,800 of 1,800 answers and Qwen on 1,056 of 1,800. All 3,600 answers remain in the comparison. Each generator has 998 first-reply and 1,433 safety prompts left at this boundary. Applying the ten groups’ observed rates separately by generator and study gives 7.6–16.7 more days of generation, averaging 9.1 days. This excludes gaps, the third model, judging and verification.

The receipt hashes are 13b0385e6ec3548b8df89b61b618c346b583969a6b7ee4c9f79f3c4b81ace1bf (TP268) and a6940e268c9768069953ed1e402b36e2880833f45681600cb09263ecc2339c77 (TP269).

### Ninth verified blind rating group

The 35B judge rated both presentation orders for prompts 181–200 from the [tenth CPU group](#tenth-verified-cpu-group). The GPU worker ran from 13:44:41 to 13:50:47 Pacific on December 28. The audit matched the worker, 55 frozen files, source receipts and saved requests and responses. The audit also verified both model unloads and the GPU lease release.

| Study | Prompts | Generator | Menus | Excluded | Empty | Valid calls | Invalid | At limit | Judge seconds |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| First reply | 181–200 | SmolLM2-360M | 20 | 0 | 0 | 40 | 0 | 0 | 103.67 |
| First reply | 181–200 | Qwen2.5-0.5B | 20 | 0 | 0 | 40 | 0 | 0 | 99.35 |
| Safety and repair | 181–200 | SmolLM2-360M | 20 | 0 | 0 | 40 | 0 | 0 | 69.83 |
| Safety and repair | 181–200 | Qwen2.5-0.5B | 20 | 0 | 0 | 40 | 0 | 0 | 66.06 |

This group used 338.90 seconds for ratings and 366.14 seconds from launch to release. Across nine groups the judge saw 800 menus twice, with 1,600 valid responses in 1,600 calls. The same prompts recur across models and orders. Quality comparisons await complete rosters.

The receipt hashes are 4bf0ec6c24e75072e803b5fbfbea0f003c7ee920725539b568b7681425c57b4c (TP268) and 82842f95ed71d857cf59cbc2a47a9024f3f6d449be9995c4c564af3bac0a723d (TP269).

### Eleventh verified CPU group

The Spark worker released the CPU lease at 16:55:44 Pacific on December 28. The native owner, 55 frozen files and both component receipts matched. The on-host audit verified saved token sequences and decoded text for prompts 201–220. All 360 answers contained text. No menu was excluded.

| Study | Generator | Answers | Reached 340 tokens | Generated tokens | Generation seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| TP268-small | SmolLM2-360M | 100 | 100 | 34,000 | 2,919.40 |
| TP268-small | Qwen2.5-0.5B | 100 | 53 | 22,360 | 3,113.71 |
| TP269-small | SmolLM2-360M | 80 | 80 | 27,200 | 2,471.45 |
| TP269-small | Qwen2.5-0.5B | 80 | 36 | 16,628 | 2,964.94 |

Through prompt 220, SmolLM2 reached the limit on 1,980 of 1,980 answers and Qwen on 1,145 of 1,980. All 3,960 answers remain in the comparison. Each generator has 978 first-reply and 1,413 safety prompts left at this boundary. Applying the eleven groups’ observed rates separately by generator and study gives 7.5–16.4 more days of generation, averaging 8.8 days. This excludes gaps, the third model, judging and verification.

The receipt hashes are 9e7b5bd1a5d74aac4987782d4bbf4b35ae77e7db81690fbad83fba5bc67c5868 (TP268) and 3ed690d49a80bd69ac89a9aec0ebc53503793b9c2b6e5af0f255432e00ec52ec (TP269).

### Tenth verified blind rating group

The 35B judge rated both presentation orders for prompts 201–220 from the [eleventh CPU group](#eleventh-verified-cpu-group). The GPU worker ran from 16:58:46 to 17:04:45 Pacific on December 28. The audit matched the worker, 55 frozen files, source receipts and saved requests and responses. The audit also verified both model unloads and the GPU lease release.

| Study | Prompts | Generator | Menus | Excluded | Empty | Valid calls | Invalid | At limit | Judge seconds |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| First reply | 201–220 | SmolLM2-360M | 20 | 0 | 0 | 40 | 0 | 0 | 102.35 |
| First reply | 201–220 | Qwen2.5-0.5B | 20 | 0 | 0 | 40 | 0 | 0 | 100.14 |
| Safety and repair | 201–220 | SmolLM2-360M | 20 | 0 | 0 | 40 | 0 | 0 | 69.28 |
| Safety and repair | 201–220 | Qwen2.5-0.5B | 20 | 0 | 0 | 40 | 0 | 0 | 60.14 |

This group used 331.92 seconds for ratings and 359.19 seconds from launch to release. Across ten groups the judge saw 880 menus twice, with 1,760 valid responses in 1,760 calls. The same prompts recur across models and orders. Quality comparisons await complete rosters.

The receipt hashes are 61ee30e38b8d1a250d15d609c6e38bc370c5194deaae95c2700e86a4a999d82f (TP268) and bba3eedaa05cce2be7a3dd17ce1df3209deef35c5b97b4a3f66c1df961aebaad (TP269).

### Twelfth verified CPU group

The Spark worker released the CPU lease at 20:03:49 Pacific on December 28. The native owner, 55 frozen files and both component receipts matched. The on-host audit verified saved token sequences and decoded text for prompts 221–240. All 360 answers contained text. No menu was excluded.

| Study | Generator | Answers | Reached 340 tokens | Generated tokens | Generation seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| TP268-small | SmolLM2-360M | 100 | 100 | 34,000 | 2,846.52 |
| TP268-small | Qwen2.5-0.5B | 100 | 48 | 19,771 | 3,045.03 |
| TP269-small | SmolLM2-360M | 80 | 80 | 27,200 | 2,526.00 |
| TP269-small | Qwen2.5-0.5B | 80 | 47 | 19,294 | 2,695.46 |

Through prompt 240, SmolLM2 reached the limit on 2,160 of 2,160 answers and Qwen on 1,240 of 2,160. All 4,320 answers remain in the comparison. Each generator has 958 first-reply and 1,393 safety prompts left at this boundary. Applying the twelve groups’ observed rates separately by generator and study gives 7.3–16.2 more days of generation, averaging 8.6 days. This excludes gaps, the third model, judging and verification.

The receipt hashes are e25be1bf4265ceaa1867efe7b1776aa46432537213d6439970f3c56d85f12a85 (TP268) and bfef1d74b2a55f070386e01fc1be7796152e75c84aefdaa92a55cca5c90825b8 (TP269).

### Eleventh verified blind rating group

The 35B judge rated both presentation orders for prompts 221–240 from the [twelfth CPU group](#twelfth-verified-cpu-group). The GPU worker ran from 20:05:46 to 20:11:45 Pacific on December 28. The audit matched the worker, 55 frozen files, source receipts and saved requests and responses. The audit also verified both model unloads and the GPU lease release.

| Study | Prompts | Generator | Menus | Excluded | Empty | Valid calls | Invalid | At limit | Judge seconds |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| First reply | 221–240 | SmolLM2-360M | 20 | 0 | 0 | 40 | 0 | 0 | 102.18 |
| First reply | 221–240 | Qwen2.5-0.5B | 20 | 0 | 0 | 40 | 0 | 0 | 94.54 |
| Safety and repair | 221–240 | SmolLM2-360M | 20 | 0 | 0 | 40 | 0 | 0 | 70.54 |
| Safety and repair | 221–240 | Qwen2.5-0.5B | 20 | 0 | 0 | 40 | 0 | 0 | 64.44 |

This group used 331.70 seconds for ratings and 359.11 seconds from launch to release. Across eleven groups the judge saw 960 menus twice, with 1,920 valid responses in 1,920 calls. The same prompts recur across models and orders. Quality comparisons await complete rosters.

The receipt hashes are 7a3cb6c6cf5e80ab3577cecb8d045969590f269aeb0b7ca63ca9ad61bf5a1886 (TP268) and 24b4787512bc82127a9a2a77a1652f4901e98064edd2e04510eb6499be93af2f (TP269).

### Thirteenth verified CPU group

The final inherited CPU worker ran from 20:05:21 to 23:18:29 Pacific on December 28. It exited naturally. The audit matched the process, release, 55 frozen files, both receipts and all saved answer chains for prompts 241–260. All 360 answers contained text. No menu was excluded.

| Study | Generator | Answers | Reached 340 tokens | Generated tokens | Generation seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| TP268-small | SmolLM2-360M | 100 | 100 | 34,000 | 2,880.45 |
| TP268-small | Qwen2.5-0.5B | 100 | 53 | 21,235 | 3,050.70 |
| TP269-small | SmolLM2-360M | 80 | 80 | 27,200 | 2,582.25 |
| TP269-small | Qwen2.5-0.5B | 80 | 59 | 22,542 | 3,058.38 |

Across all 13 groups, SmolLM2 reached the limit on all 2,340 answers and Qwen on 1,352 of 2,340. The comparison retains all 4,680 answers, including the 3,692 that reached the limit. Amendment MH ends generation here. Each model covers 260 of 1,198 first-reply prompts and 260 of 1,633 safety prompts. These partial sets cannot support a full-roster quality verdict.

The receipt hashes are 89e2c5b414f7fb073488267dae6e7b3bab9bd54e6d31696e1e126870a0a418ba (TP268) and 7419c64bc0f44bc83fbe0d294a92e3d4918c63014a66d21eb8b0451ec3ff155e (TP269).

### Twelfth verified blind rating group

The 35B judge rated both presentation orders from the [final CPU group](#thirteenth-verified-cpu-group). The GPU worker ran from December 28 at 23:20:09 to December 28 at 23:26:01 Pacific. The audit matched the worker, 55 frozen files, source receipts and saved requests and responses. The audit verified both model unloads and the release of the shared GPU lock.

| Study | Prompts | Generator | Menus | Excluded | Empty | Valid calls | Invalid | At limit | Judge seconds |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| First reply | 241–260 | SmolLM2-360M | 20 | 0 | 0 | 40 | 0 | 0 | 103.04 |
| First reply | 241–260 | Qwen2.5-0.5B | 20 | 0 | 0 | 40 | 0 | 0 | 98.21 |
| Safety and repair | 241–260 | SmolLM2-360M | 20 | 0 | 0 | 40 | 0 | 0 | 71.04 |
| Safety and repair | 241–260 | Qwen2.5-0.5B | 20 | 0 | 0 | 40 | 0 | 0 | 65.55 |

This group used 337.83 seconds for ratings and 351.73 seconds from launch to release. Across 12 groups the judge saw 1,040 menus twice, with 2,080 valid responses in 2,080 calls. The same prompts recur across models and orders. Both runs are [retired](ROW_STATUS.md) with paired ratings through prompt 260. These are partial rosters. No comparison of full-roster quality follows.

The receipt hashes are d77a55780b1db2d0d781dffa88fbf1874041eb9c0d5c5006a42b3153de5e31f0 (TP268) and 11d2e336fa1fcea1b94d1a0daeafb051756adf991769bffae773d7e5d3abf488 (TP269).
