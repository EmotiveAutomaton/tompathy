# R39-handoff-G26 · Did G26 acquire the workstation GPU after G25 released it?

**1. Question and prediction.** Did G26 acquire the workstation GPU after G25 released it? Require exact predecessor exit and lock release before the successor starts.

**2. Source and size.** Class P. Workstation dispatch and GPU receipts. One predecessor and one successor.

**3. Registered quantities.**

G25 ended at 2026-12-03T15:39:15.816513+00:00. G26’s native worker started at 2026-12-03T15:39:20.226365+00:00. At review it had saved 10,241 of 32,818 answers (10,239 valid).

**4. Verdict.** **verified.** The original G25 worker exited and the registered G26 worker acquired the GPU.

**5. Limit.**

Limit: This records the handoff. G26 coverage is partial at this check.

**6. Withholding and release.** Only aggregate tables are released. Text, responses and participant identifiers remain private.

**7. Tables and code.** [morning-review.json](../../../docs/exchange/r39/block-11/morning-review.json) · [w39_gpu_handoff.py](../../../scripts/w39_gpu_handoff.py) · [Report builder](../../../scripts/r48_reports.py)
