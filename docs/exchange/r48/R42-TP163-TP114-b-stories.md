# R42-TP163-TP114-b-stories · Do several needs improve story predictions after excluding characteristic words?

**1. Question and prediction.** Do several needs improve story predictions after excluding characteristic words? Use the original channel-specific masks on held-out stories only. Add length and signed pleasantness to every model trained on chat. Retain the original samples, single-need selection rules, confidence intervals and the 0 equivalence margin.

**2. Source and size.** Class P. EmpatheticDialogues (noncommercial research) for training and Hippocorpus recalled story sentences for evaluation. No imagined stories entered. 24,850 training texts and 25,910 marked sentences from 2,654 writers. No missing plain controls. Each channel uses its original eligible cases.

**3. Registered quantities.**

| Reader | Channel | Fit texts | Test sentences | Test writers | After word mask | Original | Adjusted | Several minus none | Lower 95% | Upper 95% | Several minus one | Lower 95% | Upper 95% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B | CARE | 16739 | 23073 | 2653 | 23094 | several | several | 0.06862469 | 0.05994686 | 0.07757851 | 0.04772263 | 0.04021301 | 0.05511748 |
| B | DISGUST | 16739 | 24795 | 2654 | 24816 | several | several | 0.01492135 | 0.009504254 | 0.02053197 | 0.009747635 | 0.005302742 | 0.01418199 |
| B | FEAR | 16739 | 24809 | 2654 | 24830 | several | several | 0.08414648 | 0.07620574 | 0.09233494 | 0.008040806 | 0.003889872 | 0.01230958 |
| B | LUST | 16739 | 20937 | 2648 | 20955 | could not say | several | 0.02348869 | 0.01604423 | 0.03094398 | 0.01920526 | 0.01266179 | 0.02606063 |
| B | PLAY | 16739 | 22370 | 2648 | 22389 | could not say | could not say | 0.008587734 | 0.001307843 | 0.01617072 | 0.0002108784 | -0.005378787 | 0.005974778 |
| B | PRIDE | 16739 | 21860 | 2649 | 21880 | several | several | 0.01986328 | 0.0144139 | 0.02528761 | 0.01189114 | 0.008011382 | 0.01586059 |
| B | RAGE | 16739 | 24722 | 2653 | 24743 | several | several | 0.01490681 | 0.01054703 | 0.01919176 | 0.01180128 | 0.007743478 | 0.01584525 |
| B | SADNESS | 16739 | 23866 | 2654 | 23886 | several | could not say | 0.04140325 | 0.03253115 | 0.05023028 | 0.002390959 | -0.002272607 | 0.007248133 |
| B | SEEKING | 16739 | 21219 | 2648 | 21239 | several | several | 0.02820731 | 0.02092915 | 0.03518978 | 0.01410398 | 0.008032028 | 0.0202004 |
| B | SHAME | 16739 | 22543 | 2653 | 22564 | could not say | several | 0.0119818 | 0.005941144 | 0.01776057 | 0.009027073 | 0.004730513 | 0.01355497 |
| W | CARE | 17092 | 23090 | 2653 | 23094 | several | several | 0.0188993 | 0.01086817 | 0.02675381 | 0.013356 | 0.006483498 | 0.02013517 |
| W | DISGUST | 17092 | 24812 | 2654 | 24816 | several | could not say | 0.01619778 | 0.01060035 | 0.02200511 | 0.0003394391 | -0.003884914 | 0.004614031 |
| W | FEAR | 17092 | 24826 | 2654 | 24830 | could not say | could not say | 0.09577889 | 0.08706973 | 0.1044012 | 0.002373926 | -0.0008480473 | 0.005575169 |
| W | LUST | 17092 | 20951 | 2648 | 20955 | several | several | 0.006938196 | 0.0003803252 | 0.01336815 | 0.01080655 | 0.006143821 | 0.01550781 |
| W | PLAY | 17092 | 22385 | 2648 | 22389 | several | several | 0.01687625 | 0.009392889 | 0.02446062 | 0.01051471 | 0.006714515 | 0.01423639 |
| W | PRIDE | 17092 | 21876 | 2649 | 21880 | several | several | 0.01560774 | 0.009866794 | 0.02091659 | 0.01014058 | 0.006337001 | 0.01399111 |
| W | RAGE | 17092 | 24739 | 2653 | 24743 | several | several | 0.01261805 | 0.009045959 | 0.01610442 | 0.002940196 | 0.000840637 | 0.004998082 |
| W | SADNESS | 17092 | 23882 | 2654 | 23886 | one as well | several | 0.0704743 | 0.0623203 | 0.07879937 | 0.008891636 | 0.005775636 | 0.01203019 |
| W | SEEKING | 17092 | 21235 | 2648 | 21239 | could not say | could not say | 0.03844506 | 0.03070504 | 0.04646854 | 0.003156564 | -0.0003768964 | 0.006613952 |
| W | SHAME | 17092 | 22560 | 2653 | 22564 | could not say | could not say | 0.003205578 | -0.002331897 | 0.008719164 | -0.002980237 | -0.007053269 | 0.001341869 |
| agreed | CARE | 6976 | 14006 | 2595 | 23094 | several | several | 0.05215007 | 0.0413005 | 0.06311877 | 0.03482995 | 0.02641738 | 0.04406806 |
| agreed | DISGUST | 6976 | 15032 | 2612 | 24816 | could not say | several | 0.01817997 | 0.009750878 | 0.02584416 | 0.01697348 | 0.01162258 | 0.02230741 |
| agreed | FEAR | 6976 | 14997 | 2612 | 24830 | several | could not say | 0.1053075 | 0.09429819 | 0.1160226 | -0.00105891 | -0.006067357 | 0.004076419 |
| agreed | LUST | 6976 | 12878 | 2576 | 20955 | several | several | 0.01081019 | 0.001918323 | 0.0201674 | 0.01211359 | 0.005825728 | 0.01884914 |
| agreed | PLAY | 6976 | 13554 | 2589 | 22389 | several | several | 0.01178644 | 0.002770412 | 0.02143973 | 0.005614596 | 0.0006406951 | 0.01089267 |
| agreed | PRIDE | 6976 | 13269 | 2583 | 21880 | could not say | several | 0.0239091 | 0.01717603 | 0.03117866 | 0.009557485 | 0.005383456 | 0.01373017 |
| agreed | RAGE | 6976 | 15052 | 2613 | 24743 | several | several | 0.01754342 | 0.0118529 | 0.02310645 | 0.01357201 | 0.008527761 | 0.01865888 |
| agreed | SADNESS | 6976 | 14484 | 2606 | 23886 | one as well | several | 0.06212216 | 0.05007822 | 0.07370209 | 0.005114635 | 0.0002206068 | 0.0100284 |
| agreed | SEEKING | 6976 | 12943 | 2584 | 21239 | could not say | several | 0.03617084 | 0.02722276 | 0.04511754 | 0.02186649 | 0.01444566 | 0.02941281 |
| agreed | SHAME | 6976 | 13641 | 2594 | 22564 | several | could not say | 0.01136032 | 0.004007324 | 0.01913525 | -0.0005801763 | -0.006022418 | 0.005179528 |

**4. Verdict.** **descriptive.** With each channel’s 50 characteristic words excluded, 22 of 30 reader and channel comparisons favored several needs. The other 8 were inconclusive.

**5. Limit.** The targets, timing and need marks are model readings. These comparisons cannot establish how the writers felt. The reader panels overlap. The rule is learned on chat only. Story sentences are evaluated without refitting. The unadjusted parent is retained.

**6. Withholding and release.** Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC.

**7. Tables and code.** [TP163-TP114-b-stories.json](../../../docs/exchange/r42/block-77/results/TP163-TP114-b-stories.json) · [QUESTIONS.md](../../../docs/exchange/r42/block-77/QUESTIONS.md) · [w39_week42_key_adjustment.py](../../../scripts/w39_week42_key_adjustment.py) · [w39_week42_masked_keys.py](../../../scripts/w39_week42_masked_keys.py) · [R40-TP114-b-stories.md](../../../docs/exchange/r48/R40-TP114-b-stories.md) · [TP163-TP114-b-stories-skills.csv](../../../docs/exchange/r42/block-77/tables/TP163-TP114-b-stories-skills.csv) · [Report builder](../../../scripts/r48_reports.py)
