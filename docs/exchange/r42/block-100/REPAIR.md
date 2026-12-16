# December 16 · Workstation reader recovery

At 01:14:47 Pacific, G58 stopped after the local reader returned no bytes within 120 seconds. Its 80,114 saved rows include 79,117 usable ratings from a roster of 190,368. The original snapshot, protocol, ordered prefix and failure log were preserved. Its checkpoint SHA-256 is `2ac21d9ceeea1c73007aef796ae7bef5085a6f25494d0c11ffbf67054b356a85`.

After verified exit and release, [block 97](../block-97/armed.json) gave the two priority jobs the next slots. G64 saved 57 triples, including 47 usable. G65 saved one usable label. Both then hit the same client limit. G58's single further attempt ended at 05:40:04 with the identical prefix. Its paired talk comparison remains incomplete.

[Block 100](armed.json) gave the client up to 600 seconds per local request with continuous guard checks. The model, output budget, prompt, sampling options and answer validation stayed fixed. Ollama itself timed out waiting for its model server to start after about five minutes. It returned HTTP 500 to G64 at 05:47:24 and G65 at 05:52:30. Neither saved a new answer. The three exhausted jobs are closed. No partial gate, T8 or T9 follows.

G59's nested battle path missed that client change. It reached the prior 120-second limit at 05:54:32. G60 hit the server startup timeout at 05:59:49. Neither wrote an answer. The exact dispatcher exit and free locks were verified. The registration and original source pins are retained.

[Block 104](../block-104/armed.json) recognizes both nested G59 arms. Its last cold-start attempts for G59 and G60 follow the existing admission wait path. Observed free device memory was 7,116 MiB after release and 353 MiB under load. The new check requests that difference plus 1,024 MiB, or 7,787 MiB, before loading. This precaution concerns startup pressure. The observations do not establish why the model server stalled. The first check saw 7,070 MiB, returned 74 before loading, and left the device lease free. The dispatcher holds G60 behind G59. No foreign process or service was changed.

[Transport checks](../../../../scripts/test_w39_reader_transport.py) cover both paths, request identity, no client replay, unrelated arms and admission below and at the threshold.
