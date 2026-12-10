# Round 42 unit and job inventory

First return, Thursday 10 December. Each row gives the unit’s state and who or what releases it. Runnable work has an input path or an armed queue position. A blocked row names the dependency, including engine implementation where it is still owed. The TP171 and TP172 suffixes label the source or model setting named in the packet.

## Reader and encoder jobs

| Unit | State | Evidence or dependency |
| --- | --- | --- |
| G48 | Landed | Reader W completed the six-field pilot. 465/600 valid. [Sheet](../r48/R42-G48.md) |
| G49 | Running | Workstation W is reading 2,779 whole recalled stories. |
| G50 | Runnable | Armed after G49, first CoSoWELL and then negotiation turns. |
| G51 | Runnable | Armed after G49, first CoSoWELL and then negotiation turns. |
| G52 | Runnable | The T3 forum roster is delivered. After G51, read 26,282 held replies in registered order. |
| G53 | Blocked | Engine must deliver Q80’s 6,000-ID talk agreement roster under T3. Workstation holds the messages. |
| G54 | Runnable | Source is held and the job is in packet order after G53. T4 supplied the missing recalled-story sentences. |
| G55 | Runnable | Source is held and the job is in packet order after G53. T4 supplied the missing recalled-story sentences. |
| G56 | Runnable | Source is held and the job is in packet order after G53. T4 supplied the missing recalled-story sentences. |
| G57 | Runnable | Source is held and the job is in packet order after G53. T4 supplied the missing recalled-story sentences. |
| G58 | Blocked | Workstation second-reader pass follows G57 and needs the full T3 talk roster from Q80/Q81. |
| G59 | Blocked | Curator owns the missing local expansion input. The workstation holds the 300-battle pilot. The archive team documented the full stage on Spark; Arena text is outside T4. Workstation first-reader jobs continue. |
| G60 | Blocked | Fillers follow all eligible scientific passes on their own lane, subject to the December 21 lock. |
| Q78 | Landed | Reader B completed the six-field pilot. 465/600 valid. [Sheet](../r48/R42-Q78.md) |
| Q79 | Running | Spark B is reading 8,536 selected texts across five sources. |
| Q80 | Runnable | Armed after Q79. Reads 20 messages per eligible talk-page speaker. |
| Q81 | Blocked | Spark’s second talk-page partition follows Q80 in the registered order. |
| Q82 | Blocked | Spark’s four-source second-reader pass follows Q81. |
| Q83 | Blocked | Spark’s remaining second-reader pass follows Q82 and needs its cross-source roster bound by the engine. |
| Q84 | Runnable | First priority on Spark at the 11:15 wake. The 20,000 blinded battles, first 5,000 and original 300 are source-verified. |
| Q85 | Blocked | Fillers follow all eligible scientific passes on their own lane, subject to the December 21 lock. |
| Q86 | Landed | Verified retained feature sets. Zero new encodings. [Sheet](../r48/R42-Q86.md) |
| Q87 | Blocked | Data collection owns staging of the rater source. After intake, Spark encodes and then reads it. |
| Q88 | Blocked | Data collection owns staging of the rater source. After intake, Spark encodes and then reads it. |

## TP160

| Unit | State | Evidence or dependency |
| --- | --- | --- |
| TP160-cal-stories | Blocked | Reader lanes must finish G49 and Q79 on this source, then the CPU lane measures reader agreement and calibrates its margins. |
| TP160-stories | Blocked | Engine CPU needs TP160-cal-stories. |
| TP160-cal-coso | Blocked | Reader lanes must finish G50 and Q79 on this source, then the CPU lane measures reader agreement and calibrates its margins. |
| TP160-coso | Blocked | Engine CPU needs TP160-cal-coso. |
| TP160-cal-negotiation | Blocked | Reader lanes must finish G51 and Q79 on this source, then the CPU lane measures reader agreement and calibrates its margins. |
| TP160-negotiation | Blocked | Engine CPU needs TP160-cal-negotiation. |
| TP160-cal-forum | Blocked | Reader lanes must finish G52 and Q79 on this source, then the CPU lane measures reader agreement and calibrates its margins. |
| TP160-forum | Blocked | Engine CPU needs TP160-cal-forum. |
| TP160-cal-talk | Blocked | Reader lanes must finish G53 and Q80 on this source, then the CPU lane measures reader agreement and calibrates its margins. |
| TP160-talk | Blocked | Engine CPU needs TP160-cal-talk and full talk roster Q81. |
| TP160-talk-early | Blocked | Engine CPU needs Q80, G53 and the talk calibration. Only the full talk result counts in the five-source table. |
| TP160-agree | Blocked | Engine needs the five source samples and their matching first-reader rows. |
| TP160-waves | Blocked | Engine CPU needs TP163-cal for these previously rated sources. |
| TP160-events | Blocked | Engine CPU needs TP163-cal for these previously rated sources. |
| TP160-support | Blocked | Engine CPU needs TP163-cal for these previously rated sources. |

## TP161

| Unit | State | Evidence or dependency |
| --- | --- | --- |
| TP161-writer | Runnable | Original event forecasts and writer ratings are held. The registered comparison is prepared for a counted workstation CPU slot. Writer is the primary unit. |
| TP161-text | Runnable | Original event forecasts and writer ratings are held. The registered comparison is prepared for a counted workstation CPU slot. Writer is the primary unit. |
| TP161-apart | Runnable | Original event forecasts and writer ratings are held. The registered comparison is prepared for a counted workstation CPU slot. Writer is the primary unit. |
| TP161-plain | Runnable | Original event forecasts and writer ratings are held. The registered comparison is prepared for a counted workstation CPU slot. Writer is the primary unit. |

## TP162

| Unit | State | Evidence or dependency |
| --- | --- | --- |
| TP162-gate | Landed | Only finished qualified. Compliment and says_right are closed. Warmth missed the covariate threshold. [Sheet](../r48/R42-TP162-gate.md) |
| TP162-fit-5000 | Blocked | The finished-answer comparison opened. Engine needs Q84’s corresponding 5,000/20,000 prefix and its blinded order joined locally to winner outcomes. G59 provides the second-reader check. |
| TP162-fit-20000 | Blocked | The finished-answer comparison opened. Engine needs Q84’s corresponding 5,000/20,000 prefix and its blinded order joined locally to winner outcomes. G59 provides the second-reader check. |

## TP163

| Unit | State | Evidence or dependency |
| --- | --- | --- |
| TP163-cal | Running | The corrected source census passed on both machines. The workstation’s counted CPU slot admitted the simulation at 06:04 Pacific. |
| TP163-cal-waves | Blocked | Reader lanes must finish G54 and Q79; the engine then calibrates on 1,152 writers. |
| TP163-TP92a | Blocked | Engine CPU needs the registered TP163-cal margins. Original outcome and reader panels are held. |
| TP163-TP92b | Blocked | Engine CPU needs the registered TP163-cal margins. Original outcome and reader panels are held. |
| TP163-TP119-support | Blocked | Engine CPU needs the registered TP163-cal margins. Original outcome and reader panels are held. |
| TP163-TP94h | Blocked | Engine CPU needs the registered TP163-cal margins. Original outcome and reader panels are held. |
| TP163-TP95 | Blocked | Engine CPU needs the registered TP163-cal margins. Original outcome and reader panels are held. |
| TP163-TP102c-events | Blocked | The event panel is held. Engine must bind the parent’s groups and outcomes to the form B adjusted contrast. |
| TP163-TP94a | Blocked | Engine CPU needs G54, Q79 and TP163-cal-waves. |
| TP163-TP94b | Blocked | Engine CPU needs G54, Q79 and TP163-cal-waves. |
| TP163-TP94g | Blocked | Engine CPU needs G54, Q79 and TP163-cal-waves. |
| TP163-TP119-waves | Blocked | Engine CPU needs G54, Q79 and TP163-cal-waves. |
| TP163-TP97a | Blocked | Engine CPU needs G50, any parent rows from G56 and the TP160 CoSoWELL calibration. |
| TP163-TP104a | Blocked | Engine CPU needs G49 and the TP160 story calibration. |
| TP163-TP97b | Blocked | Engine CPU needs G50 and the corresponding frozen parent statistic. |
| TP163-TP97d | Blocked | Engine CPU needs G50 and G56 and the corresponding frozen parent statistic. |
| TP163-TP102c-chat | Blocked | Engine CPU needs G55 and the corresponding frozen parent statistic. |
| TP163-TP104b | Blocked | Engine CPU needs G57 and the corresponding frozen parent statistic. |
| TP163-TP100-events | Blocked | Engine CPU needs G55 and the corresponding frozen parent statistic. |
| TP163-TP100-stories | Blocked | Engine CPU needs G55 and G57 and the corresponding frozen parent statistic. |
| TP163-TP114-b-events | Blocked | Engine CPU needs G55 and the corresponding frozen parent statistic. |
| TP163-TP114-b-stories | Blocked | Engine CPU needs G55 and G57 and the corresponding frozen parent statistic. |
| TP163-TP114-a | Blocked | Engine CPU needs both TP114-b units and the corresponding frozen parent statistic. |

## TP164

| Unit | State | Evidence or dependency |
| --- | --- | --- |
| TP164-TP92b | Blocked | Engine must bind the parent statistic to its 200 rotated heads or restricted shuffles. Q86 supplied the CoSoWELL prerequisite. |
| TP164-TP94a | Blocked | Engine must bind the parent statistic to its 200 rotated heads or restricted shuffles. Q86 supplied the CoSoWELL prerequisite. |
| TP164-TP94b | Blocked | Engine must bind the parent statistic to its 200 rotated heads or restricted shuffles. Q86 supplied the CoSoWELL prerequisite. |
| TP164-TP94g | Blocked | Engine must bind the parent statistic to its 200 rotated heads or restricted shuffles. Q86 supplied the CoSoWELL prerequisite. |
| TP164-TP94h | Blocked | Engine must bind the parent statistic to its 200 rotated heads or restricted shuffles. Q86 supplied the CoSoWELL prerequisite. |
| TP164-TP95 | Blocked | Engine must bind the parent statistic to its 200 rotated heads or restricted shuffles. Q86 supplied the CoSoWELL prerequisite. |
| TP164-TP97a | Blocked | Engine must bind the parent statistic to its 200 rotated heads or restricted shuffles. Q86 supplied the CoSoWELL prerequisite. |
| TP164-TP97b | Blocked | Engine must bind the parent statistic to its 200 rotated heads or restricted shuffles. Q86 supplied the CoSoWELL prerequisite. |
| TP164-TP97d | Blocked | Engine must bind the parent statistic to its 200 rotated heads or restricted shuffles. Q86 supplied the CoSoWELL prerequisite. |
| TP164-TP100-events | Blocked | Engine must bind the parent statistic to its 200 rotated heads or restricted shuffles. Q86 supplied the CoSoWELL prerequisite. |
| TP164-TP100-stories | Blocked | Engine must bind the parent statistic to its 200 rotated heads or restricted shuffles. Q86 supplied the CoSoWELL prerequisite. |
| TP164-TP102c-chat | Blocked | Engine must bind the parent statistic to its 200 rotated heads or restricted shuffles. Q86 supplied the CoSoWELL prerequisite. |
| TP164-TP102c-events | Blocked | Engine must bind the parent statistic to its 200 rotated heads or restricted shuffles. Q86 supplied the CoSoWELL prerequisite. |
| TP164-TP104a | Blocked | Engine must bind the parent statistic to its 200 rotated heads or restricted shuffles. Q86 supplied the CoSoWELL prerequisite. |
| TP164-TP104b | Blocked | Engine must bind the parent statistic to its 200 rotated heads or restricted shuffles. Q86 supplied the CoSoWELL prerequisite. |
| TP164-TP114-b-events | Blocked | Engine must bind the parent statistic to its 200 rotated heads or restricted shuffles. Q86 supplied the CoSoWELL prerequisite. |
| TP164-TP114-b-stories | Blocked | Engine must bind the parent statistic to its 200 rotated heads or restricted shuffles. Q86 supplied the CoSoWELL prerequisite. |
| TP164-TP97b-adj | Blocked | Engine CPU needs the matching TP163-TP97b adjusted statistic. |
| TP164-TP97d-adj | Blocked | Engine CPU needs the matching TP163-TP97d adjusted statistic. |
| TP164-TP102c-chat-adj | Blocked | Engine CPU needs the matching TP163-TP102c-chat adjusted statistic. |
| TP164-TP102c-events-adj | Blocked | Engine CPU needs the matching TP163-TP102c-events adjusted statistic. |
| TP164-TP104b-adj | Blocked | Engine CPU needs the matching TP163-TP104b adjusted statistic. |
| TP164-TP100-events-adj | Blocked | Engine CPU needs the matching TP163-TP100-events adjusted statistic. |
| TP164-TP100-stories-adj | Blocked | Engine CPU needs the matching TP163-TP100-stories adjusted statistic. |
| TP164-TP114-b-events-adj | Blocked | Engine CPU needs the matching TP163-TP114-b-events adjusted statistic. |
| TP164-TP114-b-stories-adj | Blocked | Engine CPU needs the matching TP163-TP114-b-stories adjusted statistic. |

## TP165

| Unit | State | Evidence or dependency |
| --- | --- | --- |
| TP165-source | Blocked | Data collection owns the staged PRISM rater source and final STAGED.json. No matching deposit was present at this wake. |
| TP165-cal | Blocked | Data collection must deliver TP165-source. Engine owns source-shaped calibration and the A0 stop. |
| TP165-split | Blocked | Data collection must deliver TP165-source. Engine owns source-shaped calibration and the A0 stop. |
| TP165-own | Blocked | Engine CPU needs TP165-split and its A0 stop decision. |
| TP165-cold | Blocked | Engine needs the staged source, successful A0 continuation, and Q87/Q88 for the relevant features. |
| TP165-fitted | Blocked | Engine needs the staged source, successful A0 continuation, and Q87/Q88 for the relevant features. |

## TP166

| Unit | State | Evidence or dependency |
| --- | --- | --- |
| TP166-TP152-talk-W | Blocked | Last week’s G47 stopped after 143,233 of 391,294 responses. The registered full W arm lacks its input. No retry is assumed. |
| TP166-TP156-negotiation-W | Landed | The sole retry preserved all original draws. 45/50 paired intervals are defined. [R41 sheet](../r48/R41-TP156-TP139-negotiation-W.md) |
| TP166-TP154-forum | Landed | Both readers valid on 49,491/53,628 replies. [R41 sheet](../r48/R41-TP154-forum-need-agreement.md) |
| TP166-TP137-forum | Blocked | G45 answer codes are delivered. Engine must bind the additional forum arm to the existing B forecasts and frozen outcomes. |
| TP166-TP138-forum | Blocked | G45 answer codes are delivered. Engine must bind the additional forum arm to the existing B forecasts and frozen outcomes. |
| TP166-TP139-negotiation-B | Landed | Both overall comparisons missed. [R41 sheet](../r48/R41-TP139-negotiation-B.md) |
| TP166-TP154-negotiation | Landed | 11,918 paired turns. Need κ .6374 and change κ .5471. [R41 sheet](../r48/R41-TP154-turns-need-agreement.md) |
| TP166-TP147-blogs | Landed | Six money pairings on 304,344 blog openings from 5,426 writers. [R41 sheet](../r48/R41-TP147-paired.md) |

## TP167

| Unit | State | Evidence or dependency |
| --- | --- | --- |
| TP167 | Running | All three selftests passed on both hosts. Spark’s CPU is running the full supplied replay. |

## TP168

| Unit | State | Evidence or dependency |
| --- | --- | --- |
| TP168 | Blocked | Engine runs two person-disjoint halves for each eligible met verdict. No such verdict is filed yet. |

## TP169

| Unit | State | Evidence or dependency |
| --- | --- | --- |
| TP169 | Blocked | Engine adds 200 shuffles for each verdict with 10–20 of the original 200. No such verdict is filed yet. |

## TP170

| Unit | State | Evidence or dependency |
| --- | --- | --- |
| TP170 | Blocked | Engine files at the first wake at or after Friday 18 December, 20:00 Pacific. |

## TP171

| Unit | State | Evidence or dependency |
| --- | --- | --- |
| TP171-stories | Blocked | Engine CPU needs the first-reader comparison and the full second-reader pass from Q82. |
| TP171-coso | Blocked | Engine CPU needs the first-reader comparison and the full second-reader pass from Q82 and the additional CoSoWELL rows of Q83. |
| TP171-negotiation | Blocked | Engine CPU needs the first-reader comparison and the full second-reader pass from Q82. |
| TP171-forum | Blocked | Engine CPU needs the first-reader comparison and the full second-reader pass from Q82. |
| TP171-talk | Blocked | Engine CPU needs the first-reader comparison and the full second-reader pass from G58. |
| TP171-waves | Blocked | Engine CPU needs the first-reader comparison and the full second-reader pass from Q83. |
| TP171-chat | Blocked | Engine CPU needs the first-reader comparison and the full second-reader pass from Q83. |

## TP172

| Unit | State | Evidence or dependency |
| --- | --- | --- |
| TP172-stories-two-valences | Blocked | Engine CPU needs the source’s TP160 table and field-specific sample agreements. Lowest priority. |
| TP172-stories-eight-fields | Blocked | Engine CPU needs the source’s TP160 table and field-specific sample agreements. Lowest priority. |
| TP172-coso-two-valences | Blocked | Engine CPU needs the source’s TP160 table and field-specific sample agreements. Lowest priority. |
| TP172-coso-eight-fields | Blocked | Engine CPU needs the source’s TP160 table and field-specific sample agreements. Lowest priority. |
| TP172-negotiation-two-valences | Blocked | Engine CPU needs the source’s TP160 table and field-specific sample agreements. Lowest priority. |
| TP172-negotiation-eight-fields | Blocked | Engine CPU needs the source’s TP160 table and field-specific sample agreements. Lowest priority. |
| TP172-forum-two-valences | Blocked | Engine CPU needs the source’s TP160 table and field-specific sample agreements. Lowest priority. |
| TP172-forum-eight-fields | Blocked | Engine CPU needs the source’s TP160 table and field-specific sample agreements. Lowest priority. |
| TP172-talk-two-valences | Blocked | Engine CPU needs the source’s TP160 table and field-specific sample agreements. Lowest priority. |
| TP172-talk-eight-fields | Blocked | Engine CPU needs the source’s TP160 table and field-specific sample agreements. Lowest priority. |
| TP172-TP161-ridge-0.3 | Blocked | Engine CPU needs the TP161 writer comparison. Lowest priority. |
| TP172-TP161-ridge-3 | Blocked | Engine CPU needs the TP161 writer comparison. Lowest priority. |
| TP172-TP161-ten-folds | Blocked | Engine CPU needs the TP161 writer comparison. Lowest priority. |
| TP172-TP161-no-feeling | Blocked | Engine CPU needs the TP161 writer comparison. Lowest priority. |
