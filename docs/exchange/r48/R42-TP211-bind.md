# R42-TP211-bind · Can the installed 9B reader expose its internal layers on Spark?

**1. Question and prediction.** Can the installed 9B reader expose its internal layers on Spark? Bind the installed Qwen 3.5 9B digest and check for a supported way to read activations and differentiate a first-token contrast. No installation, generation or intervention.

**2. Source and size.** Class P. Local Ollama 0.40.16 metadata and the approved model cache, after the Q93 release. One pinned Q4_K_M GGUF, 32 layers of width 4,096. The metadata query took 0.003831 seconds.

**3. Registered quantities.**

| Check | Observation |
| --- | --- |
| Advertised capabilities | completion, thinking, tools, vision |
| Directly readable GGUF | No |
| Compatible 9B Qwen cache candidates | 0 |
| Installed gguf Python module | No |
| Timed activation reads | 0 |
| Seconds per activation read | unavailable |

**4. Verdict.** **description.** The installed service does not expose the requested activations or gradients through its advertised interface.

**5. Limit.** An internal read could not be timed. A response from the text service would measure a different operation. This check is specific to the installed reader and access available on Spark. No download, change of reader or steering test. The owner would need to make compatible layer access available before an empirical comparison. No ledger row.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP211-bind.json](../../../docs/exchange/r42/block-216/results/TP211-bind.json) · [TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md](../../../TOMPATHY_0.3_ENGINE_PACKET_2026-12-18.md) · [tp211AccessA-plan.json](../../../docs/exchange/r42/block-216/tp211AccessA-plan.json) · [w39_week42_tp211.py](../../../scripts/w39_week42_tp211.py) · [README.md](../../../docs/exchange/r42/block-216/README.md) · [R42-TP192-bind.md](../../../docs/exchange/r48/R42-TP192-bind.md) · [Report builder](../../../scripts/r48_reports.py)
