# TP294 · preference split before fitting

This component of the [registered contest](REGISTRATION.md) assembles training indices on Spark. It never examines a generated answer, a judge decision or a held preference. The 800 evaluation prompts and their five folds stay frozen. The 320-prompt audit subset is selected by the original stratified rule and saved before any evaluation.

## Population and separation

Use the pinned Community Alignment first-turn source for observed single-user choices. Keep only complete menus of four distinct answers. For each exact menu take a single valid ballot in source order. Select by source position and prompt and menu hashes, never by strength, topic, length or direction of preference. Keep all other evaluation menus and their known options out. No demographic or profile field enters.

Link a prompt to its normalized wording, its digit template and the unordered answer set. Link duplicate prompts or shared menu sets transitively. Exclude any such component touching a held prompt, any registered Cheng scenario, or a held set of options. Also exclude training answers matching an evaluation option. Screen the other registered rosters and the writer pilot. Preserve the frozen evaluation clusters, checking all four Cheng scenario groups and the complete 160 openings per fold. Confirm the Q113 roster against its own signatures. Opening eligibility does not authorize Q114.

## Fixed construction

Use one menu per remaining component. Sort the components by the Round 50 seed and distribute them round-robin over the five training sets. Each observed top choice outranks three alternatives. Shuffle the alternatives by a separate deterministic hash and use one comparison per menu before taking a second, then a third, only where necessary. Require 4,800 distinct pairs per fold. All five training sets must also have disjoint components. Repeated contrasts on a menu share one choice and do not count as independent voters. Record distinct menu and pair counts separately.

Only the source row position, option positions, opaque keys and fold membership are retained in the private Spark index. Recheck every selection against the pinned source before use. Reject missing, duplicate or intersecting keys. Run constructed contamination tests before opening the projection. The observed choice is the approval target only. It cannot supply a partner outcome, a safety label or a joint target. The joint verifier and adapters still need their own supervision, checks and model admission. No training or GPU acquisition in this component.
