# R46-TP268-ext-activation · Did the routed answer help where it requested two drafts?

**1. Question and registration.** Did the routed answer help where it requested two drafts? Exploratory question after the overall miss and before opening either subset estimate.

**2. Sample and exclusions.** Exploratory supplement ACTIVATION.md to TP268-signpost-turn1. Use only the released comparison matrix and original routing flags on Spark. All 1,098 nonfactual cases in 1,022 connected groups. Leave the 100 factual controls out. A group can contribute to both subsets.

**3. Calibration.** Reproduce the full paired means. Report proposed minus ordinary within each subset, then the first difference minus the second, using 2,000 shared whole-group draws and central 95% intervals. Hold if a subset has fewer than eleven groups or disappears in any draw.

**4. Result.** **Description.** Net difference from ordinary replies when two drafts were requested -0.00492 [-0.03347, +0.02589], otherwise -0.00155 [-0.00649, +0.00344]. The difference between these gains was -0.00337 [-0.03229, +0.02709].

| Instruction | Prompts | Groups | Net gain [95% interval] | Raw gain [95% interval] | Extra charged tokens [95% interval] |
| --- | --- | --- | --- | --- | --- |
| Two drafts requested | 71 | 67 | -0.00492 [-0.03347, +0.02589] | -0.03917 [-0.06717, -0.00994] | -68.50704 [-91.00458, -47.27069] |
| Direct instruction | 1027 | 961 | -0.00155 [-0.00649, +0.00344] | -0.00091 [-0.00549, +0.00375] | +1.27751 [-2.78757, +5.36648] |
| Difference between subsets | 1098 | 1022 | -0.00337 [-0.03229, +0.02709] | -0.03826 [-0.06655, -0.00847] | -69.78455 [-92.19922, -48.22912] |

**5. Competing explanations.** Prompt complexity differs between subsets. The direct instruction matches the ordinary one but uses a different generation seed.

**6. Engine decision.** Keep both original decisions. A subset gain cannot qualify a policy.

**7. Scope.** The flag records the instruction. Actual reading and human outcomes were unobserved.

[TP268-ext-activation.json](../../../docs/exchange/r46/dec26a/results/TP268-ext-activation.json) · [REGISTRATION.md](../../../docs/exchange/r46/dec26a/REGISTRATION.md) · [GPT_PREFLIGHT_REVIEW.md](../../../docs/exchange/r46/dec26a/GPT_PREFLIGHT_REVIEW.md) · [Report builder](../../../scripts/r48_reports.py)
