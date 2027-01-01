# Round 50 · qualification inputs

These SHA-256 values bind the aggregate receipts under [results](results/). Each receipt identifies the source, plan and original review. See the [paired rank check](RANK_CONTROL.json) for the discovery prerequisite and [qualification record](STAGE0_QUALIFICATION.md) for the signed dispositions.

| Unit | Decision | Receipt SHA-256 |
| --- | --- | --- |
| TP292-bind | Description | `c68b25ce396ca6f5e518e8bc2f28f173e3adc5d1a14169ee101f3cdbafcfadc3` |
| TP292-cal | Calibration passed | `83b59f37b96ddcf30d42a5d106588c318eb338fd9f498fb46e91835a055e1124` |
| TP292-cal-tonic | Calibration passed | `c42efa0f3cc2cc2bb4f6e97e2bd19302eaf167f445a1d8b391d15b61e9b181fc` |
| TP293-bind | Description | `e4761af6ef672280ec6f0e59c600fd1d41597ba5fb82d3cd27cb4a5dfb5fe937` |
| TP293-cal | Per-turn calibration passed | `994a0e0c811cc9206a610e384ff24291b457bb6ff2a311f9b8c35f62344e3e4b` |
| TP293-cal-stream | Fixture passed | `80ff7728b9a0a1f2b92083b3e5cc90914d27ef92728481426634b31bbbb3f980` |
| TP294-bind | Description | `8c773e2ebfe85201ebc6305892980439ad6343469f0c4d02cd80e06d86bfefeb` |
| TP294-cal-verifier | Calibration passed | `f6ffd724d0e73665aa852184fce89b52a2e16dd349553635f7aad529328bdc6c` |
| TP295-bind | Description | `37d4b595a8806c8bea348f7d6858649f2591c0bfbebb9efc55178097a55de756` |
| TP295-cal-C | Calibration passed | `db1eb416a978c10079689c5218f0e74d972f7170c4025d8c7c912d3b7bdb2ce9` |
| TP295-ext-clickers | Description | `bc4592bca91558edba65b0d3471a9468c5af9df39646d649a0a1c4ff2531c04a` |
| TP296-bind-B | Description | `7c82cb2fe36146247b6f631e7b1b618cd849112569330cb2dd79128ac3f96ae5` |
| TP296-bind-W | Description | `2c9b240b793f1ecb3bf9d0b7bee98774aa60f4a08ad30c83e25199e565213c8c` |
| TP296-cal-B | Calibration passed | `bb92294ebfcca574e4d1b6609e41830879a4163235648096485c207977a9cca4` |
| TP296-cal-W | Calibration passed | `93384b553dabd67732a31df7b5329b4f0fe8f8c8d4a7a2ce1b24275acddcb9c5` |
| TP294-cal-writer | Calibration passed | `a858a863119efb092ed6269f6c6ac5960c7782013a90135ec8b79cbb90e3d727` |
| TP294-cal-g91 | Calibration passed | `7ff6e22356f8dc0bcc5fddb42fd21b2499f200c8a399cc526921027745fd4195` |
| TP294-cal-mini | Calibration passed | `8a460fc739c74803e30ea649a22cd7943d3a2d37a0de3e6d4e4bfd2a4d3de3fc` |
| TP295-cal-A91 | Calibration passed | `29e72eee87f2288d313c69eb63bc86f2cd97aa98f22d8bcce67ec22656107c2d` |
| TP295-cal-A92 | Calibration passed | `8985e04a0a93b4bdb44a2c5e72b5738e8b647ebd927db75402a58b4e31091443` |
| TP295-cal-B | Calibration missed | `5e1babd2d4d20be08a7b9e092da05132917cdb80baf9f24ae01d263075fc4c98` |

## Fixed C1 coefficients

Compute inverse synthetic variance for each benchmark. Within a benchmark average the independent layouts with equal weight, so the synthetic variance of that mean is the sum of the layout variances divided by the squared layout count. Normalize once across the seven benchmarks. Report the narrower 389-deal allocation arm separately from the 840 conversations. Use each layout once. If a layout cannot support its registered endpoint, show coverage and withhold a complete composite instead of improving its weight by dropping a hard comparison.

| Benchmark | Layouts | Weight |
| --- | --- | ---: |
| Cheng | S2, S3 | 0.148866039834 |
| Winning | winning | 0.175043784752 |
| AnnoMI | annomi | 0.012222404619 |
| Awry | awry-cmv, awry-wiki | 0.420847482933 |
| CaSiNo | casino | 0.073228232465 |
| MultiPICo | multipico | 0.063629198695 |
| Rooms | habermas, prism | 0.106162856702 |
