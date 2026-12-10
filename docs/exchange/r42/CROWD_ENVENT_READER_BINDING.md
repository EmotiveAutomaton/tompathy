# Human readers of recalled events

The Crowd-enVENT validation table contains **6,000 ratings of 1,200 events by 1,217 readers**. All 1,200 events have five distinct readers. Joining each event to its writer gave zero self-ratings.

| Measurement | Released columns | Nonmissing rows per column |
| --- | --- | ---: |
| Valence | `pleasantness`, `unpleasantness` | 6,000 |
| Onset and prediction | `suddenness`, `familiarity`, `predict_event`, `predict_conseq` | 6,000 |
| Goals and urgency | `goal_relevance`, `goal_support`, `urgency` | 6,000 |
| Responsibility | `chance_responsblt`, `self_responsblt`, `other_responsblt` | 6,000 |
| Control and consequences | `self_control`, `other_control`, `chance_control`, `accept_conseq` | 6,000 |
| Standards, attention and effort | `standards`, `social_norms`, `attention`, `not_consider`, `effort` | 6,000 |
| Intensity | `intensity` | 6,000 |

Round 42 uses this inventory to document the available measurements. The proposed writer-versus-reader comparison still needs its own calibration on five-step ratings.

The source is Troiano, Oberländer and Klinger’s Crowd-enVENT release. The SHA-256 of `crowd-enVent_validation.tsv` is `ab64ebb18368a0342f2e890e9194cd70367387547936d9e343ba7881ec4314e3`. Its companion generation table has SHA-256 `3d2536b555ac7005080c2cd35aadb4d570992bca70d2017e4d8939525fa3a86b`. Reader counts use distinct `prolific_id` values within each `text_id`.
