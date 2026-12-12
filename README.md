<a href="https://github.com/EmotiveAutomaton/sounding-line/blob/c73118887f14c6485b6a3189b8ea414cf9686c3b/docs/exchange/WEEK10_RETURN.md#december-6--block-14-and-the-next-diary-block"><img src="docs/assets/sounding-line-week10.png" width="720" alt="Sounding Line’s December 6 results table for the MIDUS and social diary studies"></a>

*Sounding Line, December 6, 2026. A snapshot from the companion research project that checks what ToMpathy’s readings can support. Select the image to read the original report.*

# ToMpathy

ToMpathy is a Chrome side panel for reading a piece of writing alongside the evidence for how it was made. Hold a sentence and follow it from a local choice of words to a possible purpose in the larger work. You can see where an interpretation came from and return to the passage it describes.

## Try a reading

1. Download **tompathy-0.2.0.zip** from the [stable release](https://github.com/EmotiveAutomaton/tompathy/releases/tag/v0.2.0). Extract it, open `chrome://extensions`, enable **Developer mode**, and choose **Load unpacked**. Select the folder containing `manifest.json`.
2. Open Abraham Haskins’s essay [*Art: A Unifying Model*](https://abrahamhaskins.org/art/) and click **ToMpathy** in Chrome’s extensions menu. For an offline example, choose **⋯ Options → How ToMpathy works → Open the example**.
3. In the essay’s introduction, click the sentence that promises to explain art in plain English. Follow its highlighted path from “Promise a route from art to alignment” to “Earn a fair hearing.” Click the green lock to release it.

![ToMpathy’s 0.2 essay demo with a sentence held on the left and its path through three possible purposes on the right](docs/assets/reader.png)

The essay walkthrough uses hand-authored interpretations. **Current attention** shows the phrases associated with the selected passage. **Expertise** connects a choice to broader goals. **Core values** lets you explore the needs and values supplied for a reading. The example works without an account, API key, or model download.

## What the studies have found

The **0.3 beta** adds a Python engine and an optional local research preview. The engine can keep evidence a finished page alone cannot supply, such as dated revisions, offered alternatives, and observed selections. Its studies test how far a reading travels across writers, texts, and tasks. Three results from the December 5–11 round illustrate the difference.

| Question | Result |
| --- | --- |
| Does a blogger’s earlier writing help predict which needs a reader will mark later? | Across **420 writers and 128,833 post openings**, the writer’s own history beat both another writer’s history and the community writing on the same dates. Both comparisons held in each half of the writers. The outcome was the mix of labels assigned to text. [Forecasts](docs/exchange/r48/R41-TP136-needs-long.md) · [Writer halves](docs/exchange/r48/R41-TP153-TP136-needs-long.md) |
| Do writers pause longer when the next sentence changes direction? | The within-session correlation was small, **ρ = .039** (95% interval .013–.060). Only 53 writers contributed to the estimate, below the planned minimum of 300. Planning the next sentence could also account for a pause. [Writing-pause study](docs/exchange/r48/R41-TP135-boundaries.md) |
| Do negotiation partners like each other more when they start with similar reasons? | Across **1,030 dialogues**, the adjusted slope was .011 (95% interval −.036 to .061). Similarity missed the study’s threshold. [Negotiation study](docs/exchange/r48/R41-TP140-likeness-reasons.md) |

In the December 10–18 round, 17 need tags helped predict how 2,379 writers rated their own traits and the events they recalled. Adding the tags to the assigned feeling and ten emotional channels increased rank correlation by .028 on average across 27 ratings (95% interval .023–.034). The result held in each half of the writers. The study tested what the tags contribute together. The meaning of each tag remains a separate question. [Event study](docs/exchange/r48/R42-TP161-writer.md) · [Writer halves](docs/exchange/r48/R42-TP168-TP161-writer.md)

The latest comparisons also test whether simpler features explain a result. Text length and a reader's pleasantness rating predicted better than the combined topic and need readings in the 1,104-person need-support study. They also predicted recalled-story stress better than FEAR or the worry score. On Worry Waves, topic and need readings retained a small predictive lead among 511 writers with an observed event rating. That restricted sample limits comparisons with earlier results on all 1,152 writers. [Need support](docs/exchange/r48/R42-TP160-support.md) · [Story stress](docs/exchange/r48/R42-TP163-TP104a.md) · [Worry Waves](docs/exchange/r48/R42-TP160-waves.md)

Do people prefer an answer that reads as finished? In a sample of 20,000 Arena contests, 437 had a decisive vote, two nearly equal-length answers and exactly one answer marked finished by the reader. Voters chose that answer **332 times (76%, 95% interval 72–80%)**. The association also held after accounting for length, formatting and refusals. The votes tell us which answer people preferred on that site. They cannot tell us why. [Arena vote study](docs/exchange/r48/R42-TP162-fit-20000.md) · [Current return](docs/exchange/THEORY_RETURN_2026-12-18.md) · [Previous round](docs/exchange/THEORY_RETURN_2026-12-11.md) · [Result index](docs/exchange/HELD_RESULTS_DIGEST.md) · [Run status](STATUS.md)

What can text readings tell us about participation in an online community? Across 26,282 forum replies from 1,854 authors, adding topics and need tags to length and pleasantness changed predictive skill for an author’s award share by just .0012 (95% interval −.0032 to .0058). On Wikipedia talk pages, the same addition improved prediction of administrator status by .175 (.127 to .211) across 2,948 speakers. That estimate uses 20 selected messages per speaker to measure pleasantness. A full-message check is underway. [Forum awards](docs/exchange/r48/R42-TP160-forum.md) · [Early talk-page comparison](docs/exchange/r48/R42-TP160-talk-early.md)

## The model behind the questions

[![Round 41 theory map linking learned habits, heuristics, values and identities to bodily signals, social needs and action in the world](docs/assets/TheWholeShebang.png)](docs/assets/TheWholeShebang.png?raw=true)

One path through the map starts at the **sociometer** on the left. Follow its line across the body to **Belonging**. The model proposes that bodily cues help a person anticipate social acceptance. That proposal motivates questions the engine can test, including whether a reader can reliably recognize acceptance in a passage. Inferring what the writer personally needs would require separate evidence.

The pins show which parts of the model have been studied. Green and red dots mark results for and against a claim, hollow green circles mark simulations, and the numbered tails point to published work. The full-size image includes the key. [Open the original diagram](docs/assets/TheWholeShebang.png?raw=true) · [Round 41 theory handoff](docs/exchange/THEORY_HANDOFF_R41.md)

## Run the development version

From the `codex/0.3-engine` checkout, with Node.js 22.14+ and Chrome installed:

```sh
npm ci
npm run review
```

The launcher builds the extension and opens the Review desk in a separate Chrome profile. On Windows, **Review ToMpathy.cmd** opens the same desk. For local analysis of your own captures, install the Python 3.12+ companion and its optional readers, then use **Practice ToMpathy.cmd** or `npm run practice`. [Developer guide](docs/DEVELOPMENT.md) · [Engine setup](engine/README.md) · [Practice walkthrough](docs/LIVE_PRACTICE.md)

Analysis defaults to **None**. You can import a reading, select a registry, or connect a local companion. With **Follow pages** off, you choose when to send a capture for analysis. Research preview labels available evidence and leaves unsupported personal estimates unknown. [Privacy and permissions](PRIVACY.md) · [Reading file format](docs/INPUT_CONTRACT.md)

The software is [MIT licensed](LICENSE). The essay and artwork retain their attribution, and bundled dependencies have their own [notices](THIRD_PARTY_NOTICES.txt).
