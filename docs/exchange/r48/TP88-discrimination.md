# TP88-discrimination · Can mapped tags distinguish reader B’s need within an assigned feeling word?

**1. Question and prediction.** Can mapped tags distinguish reader B’s need within an assigned feeling word? The analyst predicted that Belonging, Respect and Body each lead their own row above the rotated band.

**2. Source and size.** Class P. EmpatheticDialogues (CC BY-NC 4.0) and Crowd-enVENT (CC BY 4.0). The registered source rosters contain 24,850 chat situations and 6,600 recalled events. Eligibility requires 200 named reports per source.

**3. Registered quantities.**

| Source | Need | Named | Eligible | Within-word pairs | Highest groups | Predicted group leads above band |
| --- | --- | --- | --- | --- | --- | --- |
| ed | belonging | 3764 | True | 2117854 | belonging | True |
| ed | body | 7520 | True | 3260897 | body | True |
| ed | competence | 3440 | True | 1903387 | competence | unavailable |
| ed | meaning | 1328 | True | 887608 | competence | unavailable |
| ed | money | 2764 | True | 1864260 | meaning | unavailable |
| ed | respect | 2266 | True | 1410023 | respect | True |
| ed | romance | 1368 | True | 959923 | belonging | unavailable |
| envent | belonging | 970 | True | 407740 | belonging | True |
| envent | body | 1920 | True | 595466 | body | True |
| envent | competence | 1039 | True | 427864 | competence | unavailable |
| envent | meaning | 248 | True | 122450 | competence | unavailable |
| envent | money | 484 | True | 229887 | meaning | unavailable |
| envent | respect | 814 | True | 329693 | respect | True |
| envent | romance | 577 | True | 264699 | belonging | unavailable |

| Source | Need | Score | AUC | Rotated band | Above band |
| --- | --- | --- | --- | --- | --- |
| ed | belonging | belonging | 0.8288253 | [0.3659372, 0.6332835] | True |
| ed | belonging | body | 0.431365 | [0.3677404, 0.6325596] | False |
| ed | belonging | competence | 0.4752877 | [0.3750898, 0.6365612] | False |
| ed | belonging | meaning | 0.3577126 | [0.3625829, 0.6269547] | False |
| ed | belonging | respect | 0.4176246 | [0.3690834, 0.6289947] | False |
| ed | body | belonging | 0.4034821 | [0.3913787, 0.6022962] | False |
| ed | body | body | 0.7988797 | [0.3934958, 0.6119822] | True |
| ed | body | competence | 0.3691562 | [0.3963146, 0.6127354] | False |
| ed | body | meaning | 0.4681621 | [0.3965736, 0.6074321] | False |
| ed | body | respect | 0.3646934 | [0.3965959, 0.6115601] | False |
| ed | competence | belonging | 0.4376385 | [0.3742701, 0.6165381] | False |
| ed | competence | body | 0.3815454 | [0.3725763, 0.6251888] | False |
| ed | competence | competence | 0.7089071 | [0.3780266, 0.6226596] | True |
| ed | competence | meaning | 0.5681737 | [0.3783242, 0.6201686] | False |
| ed | competence | respect | 0.6651629 | [0.3810664, 0.6159977] | True |
| ed | meaning | belonging | 0.4785029 | [0.3950459, 0.6152959] | False |
| ed | meaning | body | 0.4278893 | [0.3859628, 0.6012658] | False |
| ed | meaning | competence | 0.6153099 | [0.3862068, 0.6062767] | True |
| ed | meaning | meaning | 0.5123805 | [0.3876825, 0.6024025] | False |
| ed | meaning | respect | 0.5056376 | [0.3939343, 0.6085992] | False |
| ed | money | belonging | 0.2290593 | [0.3234478, 0.6788538] | False |
| ed | money | body | 0.4054955 | [0.3199035, 0.6695902] | False |
| ed | money | competence | 0.4931576 | [0.3257449, 0.6631233] | False |
| ed | money | meaning | 0.7732317 | [0.3251033, 0.6862668] | True |
| ed | money | respect | 0.5418429 | [0.3207488, 0.6665502] | False |
| ed | money | savings | 0.9103542 | [0.3273825, 0.6755956] | True |
| ed | respect | belonging | 0.6007285 | [0.3918841, 0.6096117] | False |
| ed | respect | body | 0.3432802 | [0.3972852, 0.6056229] | False |
| ed | respect | competence | 0.4797716 | [0.3884862, 0.6097892] | False |
| ed | respect | meaning | 0.5023039 | [0.396186, 0.6125466] | False |
| ed | respect | respect | 0.7282917 | [0.3953756, 0.6066317] | True |
| ed | romance | belonging | 0.6350624 | [0.3085886, 0.69522] | False |
| ed | romance | body | 0.4040439 | [0.3121596, 0.7018446] | False |
| ed | romance | competence | 0.3556139 | [0.2948236, 0.6795788] | False |
| ed | romance | meaning | 0.3638917 | [0.2877773, 0.7019536] | False |
| ed | romance | respect | 0.3798867 | [0.3035211, 0.6892199] | False |
| ed | romance | romance | 0.939292 | [0.3146825, 0.6940083] | True |
| envent | belonging | belonging | 0.8144357 | [0.3634952, 0.6363547] | True |
| envent | belonging | body | 0.4930912 | [0.3664997, 0.6364734] | False |
| envent | belonging | competence | 0.4439496 | [0.3618848, 0.6431191] | False |
| envent | belonging | meaning | 0.4194241 | [0.3596596, 0.6344592] | False |
| envent | belonging | respect | 0.3794134 | [0.3642929, 0.6366101] | False |
| envent | body | belonging | 0.3975038 | [0.3754343, 0.6135845] | False |
| envent | body | body | 0.7965493 | [0.3786174, 0.6194344] | True |
| envent | body | competence | 0.3754757 | [0.3782571, 0.6381778] | False |
| envent | body | meaning | 0.4345135 | [0.3830293, 0.6187911] | False |
| envent | body | respect | 0.3564687 | [0.3794018, 0.6316636] | False |
| envent | competence | belonging | 0.37299 | [0.3577547, 0.6346633] | False |
| envent | competence | body | 0.3480452 | [0.3471767, 0.6436246] | False |
| envent | competence | competence | 0.726364 | [0.3482312, 0.6476302] | True |
| envent | competence | meaning | 0.5867542 | [0.3614797, 0.6364927] | False |
| envent | competence | respect | 0.7192028 | [0.3597309, 0.6340637] | True |
| envent | meaning | belonging | 0.5247121 | [0.368745, 0.638286] | False |
| envent | meaning | body | 0.4301919 | [0.3655851, 0.6231984] | False |
| envent | meaning | competence | 0.5930911 | [0.3704406, 0.623508] | False |
| envent | meaning | meaning | 0.481274 | [0.3649804, 0.6323426] | False |
| envent | meaning | respect | 0.4355655 | [0.3676158, 0.6320347] | False |
| envent | money | belonging | 0.2214653 | [0.3035876, 0.6917357] | False |
| envent | money | body | 0.38311 | [0.3027272, 0.6829324] | False |
| envent | money | competence | 0.5167234 | [0.3127968, 0.6782537] | False |
| envent | money | meaning | 0.822926 | [0.3114325, 0.6959113] | True |
| envent | money | respect | 0.5629592 | [0.2971722, 0.6821432] | False |
| envent | money | savings | 0.9364383 | [0.3097551, 0.6929212] | True |
| envent | respect | belonging | 0.5727146 | [0.3785387, 0.6191518] | False |
| envent | respect | body | 0.3333677 | [0.3797892, 0.6207604] | False |
| envent | respect | competence | 0.4510833 | [0.3728547, 0.6221442] | False |
| envent | respect | meaning | 0.5250339 | [0.3795966, 0.6206055] | False |
| envent | respect | respect | 0.7359271 | [0.3745688, 0.6223152] | True |
| envent | romance | belonging | 0.5709126 | [0.301355, 0.7114863] | False |
| envent | romance | body | 0.4509235 | [0.2992684, 0.7061035] | False |
| envent | romance | competence | 0.3989928 | [0.2916555, 0.6985083] | False |
| envent | romance | meaning | 0.3976026 | [0.2893998, 0.6992335] | False |
| envent | romance | respect | 0.3654906 | [0.29674, 0.6961963] | False |
| envent | romance | romance | 0.9334036 | [0.3079023, 0.6983644] | True |

**4. Verdict.** **usable.** Eligibility and interpretation follow the complete B/W need comparison.

**5. Limit.**

Limit: The yardstick is one reader’s judgment of a short text. Writer need ratings were unavailable.

**6. Withholding and release.** Only aggregate counts and comparisons are released. No report text or individual judgment is reproduced.

**7. Tables and code.** [readers-tp88-discrimination-2026-11.json](../../../engine/validation/readers-tp88-discrimination-2026-11.json) · [TP88-discrimination.md](../../../docs/exchange/result-sheets/TP88-discrimination.md) · [day_need_discrimination.py](../../../scripts/day_need_discrimination.py) · [day_need_discrimination_check.py](../../../scripts/day_need_discrimination_check.py) · [Report builder](../../../scripts/r48_reports.py)
