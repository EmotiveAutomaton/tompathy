# December 12 top-up inventory

Block 33 started on both CPUs at 16:39 Pacific on Saturday, December 12. “Running” requires an observed worker. “Runnable” identifies a ready input or a commissioned build that can start. “Blocked” names the dependency and its owner. The [registered queues](block-33/armed.json) and [startup checks](block-33/startup.json) record which entries have a dispatcher.

| Unit or job | State | Evidence or next dependency |
| --- | --- | --- |
| TP182-qualify, workstation | Running | Three operator selftests passed. The full table replay started on the workstation. |
| TP182-qualify, Spark | Running | The same three selftests passed. Spark is running its own table replay. |
| TP173-bind | Runnable | The nine source components below are armed in block 33. The combined binding needs all nine dispositions. |
| TP173-bind-events, TP173-bind-negotiation | Runnable | Both workstation components are queued immediately after qualification. |
| TP173-bind-talk, TP173-bind-stories, TP173-bind-forum, TP173-bind-coso, TP173-bind-waves, TP173-bind-support, TP173-bind-waves-events | Runnable | Seven Spark components are queued after qualification. The talk component binds the provisional reading. The two Worry Waves components use different writer samples. |
| TP173-cal-events, TP173-cal-negotiation | Blocked | Workstation CPU. Each armed calibration needs its own binding, measured weights and successful operator checks. |
| TP173-cal-talk, TP173-cal-stories, TP173-cal-forum, TP173-cal-coso, TP173-cal-waves, TP173-cal-support, TP173-cal-waves-events | Blocked | Spark CPU. Each is armed behind its own binding and operator checks. |
| TP173-reread | Blocked | Engine needs the nine source-specific calibration dispositions. Each reported gain gets its own margin before the display decision. |
| TP174-bind | Runnable | Workstation has the pinned 6,600-event intake. Binding is armed. The packet's second-hand literature check is recorded separately. |
| TP174-cal | Blocked | Workstation CPU needs TP174-bind's two smallest feeling counts. Armed in block 33. |
| TP174-pairs | Blocked | Engine has the four registered contrasts implemented. They require TP174-cal's margins and detection limit. |
| TP175-bind | Runnable | Armed on the workstation. Check the original ISEAR codes and the coverage of the retained reader outputs. |
| TP175-cal | Blocked | Workstation CPU needs the observed response steps, missing-report rate and cause frequencies from TP175-bind. Armed. |
| TP175-event | Blocked | Engine needs a passing TP175-cal, complete event inputs and verified channel and rotation inputs. |
| TP175-halves, TP175-respondent | Blocked | Engine needs the TP175 event design and the calibration to pass. The respondent analysis is descriptive. |
| TP176-bind | Runnable | Curator approved the four units. The original writer and human-reader files are present. Workstation binding is armed. |
| TP176-cal | Blocked | Engine needs TP176-bind's event shape and measured reader agreement. |
| TP176-writer, TP176-readers | Blocked | Engine needs TP176-cal and matched writer-disjoint event forecasts. The two rows use the same meter. |
| TP177-list | Runnable | The engine has verified original wording for 24 of the 58 TP160 outcomes. The remaining 34 and the TP163 outcomes are due before the blind roster is filed. Both two-word reader prompts are ready. |
| TP177-agree | Blocked | Engine needs both G61 and Q89 on that same list. |
| TP177-sort | Blocked | Engine needs paired labels. The registered arm additionally needs corrected leads first obtained after the list was filed. Older leads are descriptive. |
| TP178-build | Runnable | Engine owns the shared-writer bootstrap and made-panel implementation. Its first check must give exactly zero for identical leads in every draw. |
| TP178-cal | Blocked | Engine needs TP178-build and its passing selftest. |
| TP178-waves | Blocked | Engine needs the calibration's false-positive and recovery rules to pass before loading the real panel. |
| TP179-draw | Runnable | Armed on Spark. Select the second 20,000 from the complement of the pinned first draw and freeze its 300-battle gate. |
| TP179-cal | Blocked | Engine needs the second draw's counts for the vote calibration. The simulation writes a separate table. |
| TP179-fit, TP179-back | Blocked | Engine needs Q90's second-draw marks. The fit also requires TP179-cal. G63 supplies the new gate when available. The turn-back comparison is descriptive. |
| TP180-bind | Runnable | Armed on Spark. Verify the two exact saved tags and the concern items. Absence of either tag closes the card at binding. |
| TP180-cotravel | Blocked | Engine needs both tags under their registered names and the writer or wave thirds. |
| TP181-class | Blocked | Results thread owns the December 12 table. Its filing record names `figures/2026-12-12_round43_results/RESULTS_TABLE_2026-12-12.csv`. A local copy has yet to be located. |
| `TP181-<row>`, up to 33 audit units | Blocked | The row identities and skip list come from TP181-class. Blog rows also need saved pleasantness from G60 or Q85. TP181 is the named filler on both CPU queues. |
| G61 | Blocked | Engine needs the filed TP177-list and the workstation GPU's first eligible boundary. The owner has the workstation GPU reserved. |
| Q89 | Blocked | Engine needs the filed TP177-list and Spark's first job boundary thereafter. Q81 is running. |
| Q90 | Blocked | Spark runs the second draw's three passes after Q83 and TP179-draw. |
| G62 | Blocked | Producer delivered the 616 verified events. Reader W needs a workstation GPU boundary after the owner releases Gear 1. |
| G63 | Blocked | Engine must verify and deliver T6 after TP179-draw and reach a workstation reader boundary. |
| G59, carried from December 9 | Runnable | T7 delivered all 20,000 blind battles. G59 keeps its registered first 5,000 analysis roster and place in the workstation queue. |

The release file for G62 contains 616 old/new pairs. All new sentences have text. In 261 pairs the old sentence is empty. All 1,232 positions stay in the return, and an empty side receives eight missing values. The private return to T92-meter consists of event ID, side and the eight appraisal scores, with a schema and checksum.
