# Run019 training rollout traces

One complete episode associated with each requested training step: **40, 60, and 80**, from `tb21-9b-full-detach-019` (Qwen3.5-9B, async PPO, `full_detach`). Step numbers are the zero-based training `rollout_id` values. These are training traces; asynchronous generation finished before the step that selected them.

**[Download all three traces](../training-traces.tar.gz)** · [SHA-256 checksum](../training-traces.sha256) · [W&B run](https://forge.coreweave.com/wandb/nan-playground/miles-terminus_ppo/runs/tb21-9b-full-detach-019)

| Training step | Read the complete trace | Training reward | Exit | Actor segments | Generated tokens |
|---|---|---:|---|---:|---:|
| 40 | [Sudoku image → solved grid](step-40/trace.md) | 0 | TurnLimit | 8 | 57,341 |
| 60 | [QEMU networking and SSH reverse tunnel](step-60/trace.md) | 0 | Submitted | 1 | 3,390 |
| 80 | [Public Git server over HTTP and git protocol](step-80/trace.md) | 0 | TurnLimit | 4 | 24,851 |

The selection rule was fixed before opening the full traces: take the **first sample logged after buffer selection** for each requested batch. All three happen to have training reward 0. They are examples for inspecting behavior, not a random or representative estimate of training performance.

Steps 40 and 80 reached the turn limit without submitting, and their archived verifier reward is absent. The training adapter assigns unsubmitted Terminus episodes reward 0. Step 60 submitted and has verifier reward 0. The run had `filter_truncated_in_actor_loss=False`, so the turn-limited examples were not excluded by that actor-loss filter.

## What is included

Each `step-*/trace.md` contains the task prompt, every actor segment's complete decoded context and response stream, and verifier output where recorded. Compaction can repeat earlier context in later segments; it is preserved.

Each `step-*/trial/` contains **all original archived files for that episode**, with unchanged payload bytes: EasyPPO and Harbor trajectory JSON, terminal pane capture, trial/result/configuration records, artifact manifest, and verifier files where present. The EasyPPO JSON retains token IDs, loss masks, call records, log probabilities, and critic history as originally archived. There are 26 original files in total.

- [samples.csv](samples.csv): three-row index with trial identifiers, timestamps, outcomes and source paths.
- [provenance.json](provenance.json): original selected-sample log lines, relevant runtime settings, and completed actor/critic update events.
- [match-validation.json](match-validation.json): archive scan counts and unique matches.
- [source-files.json](source-files.json): per-file source archive/member, byte count, and SHA-256.
- [summary.json](summary.json): machine-readable episode summaries.

## How the step association was recovered

This run did not enable per-sample ownership auditing or rollout tensor dumps. The association is therefore **reconstructed from the selected-sample logs**, not established by a persisted per-sample consumption ID.

For each step, the exporter took the `First rollout sample` line immediately before that batch's rollout metrics. It searched a frozen inventory of all **9,477 training archive shards**, decoded candidate first-segment responses with the run's tokenizer, and reproduced the logger's escaped prompt-plus-response text. Each step had exactly one match to both the complete 512-character logged prefix and full character count: 48,098 / 16,521 / 51,556 for steps 40 / 60 / 80. The scan checked 444 candidate traces with matching task-name prefixes.

The exporter also checked the exact task name, effective training reward, completion before selection, nonempty actor loss masks, and successful actor/critic completion events for each requested batch. Runtime settings show no post-selection sample filter and no truncated-episode actor-loss filter. This supports the training-step association, with the explicit limitation that preview-plus-length matching is not a cryptographic sample identity.

The authoritative source behavior is in [buffer selection logging](../miles/rollout/fully_async_rollout.py), [preview formatting](../miles/rollout/generate_utils/sample_utils.py), [terminal sample/reward construction](../agentic_critic/miles_terminal.py), and [trace serialization](../agentic_critic/terminal_env.py). Runtime source and model revisions are recorded in `provenance.json`.

## Download and inspect locally

```bash
sha256sum -c training-traces.sha256
tar -xzf training-traces.tar.gz
```

The archive expands to `training-traces/`. Start with `step-40/trace.md`, `step-60/trace.md`, and `step-80/trace.md`.
