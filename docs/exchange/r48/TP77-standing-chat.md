# TP77-standing-chat · How closely do B and W agree on the original chat standing panel?

**1. Question and prediction.** How closely do B and W agree on the original chat standing panel? Each field uses nominal kappa. Usable at 0.60, weak from 0.40, otherwise not used.

**2. Source and size.** Class P. EmpatheticDialogues, CC BY-NC 4.0. 24,850 chat situations from 810 writers. The conditional earned table uses only joint rises.

**3. Registered quantities.**

| Field | B only | W only | Both missing | Paired | Kappa | 95% interval | Use |
| --- | --- | --- | --- | --- | --- | --- | --- |
| earned | 2687 | 2659 | 147 | 19357 | 0.637844 | [0.6164414, 0.6592272] | usable |
| earnedAmongJointRises | 0 | 0 | 0 | 2616 | 0.04032483 | [0.01574417, 0.06928646] | not used |
| known | 2687 | 2659 | 147 | 19357 | 0.1228086 | [0.1108558, 0.1356474] | not used |
| standing | 2687 | 2659 | 147 | 19357 | 0.534577 | [0.517955, 0.5519677] | weak |
| whose | 2687 | 2659 | 147 | 19357 | 0.5030674 | [0.4865149, 0.5171202] | weak |

earned · B in rows and W in columns.

| B / W | yes | no | no_rise |
| --- | --- | --- | --- |
| yes | 2059 | 6 | 213 |
| no | 535 | 16 | 238 |
| no_rise | 1071 | 21 | 15198 |

earnedAmongJointRises · B in rows and W in columns.

| B / W | yes | no |
| --- | --- | --- |
| yes | 2059 | 6 |
| no | 535 | 16 |

known · B in rows and W in columns.

| B / W | yes | no |
| --- | --- | --- |
| yes | 2322 | 9454 |
| no | 365 | 7216 |

standing · B in rows and W in columns.

| B / W | rose | fell | neither |
| --- | --- | --- | --- |
| rose | 2616 | 81 | 370 |
| fell | 31 | 1640 | 196 |
| neither | 1061 | 2993 | 10369 |

whose · B in rows and W in columns.

| B / W | own | close | other | no_one |
| --- | --- | --- | --- | --- |
| own | 12417 | 1763 | 523 | 122 |
| close | 94 | 1773 | 3 | 0 |
| other | 194 | 1219 | 606 | 8 |
| no_one | 202 | 56 | 217 | 160 |

**4. Verdict.** **measured.** Chat agreement measured on the complete original chat prefix.

**5. Limit.**

Limit: Readers can agree on an incorrect interpretation. Earning a rise also has a conditional two-category table.

**6. Withholding and release.** The linked aggregate contains the numerical tables. Individual marks and identifiers stay private.

**7. Tables and code.** [readers-tp77-standing-chat-2026-11.json](../../../engine/validation/readers-tp77-standing-chat-2026-11.json) · [day_land_standing_prefix.py](../../../scripts/day_land_standing_prefix.py) · [Report builder](../../../scripts/r48_reports.py)
