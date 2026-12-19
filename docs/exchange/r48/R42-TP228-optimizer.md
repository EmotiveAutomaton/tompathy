# R42-TP228-optimizer · Can the learned policy attain the exact two-choice reward optimum?

**1. Question and prediction.** Can the learned policy attain the exact two-choice reward optimum? Compare utility at each fixed penalty against the reference-weighted exponential solution.

**2. Source and size.** Class P. LMArena Arena Human Preference 55K, Apache 2.0. Two previously studied conversation panels. 13,784 transport decisions, three temperatures, eight PPO seeds and a uniform two-answer reference. Elapsed 20.391 seconds.

**3. Registered quantities.**

| tau | policy | seed | KL | entropy | utility | vote match | gap |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0.05 | exact | -1 | 0.5910325 | 0.1021147 | 0.3490745 | 0.6718064 | 0 |
| 0.05 | DPO 0.05 | -1 | 0.6087687 | 0.08437845 | 0.348987 | 0.6723567 | unavailable |
| 0.05 | DPO 0.1 | -1 | 0.5417675 | 0.1513797 | 0.3483459 | 0.6695148 | unavailable |
| 0.05 | DPO 0.25 | -1 | 0.4026607 | 0.2904865 | 0.3363792 | 0.656973 | unavailable |
| 0.05 | PPO | 0 | 0.3788164 | 0.3143308 | 0.3324581 | 0.6539294 | 0.01661639 |
| 0.05 | PPO | 1 | 0.3807446 | 0.3124026 | 0.3327994 | 0.6541858 | 0.01627513 |
| 0.05 | PPO | 2 | 0.3798183 | 0.3133289 | 0.332636 | 0.6540628 | 0.01643853 |
| 0.05 | PPO | 3 | 0.3795071 | 0.31364 | 0.3325809 | 0.6540214 | 0.01649364 |
| 0.05 | PPO | 4 | 0.3795392 | 0.3136079 | 0.3325865 | 0.6540257 | 0.01648794 |
| 0.05 | PPO | 5 | 0.3785429 | 0.3146043 | 0.3324094 | 0.6538929 | 0.01666514 |
| 0.05 | PPO | 6 | 0.379013 | 0.3141341 | 0.3324931 | 0.6539556 | 0.01658138 |
| 0.05 | PPO | 7 | 0.3796193 | 0.3135278 | 0.3326007 | 0.6540364 | 0.01647375 |
| 0.1 | exact | -1 | 0.5141781 | 0.1789691 | 0.3215316 | 0.6677327 | 0 |
| 0.1 | DPO 0.05 | -1 | 0.6087687 | 0.08437845 | 0.3185486 | 0.6723567 | unavailable |
| 0.1 | DPO 0.1 | -1 | 0.5417675 | 0.1513797 | 0.3212576 | 0.6695148 | unavailable |
| 0.1 | DPO 0.25 | -1 | 0.4026607 | 0.2904865 | 0.3162461 | 0.656973 | unavailable |
| 0.1 | PPO | 0 | 0.3709752 | 0.3221719 | 0.3124763 | 0.6528679 | 0.009055337 |
| 0.1 | PPO | 1 | 0.3726197 | 0.3205275 | 0.3127007 | 0.6530931 | 0.008830918 |
| 0.1 | PPO | 2 | 0.3717665 | 0.3213807 | 0.3125847 | 0.6529764 | 0.008946954 |
| 0.1 | PPO | 3 | 0.3720395 | 0.3211077 | 0.3126219 | 0.6530138 | 0.008909726 |
| 0.1 | PPO | 4 | 0.3719525 | 0.3211947 | 0.31261 | 0.6530019 | 0.008921576 |
| 0.1 | PPO | 5 | 0.3708825 | 0.3222647 | 0.3124635 | 0.6528552 | 0.00906809 |
| 0.1 | PPO | 6 | 0.3711965 | 0.3219507 | 0.3125067 | 0.6528983 | 0.00902495 |
| 0.1 | PPO | 7 | 0.3718353 | 0.3213119 | 0.3125941 | 0.6529859 | 0.008937559 |
| 0.25 | exact | -1 | 0.3607809 | 0.3323662 | 0.2568943 | 0.6514417 | 0 |
| 0.25 | DPO 0.05 | -1 | 0.6087687 | 0.08437845 | 0.2272333 | 0.6723567 | unavailable |
| 0.25 | DPO 0.1 | -1 | 0.5417675 | 0.1513797 | 0.2399924 | 0.6695148 | unavailable |
| 0.25 | DPO 0.25 | -1 | 0.4026607 | 0.2904865 | 0.255847 | 0.656973 | unavailable |
| 0.25 | PPO | 0 | 0.3249206 | 0.3682266 | 0.256054 | 0.6459877 | 0.0008403032 |
| 0.25 | PPO | 1 | 0.3268423 | 0.3663049 | 0.2561434 | 0.646298 | 0.0007508716 |
| 0.25 | PPO | 2 | 0.3271455 | 0.3660017 | 0.256157 | 0.6463468 | 0.0007372422 |
| 0.25 | PPO | 3 | 0.333386 | 0.3597612 | 0.256409 | 0.6473388 | 0.0004853313 |
| 0.25 | PPO | 4 | 0.333685 | 0.3594622 | 0.2564197 | 0.6473858 | 0.0004746234 |
| 0.25 | PPO | 5 | 0.3257261 | 0.3674211 | 0.2560921 | 0.646118 | 0.0008021797 |
| 0.25 | PPO | 6 | 0.3261256 | 0.3670215 | 0.2561107 | 0.6461825 | 0.0007836106 |
| 0.25 | PPO | 7 | 0.3330513 | 0.3600959 | 0.2563968 | 0.6472862 | 0.000497468 |

**4. Verdict.** **Description.** PPO fell short of the exact optimum at all three temperatures. Its largest discrepancy is at the lowest temperature.

**5. Limit.** The learned head rescales a fixed vote reward. DPO uses strict preference pairs and has a different objective. Comparison remains diagnostic pending known-world parity. No end-to-end assistant was trained. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP228-optimizer.json](../../../docs/exchange/r42/dec19c/block-172/results/TP228-optimizer.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_policy.py](../../../scripts/w39_dec19c_policy.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-172/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [Report builder](../../../scripts/r48_reports.py)
