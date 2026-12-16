# December 15 · TP171 CoSoWELL intake

[Block 82](../block-82/armed.json) stopped after three seconds before fitting any comparison. The intake compared integer session-count keys with the same keys stored as strings in the parent JSON. The result folder was empty. The Spark worker and dispatcher exited and released the CPU lock.

The first engineering retry converts only those keys to their saved representation. It still compares every value and rejects key collisions. Constructed tests accept the round trip and reject changed population and session counts. All 33 input hashes, the [design](../block-82/QUESTIONS.md), reader roles, margins and deadline stay fixed.
