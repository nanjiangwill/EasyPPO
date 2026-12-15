# Run021 traces around step 200

**[Download the complete compressed bundle](https://github.com/nanjiangwill/EasyPPO/releases/tag/run021-step200)** · [Manifest](manifest.json) · [W&B run](https://forge.coreweave.com/wandb/nan-playground/miles-terminus_ppo/runs/tb21-9b-full-detach-021)

Run: `tb21-9b-full-detach-021`, Qwen3.5-9B, async PPO, `full_detach`. The export contains **5,802 attempt records** in a **254 MB Zstandard file**, representing 3.79 GB of uncompressed text. No episodes were randomly sampled or selected by reward.

| Portion | Coverage | Step association |
|---|---|---|
| Evaluation | **All 445 attempts**, 89 tasks × 5; all have archived agent traces | Snapshot **199**, the evaluation after **200 completed rollout batches** |
| Training | **5,357 archived attempts**, including 5,356 with agent traces and one with outcome/log metadata only | Complete generation-policy window around batches 199/200; **exact batch membership is unknown** |

## What “step 200” means here

Training uses zero-based `rollout_id` values. The 200th completed batch is `199`; the literal logged batch `200` is the next batch. Evaluations run every ten batches, so there is an evaluation snapshot `199`, not `200`.

The evaluation assignment was reconstructed from the serialized evaluation window between snapshot exports. All 445 attempts match the expected 89 tasks × 5, the logged **112/445 successes (25.1685%)**, and all **13 infrastructure failures**. The attempts ran from `2026-12-15T01:18:40.961705Z` through `2026-12-15T02:59:10.389402Z`. Individual original trace files do not embed the evaluation snapshot number.

The training portion includes every archived episode whose recorded generation-version interval intersects **164–171**, plus the single unversioned attempt that finished during that publication window. Version 164 was published after batch 193; version 170 after batch 199; version 171 after batch 200. The interval covers the staleness window relevant to batches 199/200 and generation immediately after those updates. Complete episodes are retained even when their generation spans versions outside the interval.

**This is not the exact set of episodes consumed by training batch 200.** Per-sample ownership auditing and rollout tensor dumps were disabled in this run. Consequently, archived episodes may have been consumed by nearby batches, filtered, or unused. Every training record explicitly says `training_membership=unknown`. Policy versions and archive timing do not establish consumption.

`candidate_batch_199` and `candidate_batch_200` in the index mean only that an individual episode is compatible with basic version, completion-time, length, loss-mask, and infrastructure checks. Group selection and group-level staleness can still exclude it. These flags are not evidence of training membership, and their reward averages must not be presented as the reward of the actual training batch.

## Trace contents

The text export preserves all recorded actor contexts and responses, Harbor messages and reasoning, commands, tool observations, compactions, model-call metadata and policy versions, recorded final messages, trial results, and available verifier/trial/exception logs. Long outputs and repeated contexts are not shortened by this exporter. Any truncation already performed during the rollout remains visible.

Dense token IDs, per-token masks/log probabilities, critic token buffers, duplicate terminal pane captures, binary artifacts, sandbox filesystems, and standalone runtime configuration files are omitted. This is a complete behavioral-text export within the stated scope, not a replayable training tensor batch. Recognized credential-like values, including benchmark dummy credentials, are replaced with explicit markers; counts are recorded per attempt. This includes truncated PEM key fragments and standalone private-key headers in benchmark fixtures. The unmodified source archives remain on Modal.

The data file contains one JSON object per attempt. The compressed CSV index gives its role, task, outcome, timestamps, policy-version range, selection basis, and exact line number in the data file. Source-file hashes and selection provenance are retained in every JSON record.

## Download and inspect

```bash
gh release download run021-step200 -R nanjiangwill/EasyPPO -D run021-step200
cd run021-step200
sha256sum -c SHA256SUMS
```

The reader requires Python and the `zstd` command (`sudo apt install zstd` on Ubuntu or `brew install zstd` on macOS). List episodes by role or task:

```bash
python3 read_trace.py --role eval --limit 10
python3 read_trace.py --role train --limit 10
python3 read_trace.py --task sanitize-git-repo
```

Copy an exact trial ID from the index and render its complete trace:

```bash
python3 read_trace.py --trial 'TRIAL_ID_FROM_INDEX' --output trace.md
```

`--view actions` shows the Harbor action history; `--view model` shows actor contexts and responses. The default shows both, with metadata and logs. `--json` returns the complete exported JSON record. The reader does not truncate text.

## Verification

All 5,802 records are unique and match the selected source inventory. Original result and EasyPPO trajectory hashes were verified during export. Every compressed part was decompressed and checked against its index, selected metadata, segment/call counts, source hashes, and recorded text byte count. The final asset concatenates 24 complete Zstandard frames; standard `zstd -dc` and the reader process all frames. `SHA256SUMS` covers every release asset other than itself.

The manifest is the machine-readable source for counts, scope, exclusions, source revision, compression, and checksums. The release also includes `weight-versions.csv` with the relevant publication times.
