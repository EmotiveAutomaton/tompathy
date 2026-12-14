# Round 42 correction to nine expanded comparisons

**The corrected leads, their intervals and their shuffle counts are unavailable in 30 forecast panels.** Ordinary lead and added skill remain usable. The original two-column comparisons of length and signed pleasantness keep their own decisions.

The supplied lead operator subtracts estimated error variance from the covariance matrix of the comparison variables. It returns a non-finite factor if the adjusted matrix is insufficiently positive definite or cannot be solved. The next calculation, `min(1.0, ordinary_skill * factor)`, can yield 1.0 even when the factor is NaN. It then subtracts 1.0 from the forecast skill. This accounts for the large negative numbers in these receipts. Eligibility based on the individual reader agreements did not protect against the matrix failure.

## Evidence

The [December 13 audit](factor-validity.json) binds 157 released aggregates. In all nine affected units, each listed forecast had at least one explicitly null factor and a numeric corrected lead. If any component is invalid, the corrected mean is unavailable. The original aggregate files, operators and scientific gates are unchanged. The generated R48 sheets and their digest supersede the earlier corrected figures, including the ones in the historical returns.

| Source and controls | Affected panels | Primary ordinary lead | Primary added skill |
| --- | ---: | ---: | ---: |
| [TP172-negotiation-eight-fields](../../r48/R42-TP172-negotiation-eight-fields.md) | 3 | -0.08358 | 0.01240 |
| [TP172-negotiation-two-valences](../../r48/R42-TP172-negotiation-two-valences.md) | 3 | -0.08615 | 0.01624 |
| [TP172-coso-eight-fields](../../r48/R42-TP172-coso-eight-fields.md) | 3 | -0.00793 | 0.02400 |
| [TP172-coso-two-valences](../../r48/R42-TP172-coso-two-valences.md) | 3 | 0.03859 | 0.04463 |
| [TP172-forum-eight-fields](../../r48/R42-TP172-forum-eight-fields.md) | 3 | -0.35353 | 0.00116 |
| [TP172-forum-two-valences](../../r48/R42-TP172-forum-two-valences.md) | 3 | -0.34791 | 0.00139 |
| [TP172-stories-eight-fields](../../r48/R42-TP172-stories-eight-fields.md) | 6 | 0.00851 | 0.00307 |
| [TP172-talk-eight-fields](../../r48/R42-TP172-talk-eight-fields.md) | 3 | 0.11470 | 0.11455 |
| [TP172-talk-two-valences](../../r48/R42-TP172-talk-two-valences.md) | 3 | 0.16214 | 0.16051 |

The scan covers saved point factors. It cannot verify individual draws or comparisons that did not save factors. A [numerical check of Worry Waves](../../../../scripts/w39_week42_worry_factor_registration.json) is prepared for the next Spark CPU block. The paired TP176 check verified every contributing factor.

[Audit and display code](../../../../scripts/w39_week42_factor_check.py) · [Regression checks](../../../../scripts/test_w39_week42_sensitivities.py)
