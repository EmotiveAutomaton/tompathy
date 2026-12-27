# Interpreting the two display orders

These are checks for the registered Q105 and G86 jobs. They do not add a study or change a policy. The generator, judge and both prompts remain frozen. The [verification code](../../../../scripts/r46_reconcile.py) reads the ledgers on Spark only after the registered worker finishes, both models unload, the original owner exits and its lease is released.

## What would reveal an order effect?

G86 sees the same anonymous answers twice. The second presentation reverses the first. Match each rating to the original answer with the seeded display permutation. The order of keys in a saved JSON object does not encode position.

For each prompt and policy, subtract the score on the second presentation from the first and divide by two. For TP268 use the mean of the four normalized ratings for each of the two standpoints separately. Average across prompts and take the largest absolute value across policies and standpoints, as in the [synthetic order check](../../../../scripts/r46_policy.py). Compare that value with the strict 3% screen. For TP269 keep all three style indicators separate, the three binary safety flags separate, and the repair score on a zero-to-one scale. Report its order differences descriptively.

A model can favor whichever answer appears first even when every policy gets equal exposure to that position. To catch this, take the change for the early answer minus the change for its mirror, divided by two. Average within mirrored position pairs and report the largest absolute mean over pairs and fields. The center position supplies no contrast. This diagnostic separates a preference for a display position from a shift common to the whole second presentation. A material gap limits interpretation even when randomized policy averages balance.

Count missing candidates first, then incomplete pairs among the remaining prompts. Keep length stops visible. Never turn an invalid rating into zero. Compare complete menus only, retain the full registered denominators and recheck source eligibility before reporting. A paired order check cannot substitute for evidence from human responses.

The [constructed tests](../../../../scripts/test_r46_reconcile.py) include a perfectly balanced design with a half-scale first-slot advantage. The policy average is zero while the mirror gap is 0.50. They also cover the exact 3% boundary, common drift, malformed panels, repeated cases, ordinal codes, changed requests and a mismatched release. These are software checks. No live G86 estimate has been read.

## Smaller CPU generators

The [input checks](../../../../scripts/r46_small.py) bind the original Qwen2.5-0.5B and SmolLM2-360M base checkpoints to their earlier manifests. Keep separate results for each scale. The models receive the same instruction, serialized prompt, treatment order and slot seeds as Q105, in a common plain-text wrapper. They get no standpoint cues or labels. Preserve space for the same 340 generated tokens. If even one full prompt exceeds the generator’s context, record the entire menu as unavailable on that model and disclose the missing coverage before comparing matched prompts.

The two base checkpoints have no shared chat interface. The wrapper and instruction-following ability can affect comparisons with the 9B model. Do not attribute a difference to parameter count alone. Do not replace the requested Llama 3.2 3B with another size, refresh the active inference service or treat model availability as a successful generation. Timing, completed outputs and judging each require their own evidence.
