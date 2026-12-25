# Run024 step 119 rollout and evaluation traces

**[Download the complete compressed bundle](https://github.com/nanjiangwill/EasyPPO/releases/tag/run024-step119)** · [Manifest](manifest.json) · [W&B run](https://forge.coreweave.com/wandb/nan-playground/miles-terminus_ppo/runs/tb21-9b-full-detach-024)

Run: `tb21-9b-full-detach-024`, Qwen3.5-9B, asynchronous terminal training, `full_detach`. This package contains **3,591 complete behavioral-text records**, compressed to **151.1 MB** from 1.97 GB of text. No episodes were sampled or selected by reward.

| Portion | Coverage | Association with step 119 |
|---|---|---|
| Evaluation | **267 attempts**, 89 tasks × 3 | All attempts for evaluation snapshot **119** |
| Training rollout | **3,324 attempts** | Every archived episode whose generation-version interval overlaps **84–90**; exact training-batch membership was not recorded |

## Scope and step numbering

Here, step 119 means the literal zero-based `rollout_id=119`, the 120th completed rollout batch. The evaluation uses snapshot 119. It is not an evaluation of step 118 or of the latest checkpoint.

Evaluation is serialized against a single evaluation backend. The 267 attempts were assigned using the interval between the completion of evaluation 109 and evaluation 119, then independently checked against all 89 task multiplicities, **76 raw successes / 267 = 28.4644%**, **72 submitted successes / 267**, and the logged infrastructure failures (**two RuntimeError and one VerifierTimeoutError**). Three AgentTimeoutError outcomes are also included. Every evaluation attempt has an archived agent trace, including partial traces for failed attempts.

The evaluation attempts began at `2026-12-22T14:06:36.232450Z` and the last finished at `2026-12-22T16:18:02.946287Z`. The original trace files do not embed the snapshot number; this assignment is reconstructed from the serialized evaluation window and verified aggregate metrics. Evaluation duration includes queueing behind earlier evaluation work, so subtracting duration from completion time would produce an incorrect trial-selection window.

Training batch 119 selected data while policy version **89** was current. With maximum staleness **5**, versions **84–89** cover its allowable generation window. The export also includes generation with version **90**, published after update 119, matching the broad before/after policy-window coverage used in earlier bundles. [Policy publication timestamps](weight-versions.csv) are recorded in the training controller's events. Complete episodes are retained when they span outside the selected version interval. No unversioned attempts finished in the corresponding publication-time window.

**The training portion is not the exact set of episodes consumed by batch 119.** `enable_sample_ownership_checker=false`, `save_debug_rollout_data=null`, and `dump_details=null` were recorded for this run. Archived episodes may have been used by nearby batches, filtered, or unused. Every training record therefore has `training_membership=unknown`; policy versions and timing do not prove consumption.

The index's `candidate_batch_119` field identifies **1,284 individual episodes** compatible with basic version, finish-time, critic-length, loss-mask, and infrastructure checks. It is only an upper-bound candidate set. Group-level filtering and random buffer selection are not recoverable from these records. Do not treat this candidate set, the whole export, or either set's reward average as the actual training batch.

## Contents and compression

The export retains all recorded actor contexts and responses decoded using the run's tokenizer; Harbor conversation messages, reasoning, commands, observations and compactions; model-call metadata and policy versions; final messages; outcomes; and available verifier, trial and exception logs. Long outputs and repeated contexts are not shortened. Any truncation already performed during rollout remains visible.

As in the previous bundles, dense token IDs, per-token masks/log probabilities, critic token buffers, duplicate terminal-pane captures, binary artifacts, sandbox filesystems and standalone runtime configuration files are omitted. This is a complete behavioral-text export within the scope above, not a replayable training tensor batch. Recognized credential-like values and private-key fragments, including benchmark dummy credentials, are replaced with explicit markers. Counts are included per record. Original archives remain on Modal.

The data asset contains one JSON object per attempt. Its compressed CSV index identifies role, task, timestamps, outcome, policy versions, selection basis, source archive and the exact line number. Every record includes source-file byte counts and SHA-256 hashes.

## Download and read

```bash
gh release download run024-step119 -R nanjiangwill/EasyPPO -D run024-step119
cd run024-step119
sha256sum -c SHA256SUMS
```

The reader uses Python's standard library and the `zstd` command (`sudo apt install zstd` on Ubuntu, or `brew install zstd` on macOS).

```bash
python3 read_trace.py --role eval --limit 10
python3 read_trace.py --role train --limit 10
python3 read_trace.py --task TASK_NAME
python3 read_trace.py --trial 'TRIAL_ID_FROM_INDEX' --output trace.md
```

`--view actions` renders the Harbor action history; `--view model` renders actor contexts and responses. The default includes both plus metadata and logs. `--json` returns the entire exported JSON record. The reader does not truncate text.

## Verification and provenance

All **9,000 frozen source archives** were scanned: 6,989 training and 2,011 evaluation shards. All selected records have unique trial IDs. Original result and EasyPPO trajectory hashes were checked during export. Every compressed part was decompressed and validated against the selected inventory, index, segment/call counts, source hashes and recorded text byte count.

The final file concatenates 24 complete Zstandard frames. Standard `zstd -dc` and the supplied reader process all frames; individual episodes are not split between frames. `SHA256SUMS` covers every release asset except itself. The [manifest](manifest.json) is authoritative for counts, compression, checksums and scope.

Training source commit: `f7693c07c829d6d635bec198159344b67dbd4201`. This export does not modify or resume training.
