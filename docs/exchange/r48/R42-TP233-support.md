# R42-TP233-support · Did writers with more training transitions benefit from a personal forecast?

**1. Question and prediction.** Did writers with more training transitions benefit from a personal forecast? Compare the same next-post predictions by number of earlier training pairs. Count matching writer and starting-state observations.

**2. Source and size.** Class P. Blog Authorship Corpus, Schler et al. (2006). Previously scored Q85 marks and calendar, held locally. 39,080 pairs on 4,139 additional writers. The dependent union has 45,304 pairs on 4,697 writers. Ties and missing marks break chains. Elapsed 6.209 seconds.

**3. Registered quantities.**

| panel | training pairs per writer | test pairs | writers | seen state pairs | additive loss | personal loss | writer gain | lo | hi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| additional writers | none | 34581 | 3523 | 0 | 0.6883054 | 0.6883054 | 0 | 0 | 0 |
| additional writers | 1 to 9 | 2430 | 342 | 2003 | 0.6872096 | 0.6876691 | -0.0003687397 | -0.0009596927 | 0.0002058745 |
| additional writers | 10 or more | 2069 | 274 | 2064 | 0.6914898 | 0.691616 | 0.0001413825 | -0.00118789 | 0.001362717 |
| dependent union | none | 36141 | 3705 | 0 | 0.6885864 | 0.6885864 | 0 | 0 | 0 |
| dependent union | 1 to 9 | 3206 | 412 | 2676 | 0.6906775 | 0.6914571 | -0.0004039312 | -0.000960841 | 0.0001238419 |
| dependent union | 10 or more | 5957 | 580 | 5952 | 0.6887011 | 0.6890942 | -0.0002609525 | -0.001060657 | 0.0004784541 |

**4. Verdict.** **Description.** Seen state pairs count test cases with at least one matching training transition. Positive gain favors the personal forecast in nats. Intervals use 2,000 writer draws.

**5. Limit.** Groups with fewer than 11 writers have counts only. Writers with different history sizes may differ for other reasons. These are reader marks. No ledger row. Earlier exposures and missing evidence remain in force.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP233-support.json](../../../docs/exchange/r42/dec19c/block-215/results/TP233-support.json) · [TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md](../../../TOMPATHY_0.3_ENGINE_CAMPAIGN_PACKET_2026-12-19.md) · [w39_dec19c_support.py](../../../scripts/w39_dec19c_support.py) · [spark_cpu-plan.json](../../../docs/exchange/r42/dec19c/block-215/spark_cpu-plan.json) · [REGISTRATION.md](../../../docs/exchange/r42/dec19c/REGISTRATION.md) · [SUPPORT.md](../../../docs/exchange/r42/dec19c/SUPPORT.md) · [Report builder](../../../scripts/r48_reports.py)
