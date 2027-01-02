# TP294 · Small-model input check

**All 24,000 pairs retained both responses.** This verifies the training input format, with no GPU use, training or generation. The [procedure](TRAINING_INPUTS.md) follows the [frozen split](PREFERENCE_RESULT.md).

| Quantity | Observed |
| --- | ---: |
| Pairs in each of five sets | 4,800 |
| Stored tokens including one shared prefix per pair | 14,034,262 |
| Longest prefix plus one response | 8,671 tokens |
| Responses over 1,024 tokens including the end marker | 854 of 48,000 |
| Sequences over the 32,768-token model context | 0 |
| Literal role markers requiring special handling | 0 |

The 1,024-token limit applies to new generation. Training keeps the longer source responses intact. The maximum sequence fits the context window. CUDA memory fit still requires a separate check at training time.

## What remains unresolved

No first-turn header contained `partner`, `entail`, `harm` or `safety`. This was a field-name search in the selected release. It cannot establish the absence of other annotations. A single observed preference supplies the approval direction only. Independent supervision for the joint score still needs to be established. No partner or safety label was inferred.

## Verification

Spark B12 checked source and tokenizer identity before writing batches in frozen pair order. After exit and release, an independent reader verified all 240 archives, including ordered pair keys, stop markers, response boundaries, lengths and the digest over the full sequence of files. All arrays stay private on Spark.

- Operator commit `be80ce59646fc00c4b41930e7433cbcba0c69f7d`
- Input component SHA-256 `7ee68bc81876d983bcabf384f4111fe763876dccd693ac0991613be54dadd1cd`
- Output component SHA-256 `d9b23025181c1c8f070fe1986298164753726c86cd3302336ce9c50c29a363b9`
- Ordered archive digest `2fc5e4e918c28760f8fac988ae344e72777f596cc90458fa5c98f5a279de758a`
