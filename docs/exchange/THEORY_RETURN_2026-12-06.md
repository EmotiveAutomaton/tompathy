# ToMpathy two-day return · Round 40

## Block 1 · Thursday, December 3

Both GPUs are in Gear 2. At 20:11 Pacific Spark reader B had saved 941 of 8,799 timing answers and workstation reader W had saved 801. Their exact native workers held the GPU leases. The first CPU queues had exited. The owner delivered the packet directly.

The central lock moved to **Monday, December 7 at 08:00 Pacific**, Unix 1796659200. Commit `f5fe1e04c4e38234bd4dce836dbcfd816a59b43f` registered the packet in this session. Block 1 armed at **20:06:19 Pacific**. The existing single desktop heartbeat was updated for 02:06, 08:06, 14:06 and 20:06 Pacific. Its next scheduled check is Friday at 02:06. The scheduler confirms registration. A queue-completion wake has no verified delivery mechanism on this host. At the 02:06 check, retime the same heartbeat for the separate Friday 03:00 Round 39 close, due by 04:00, then restore the six-hour cadence. Round 40 reaches hour 48 on Saturday at 20:06:19. [Arm and queue hashes](r40/block-01/armed.json)

**All fourteen supplied operator selftests passed independently on both machines.** The following entries name every tested operator. The receipt gives the hash, duration and outcome on each host. [Selftest receipts](r40/block-01/selftests.json)

| Operators | Workstation | Spark |
| --- | --- | --- |
| carry_forms, cell_contrast, cotravel, diary_forms | All passed | All passed |
| factored, friends, keys_carry, overnight, own_cross | All passed | All passed |
| person_slopes, sign_match, taught, topics, two_items | All passed | All passed |

The leg module is `scripts/w39_leg40.py`. Its `CARDS` and `JOBS` bind the packet identifiers. A queue slice carries an argument vector, frozen script hash, inputs and expected receipt. The CPU dispatcher’s `card40` kind calls this module. It inserts `WEEK/bundle40/ops` first and `WEEK/bundle/ops` second, and rejects an already-loaded operator from the older directory. The GPU dispatcher routes this leg’s job IDs through `w39_leg40_gpu` inside its existing lease and thermal guards. Both machines verified the same 88 bundle files. The TP114(a) worker invoked the supplied script by absolute path. [Leg module](../../scripts/w39_leg40.py) · [Queue builder](../../scripts/w39_leg40_block.py)

### Results filed

- **TP114(a).** The supplied script reproduced all 65 reference rows. Several needs won for PLAY, LUST, CARE, RAGE, DISGUST and PRIDE. Four channels were undecided. None qualified for a single key. The 30 later agreed-mark and tag-direction story cells preserved those calls. Reader judgments provide both need and timing. [All 95 cells, intervals and source hashes](r40/block-01/results/TP114-a.json)
- **TP115.** All 57 ADD controls matched their original TP100 or TP110 skill to four decimal places and reproduced the fit and evaluation counts. The factored rule met its margin in 8/27 event cells and 13/30 story cells. It met on both sources for B on CARE and RAGE, W on RAGE and SEEKING, and the agreed marks on SEEKING. A free table beat the factored table on stories for B on FEAR, PLAY and SADNESS, for W on CARE, FEAR, LUST and PRIDE, and for agreed marks on CARE and FEAR. Two timing values cannot establish a slope. Both linked tables include the registered intervals and margins. [Events](r48/R40-TP115-events.md) · [Stories](r48/R40-TP115-stories.md)
- **TP116 primary.** On chat, B matched **19/19** signs and W **17/19**. The upper ends of their within-valence shuffle bands were .895 and .789, with shuffle p = .005 and .008. Both readers cleared both registered shuffle comparisons, so the prespecified sketch is kept on chat. CARE had negative contrasts on 2/7 and 3/7 needs respectively. The event and agreed-mark results are descriptive. Reader W’s separate blind guess follows G29. [Six fits, both bands and no-need counts](r48/R40-TP116.md)
- **Q60 and Q57.** The frozen encoder scored 2,738 words occurring in at least 20 documents. Fifty per channel were selected, and all 28 batch hashes matched. For 138,833 openings of 852 writers, including the 388 stricter-roster writers, Q57 reused the earlier Q20 base vectors, nine channels and nineteen tags. Applying the saved PRIDE head completed the tenth channel. All 4,124 batches verified. The first filler segment has 74,259 valid openings. These are measurements of coverage. [Word controls](r48/R40-Q60.md) · [Opening coverage](r48/R40-Q57.md)
- **Earlier fillers.** Q24b finished at 17:36:37 Pacific. Its native identities and original releases were verified. The 131,703 continuation rows had 131,696 valid answers, seven invalid. Each ordinal, response and final ledger hash matched. G25 and G26 had already completed. All three finished before this arm. The gap to the new arm was about 2 h 30 min on Spark and 9 h 04 min on the workstation from G26’s 11:02 finish. [Q24b record](r48/R39-Q24b.md)

### Every registered card at the first filing

| Card | State | Evidence or next dependency and owner |
| --- | --- | --- |
| TP114 | Running | Part (a) landed. Spark CPU block 2 runs the two word-exclusion transfers after Q60. |
| TP115 | Landed | Both sources, both readers and agreed marks filed. |
| TP116 | Running | Registered primary and descriptive fits landed. Workstation G36 is queued for the uncounted blind comparison. |
| TP117 | Runnable | Engine topic fitting on the staged Worry Waves vectors, then CoSoWELL. |
| TP118 | Runnable | Engine topic-to-need tests use existing marks and ratings in Worry Waves and need-support writing. |
| TP119 | Runnable | Engine residual comparisons use the trained Belonging direction and the 200 rotated directions. |
| TP120 | Runnable | Q57 completed. Engine owns the first writer-level table and its calibrated recovery thresholds. Filler coverage supplies only an optional second table. |
| TP121 | Runnable | Engine owns the held-out Competence head and its TP107b control. |
| TP122 | Runnable | Engine owns the writer splits and independent confirmation of the selected PLAY rating. |
| TP123 | Blocked | Spark Q53 and workstation G29 supply paired timing for part (i). The data thread owns the separately requested retellings for part (ii). |
| TP124 | Blocked | Engine needs the Q54/G30 pilot pair to decide the close-hurting agreement gate. |
| TP125 | Runnable | Engine owns the caring, sadness and admiration contrast on the saved forum labels. |
| TP126 | Runnable | Engine must first bind readable talk texts or saved vectors to the TP108a order for Q61. |
| TP127 | Blocked | Data thread owns Change My View staging and earlier award history. No new staging marker at intake. |
| TP128 | Runnable in part | Engine owns independent carried units. The individual dependencies in section 5 keep their original owners. |
| TP129 | Runnable for binding | Engine checks partner ratings in the held negotiation copy before Q62 or a descriptive result. Data thread owns a replacement if absent. |
| TP130 | Blocked | Clock. Engine files the closing table at the first wake at or after hour 48. |
| TP131 | Runnable in part | Engine applies only variants with matching landed parent rows. |
| TP132 | Runnable in part | Engine applies the registered 200 criterion shuffles to eligible met verdicts. |
| TP133 | Blocked | Engine needs the TP118 topic profiles before filing the descriptive atlas. |
| TP134 | Runnable | Engine can exchange fit and evaluation sources after the landed TP115/TP116 primary fits. |

The short timing passes precede the close-hurting pilots. G36 sits between them on the workstation. Q58, G33 and G35 are fillers. The original private data and individual predictions stay on their authorized machines. The first work at the next wake is to file newly completed rows, apply the agreement gates, and arm the next eligible slice. [Spark queue](r40/block-01/spark_gpu.json) · [Workstation queue](r40/block-01/workstation_gpu.json)
