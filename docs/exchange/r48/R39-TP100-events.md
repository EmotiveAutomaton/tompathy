# R39-TP100-events · Does adding need labels improve a chat-trained rule on recalled events?

**1. Question and prediction.** Does adding need labels improve a chat-trained rule on recalled events? Several needs should improve transfer for every channel. The rival expects little gain for PLAY, CARE and DISGUST.

**2. Source and size.** Class P. EmpatheticDialogues (CC BY-NC 4.0, research only) and Crowd-enVENT (CC BY 4.0). B used 16,739 chat reports and 4,467 events. W used 17,092 and 4,730.

**3. Registered quantities.**

- B/CARE: several minus none 0.0782 [0.0620, 0.0940], several minus one 0.0433 [0.0313, 0.0559]. several needs.
- B/DISGUST: several minus none 0.0835 [0.0693, 0.0985], several minus one 0.0428 [0.0304, 0.0553]. several needs.
- B/FEAR: several minus none 0.1037 [0.0858, 0.1217], several minus one 0.0395 [0.0261, 0.0520]. several needs.
- B/LUST: several minus none 0.0412 [0.0269, 0.0555], several minus one 0.0063 [-0.0043, 0.0164]. several needs.
- B/PLAY: several minus none 0.0557 [0.0403, 0.0704], several minus one 0.0424 [0.0312, 0.0535]. several needs.
- B/PRIDE: several minus none 0.0590 [0.0445, 0.0727], several minus one 0.0239 [0.0151, 0.0325]. several needs.
- B/RAGE: several minus none 0.0042 [-0.0071, 0.0158], several minus one 0.0030 [-0.0072, 0.0137]. no need shown.
- B/SADNESS: several minus none 0.0043 [-0.0108, 0.0190], several minus one 0.0065 [-0.0030, 0.0161]. no need shown.
- B/SEEKING: several minus none 0.0226 [0.0098, 0.0357], several minus one 0.0082 [-0.0029, 0.0197]. several needs.
- W/CARE: several minus none 0.0834 [0.0689, 0.0967], several minus one 0.0735 [0.0615, 0.0855]. several needs.
- W/DISGUST: several minus none 0.0798 [0.0641, 0.0970], several minus one 0.0490 [0.0380, 0.0608]. several needs.
- W/FEAR: several minus none 0.1085 [0.0916, 0.1257], several minus one 0.0002 [-0.0074, 0.0081]. several needs.
- W/LUST: several minus none 0.0664 [0.0535, 0.0790], several minus one 0.0517 [0.0412, 0.0624]. several needs.
- W/PLAY: several minus none 0.0924 [0.0742, 0.1114], several minus one 0.0156 [0.0076, 0.0236]. several needs.
- W/PRIDE: several minus none 0.0538 [0.0395, 0.0677], several minus one 0.0239 [0.0160, 0.0321]. several needs.
- W/RAGE: several minus none 0.0190 [0.0084, 0.0293], several minus one 0.0089 [-0.0004, 0.0170]. several needs.
- W/SADNESS: several minus none 0.0209 [0.0060, 0.0360], several minus one -0.0014 [-0.0079, 0.0051]. several needs.
- W/SEEKING: several minus none 0.0155 [0.0029, 0.0278], several minus one 0.0006 [-0.0076, 0.0092]. several needs.

**4. Verdict.** **mixed.** Multiple needs improved seven of nine event channels for B and all nine for W. The readers differed on RAGE and SADNESS. SHAME had no event head.

**5. Limit.**

Limit: The rule is evaluated only on reports with unambiguous saved timing. Both the need and timing are reader judgments. This does not establish how a writer felt.

**6. Withholding and release.** Only aggregate tables are released. Text, responses and participant identifiers remain private.

**7. Tables and code.** [TP100-events.json](../../../docs/exchange/r39/block-06/results/TP100-events.json) · [closure.json](../../../docs/exchange/r39/block-06/closure.json) · [Report builder](../../../scripts/r48_reports.py)
