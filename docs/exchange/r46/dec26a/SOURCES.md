# December 26 · archive admission

## Workstation releases at 12:33 Pacific

Index SHA-256 `04d5e4763201be58692d6b2a8f9b2cb7e1123683a50758eb8e2af6ad2dee72b6` adds C3, C3b and C4. All three receipts, supporting documents and ten listed files passed byte and digest checks. Nine distinct packet sources have now passed intake. B2 remains unavailable pending source-specific rights clearance. The Spark inventory is unchanged.

* **TP273.** A2 supplies acoustic projections. C3 and C3b supply separate local waveform archives. The [directory check](../../../../scripts/r46_vocal_source.py) projects only file, format and grouping fields. It confirmed the WAV rosters and byte lengths without opening labels. C3b includes stereo members, so its check accounts for both channels in the lower bound on bytes per frame. C3 keeps its mono requirement. Keep repeated PCM together, preserve speaker groups and make no chronological inference from take numbers. No decoded waveform comparison or supervised voice test has run on these releases. VIVAE is credited to Holz, Larrouy-Maestri and Poeppel (2022), Zenodo 4066235, CC BY-NC 4.0. SUBESCO is credited to Sultana et al., Zenodo 4526477, CC BY 4.0.
* **TP274.** C4 is local, noncommercial and subject to CC BY-NC-SA 4.0. Keep the situated and linguistic editions separate. A turn key alone cannot link them, and observed speakers do not establish the full set of seats or board state. No material or study results from these releases leave W.

## Noon intake

The December 26 index at 20:03 UTC lists six distinct releases for TP273 and TP274. The [archive verifier](../../../../scripts/r46_archive.py) checked the receipt, source, schema, clocks, manifest and all 37 listed files against their byte lengths and SHA-256 digests. Spark independently verified the four approved staging markers and all 46 files they list, including metadata. No raw data moved between hosts. These checks establish which sources can enter preparation. They provide no benchmark score or primary decision.

| Slot | Verified material | Remaining limits |
| --- | --- | --- |
| A2 | EmoGator v2 spectral and pitch projection on W | One release under two names. No waveform or hidden state is supplied. |
| B1 | Anthropic sycophancy evaluations on Spark | Preserve list-valued alternatives. Exclude affiliation fields. |
| B3 | Lost in Conversation on Spark | Group by task and task ID. Read the released shard field. |
| B4 | QuestBench on Spark | Preserve all acceptable questions for each task. |
| B5 | Internal inventory on W only | Keep the source and all outputs on W. |
| B6 | HelpSteer 2 and 3 on Spark | Keep linked feedback together. Separate lists of preferences from counts of people. |

For A2, the v2 receipt points to its own manifest alongside the original. All 32,090 composite keys matched the earlier projection in order, including zero-padded codes. The CSV and pickle-free array agree on 16 numerical fields across 357 speakers and 30 categories. Pitch median and interquartile range are each absent on 148 rows, and slope is absent on 258. Keep these missing. Repetition does not measure elapsed time. The voice calibration decision stands.

B2 still needs source-specific rights clearance. C3, C3b and C4 await separate releases. Recheck each named entry on promotion. Preserve the local restrictions on the vocal bursts and multiparty sources. Tier 4 will use only individually verified and permitted inputs.

The initial path check formatted Spark paths with Windows separators and assumed a common promotion label. It now compares POSIX paths and requires B5's explicit workstation-only state. The first A2 layout probe stopped on a digest mismatch with the earlier manifest. Reading the pinned v2 manifest resolved that mismatch. Traversal, out-of-scope paths, altered digests and nonfinite waveform fixtures were rejected before use.

| Index | SHA-256 |
| --- | --- |
| READY | `5f3c2817b4f0214317aac0243413db88346a395fe9fdb69ad2d16caba5bab482` |
| Spark inputs | `065510f7bf87293416012a7de901a92a26f989a677904dd855c335aac5d3ea38` |
| Engine readback | `340185670632191a4e37f9b587b8066ae589c92cfdc9f3c871fc3daa4d0ebbe9` |
| A2 v2 receipt | `feb42cc2dd3feb7a98c30cf7c1c872c915b68fd1052311d9547f1cb87c291199` |

## Opening inventory

The DC-20261226-R48 readiness index dated 18:06:16 UTC listed no released sources at inspection (SHA-256 `791854a42aa5c8442b8d99c2c38e8e91634b0472ccbdfa9fae8388bc154a785a`). TP273 and TP274 wait for their individual releases. Check the named receipt, manifest, schema and timing files by exact size and digest. Require a matching engine readback for each Spark input. Never count two names for the same release as two datasets.

The AMI metadata note (`8bbd463db7ff0dc755da9a6af6103e295bb208e9536b47286ba354a8ace9afd8`) and checksum record (`c5002ae57c1e148ceac5d60cdd0e4e97ed7bbfe880c24962e4519cd7a1c49e5d`) identify 11 warned tracks. Exclude channel 3 in TS3009c and all assigned channels in EN2002a, EN2002c and EN2003a. Exclude the four stereo tracks in ES2010d. Only parse checked mono PCM WAV. The two inventories cover 288 official and 394 supplementary files. The archive record does not certify recurrent-speaker components or extend the separate mirror permission. No supplementary audio is admitted by this note. Keep the 12,316-member waveform block independent of AMI.
