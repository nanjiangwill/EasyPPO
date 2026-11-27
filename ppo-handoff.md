# Terminal PPO on Modal observations and questions for the repo author

Status as of 2026-11-27. Reviewed `miles` commit: [`137d57f76`](https://github.com/EasyPPO/EasyPPO/commit/137d57f763c65671a38a636e2dcc14aca03c71d0). A fresh fetch found no newer `origin/miles` commit. This branch adds this discussion document only.

**The unresolved decision is how to train on valid full-detach histories that exceed the critic packing limit while preserving the intended experiment.** The most recent training run is stopped. A local filtering workaround prevents the exception, but changes sample selection. It has never been used for training, is not included in this branch, and should not be treated as an agreed algorithmic fix.

## Experiment and current state

The intended experiment is Qwen3.5-9B asynchronous PPO on AgentPick training tasks, evaluated on Terminal-Bench 2.1, starting with `full_detach` and eventually comparing it with `actor-summary`. The authoritative configuration is [the Terminus recipe](examples/easyppo/terminus_ppo.py), [the Modal configuration](modal_launchers/terminal_config.py), and [Claude.md](Claude.md).

The investigated run used:

- Two nodes with eight B200 GPUs each, with normal preemption. Six trainer GPUs shared by actor and critic through offloading, nine rollout GPUs, one evaluation GPU.
- The pinned Qwen3.5-9B base model and converted Megatron checkpoint; 802 prepared training tasks and 89 evaluation tasks.
- 32 prompts × 12 trajectories per training batch; 150 planned batches; the first 30 batches critic-only; four critic updates per batch.
- Separate v2 Volumes for model/data/trial diagnostics and checkpoints/evaluation snapshots. The Modal launcher publishes a checkpoint after each completed batch.

The latest actual run, identified here as **008**, used commit [`ef43481aa`](https://github.com/EasyPPO/EasyPPO/commit/ef43481aa5e0c6be550d98e7c1191d48553137cf). Genuine critic optimizer updates and checkpoint publication were observed. The last complete joint checkpoint is **1**. Collection of rollout **2** then failed with an oversized critic row. The run stopped on 2026-11-26 at 20:51 UTC. It did not reach the actor-training phase or establish completion of the full experiment.

No training has run with the local filtering patch described below. Earlier model-size and recipe changes were separate experiment changes, not evidence that every restart had the same bug.

## Current failure and evidence

The production exception was:

```text
ValueError: Training row of 243638 tokens exceeds --critic-max-tokens-per-gpu=153600
```

It arose in `RolloutExecutor.get()` during training-data conversion, at `_pack_shard_steps` in [train_data_conversion.py](miles/ray/rollout/train_data_conversion.py). This is an explicit packing-limit check. **The exception does not establish that a 243,638-token critic forward/backward actually runs out of B200 memory.** That workload has not yet been profiled through training.

There are three different lengths in this experiment:

| Quantity | Meaning in the reviewed recipe |
|---|---|
| Generated-token budget | 102,400 model-generated tokens across the episode, including summaries. |
| Actor context | At most 32,768 tokens at a time; compaction replaces older actor context with a summary. |
| Full-detach critic history | The chronological input, including prompts, generated tokens and tool/environment observations. Actor compaction does not impose a corresponding bound on this total. |

Commit [`5eb825294`](https://github.com/EasyPPO/EasyPPO/commit/5eb825294) raises the critic packing limit to **184,320** tokens. This is still below the production row of 243,638 tokens. The reviewed `Claude.md` still lists the former 153,600 value; the code is authoritative.

A synthetic integration reproduction on `137d57f76` produced:

```text
exact_history: true
generated_tokens: 102400
largest_actor_segment: 22650
critic_tokens: 294177
critic_budget: 184320
accepted_by_new_trace_validator: true
failure: Training row of 294177 tokens exceeds --critic-max-tokens-per-gpu=184320
```

This uses the repository's mock tokenizer and terminal-agent fixture, not a new Qwen-generated trajectory. Its purpose is to demonstrate that a valid exact history can pass producer validation and still fail real batch conversion under the recipe's limits. The independently observed 243,638-token production row establishes that this is not only a synthetic concern. A runnable reproduction is included at the end of this file.

The relevant source path is:

1. [Terminal trace conversion](agentic_critic/miles_terminal.py), `_samples_from_trace`: requires exact history for full-detach training, but does not bound chronological input length.
2. [Critic construction](miles/ray/rollout/train_data_conversion.py), `_memory_critic_sample`: validates matching actor response tokens/masks and concatenates the explicit critic segments into a full episode.
3. The same file, `_pack_shard_steps`: rejects any individual row larger than its packing budget.
4. [Queue restore](miles/rollout/fully_async_data_buffer.py), `load_state_dict`: the reviewed upstream implementation directly restores completed entries. [Fully async rollout restore](miles/rollout/fully_async_rollout.py) does not regenerate those entries through the new producer validator.

**Resume implication:** fixing only new generation does not address already completed samples in the checkpoint queue. We have not established that the particular offending production row is in checkpoint 1. We have established that restored entries can bypass producer-side checks.

## What the local workaround does and why it is not an agreed solution

The local patch checks exact chronological segment lengths at buffer admission and checkpoint-queue restore. If a draw is too long, it discards that entire draw from both actor and critic training, retains usable sibling draws, and lets other draws fill the fixed-size batch. It shares budget resolution with the packer and emits rejection warnings and W&B counters:

- `sampling/critic_budget_rejected_draws`
- `rollout/fully_async/oversized_critic_draws_filtered`

It neither truncates a retained history nor assigns a fabricated zero reward. Nevertheless, it **excludes otherwise valid long trajectories from the training distribution**. Duration, task difficulty, tool verbosity and outcome could correlate with rejection. The magnitude and direction of the resulting effect have not been measured. Filtering only `full_detach` also changes the data used by that arm of a comparison with `actor-summary`.

The patch passed **340 targeted tests**, including fresh and restored versions of the 294,177-token reproduction, boundary lengths, valid-sibling preservation, batch backfilling and unchanged handling of other critic modes. These tests show that the workaround behaves as implemented. They do not demonstrate unbiased learning, equivalent gradients for the original experiment, or a successful full training run.

The earlier description of this patch as simply “fixed” was too strong. It is a tested crash-avoidance policy with an algorithmic consequence. The patch remains in the development working tree separately from this documentation branch; building from that working tree would include it unless it is removed or explicitly selected. No agreement to use it for the experiment is assumed here.

## Previous failures and what the fixes establish

| Issue | What was observed | Fix or current status | Integrity implications |
|---|---|---|---|
| Sandbox and container setup | Earlier launches encountered task-image failures and a Docker session-keyring quota after repeated launches. | The older Docker path was stress-tested after its runtime fix; the current recipe uses Harbor Modal sandboxes. Task-image failures remain a distinct per-task failure category. | Execution failures must remain distinguishable from genuine task outcomes. Discarding failed draws or scoring failed evaluation trials is itself a policy to review. |
| Storage growth and supervisor lifetime | Excessive diagnostic file creation stressed the earlier storage arrangement. A separate CPU supervisor could tear down GPU work when interrupted. | v2 Volumes, bounded local trial staging, immutable diagnostic archives and GPU-job ownership of sandboxes were adopted. Relevant history includes [`0a13fb746`](https://github.com/EasyPPO/EasyPPO/commit/0a13fb746) and [`c20e12622`](https://github.com/EasyPPO/EasyPPO/commit/c20e12622). | Operational fixes should preserve training samples and checkpoint state. Diagnostic archiving is not permission to discard training-side top-k data. |
| Checkpoint Volume reload race | An audit-log append overlapped a checkpoint-volume reload and raised `FileNotFoundError`. | [`c20e12622`](https://github.com/EasyPPO/EasyPPO/commit/c20e12622) coordinates readers/writers and reloads, commits across nodes, and protects evaluation reads. Included upstream through [`1a0eb3109`](https://github.com/EasyPPO/EasyPPO/commit/1a0eb3109). | Intended to preserve computation while fixing synchronization. Real two-node storage tests and later production checkpoint continuation supplied evidence. |
| Actor values lost after offloading | During critic-only warmup, actor wake-up restored allocations without restoring actor parameter values. Affected run 007 actor checkpoints contained zero weights; subsequent rollout inference became nonsensical. | [`ef43481aa`](https://github.com/EasyPPO/EasyPPO/commit/ef43481aa) restores the canonical actor backup on wake-up. Included upstream. | This was a genuine model-correctness bug. Do not resume affected 007 actor checkpoints. For 008 checkpoint 0, all 403 actor tensors, covering 8,953,803,288 values, matched the base model bitwise, as expected during critic-only warmup. |
| Qwen turn terminators and exact history | Reconstructing conversation prefixes could lose sampled turn-ending tokens, compromising exact critic-history reconstruction. | [`5eb825294`](https://github.com/EasyPPO/EasyPPO/commit/5eb825294) preserves terminators; [`484d592b4`](https://github.com/EasyPPO/EasyPPO/commit/484d592b4) isolates invalid traces. | Restoring token fidelity is a correctness fix. Rejecting malformed traces does not solve the separate issue of valid oversized histories; completed old queues need a deliberate compatibility policy. |
| Exception propagation and teardown | Producer failures could be obscured by secondary errors; cleanup could continue long after training failed; W&B could show a misleading final state. | Changes in `c20e12622` preserve the original failure, cancel pending evaluation on failure and propagate nonzero finish status. [`c220ff056`](https://github.com/EasyPPO/EasyPPO/commit/c220ff056) logs the driver traceback before teardown. | Improves failure visibility and lifecycle behavior. It does not repair already corrupted training data or weights. |
| Evaluation visibility and checkpoint latency | Snapshot visibility can lag between mounts; checkpoint writing is substantial for this model and rollout state. | [`44b296db4`](https://github.com/EasyPPO/EasyPPO/commit/44b296db4) retries visibility and drains concurrent loads. [`33799be97`](https://github.com/EasyPPO/EasyPPO/commit/33799be97) and [`137d57f76`](https://github.com/EasyPPO/EasyPPO/commit/137d57f76) enable/overlap asynchronous checkpoint writing before durable publication. | The reviewed changes have regression coverage. Their complete lifecycle under real preemption has not been validated in a new full training run. |

The run-008 validation demonstrated real critic updates, checkpoint publication, correct checkpoint-0 actor weights and sane inference on all ten rollout/evaluation engines before and after the first checkpoint. It did not establish all future training behavior. The later oversized-row exception was a different failure. Checkpoint 1 has consistent completion markers; the exhaustive actor comparison above was for checkpoint 0, not checkpoint 1.

## Logging and recovery observations

W&B console capture is enabled. Shared mode writes files named `output_<label>.log`; the failed run had a primary uploaded console file of about **119 MB**, and its console API returned captured logs. Four console files were also found on the persistent assets Volume. Thus the logs were not confined to a developer terminal or temporary GPU-container disk.

The fatal packing exception was absent from those W&B console files but retrievable from Modal application logs. In that run, final exception reporting happened after tracking shutdown. The current `c220ff056` change addresses that ordering. It still needs confirmation in the next live failure/smoke scenario.

Per-worker Ray files under `/tmp/ray` are ephemeral; the launcher does not archive that entire directory. Trial diagnostics are archived separately. Hard termination can lose the unflushed diagnostic tail, so W&B and Modal logs should be complemented by a bounded persistent diagnostic strategy if complete worker traces are required.

The saved `generate_rollout/state.pt` for checkpoint 1 is approximately **118.1 GB**. This is an observed artifact size, not proof that its contents are redundant. Top-k rollout records and prefetched samples may be needed for the estimator and faithful recovery. Its entire queue has not been loaded and audited for lengths/exactness in this investigation. Clearing it or removing probability records would require a separate correctness argument.

## Questions for the repo author

### Intended objective and length semantics

1. Is the intended `full_detach` experiment required to retain every otherwise valid trajectory within the generated-token budget, irrespective of chronological critic length?
2. Is `critic_max_tokens_per_gpu` purely a resource/packing limit, or an intended dataset-admission rule? Where should that contract be documented?
3. Was 184,320 chosen from measured Qwen3.5-9B forward/backward memory, a bound on possible histories, or an estimate? Is there an existing validated long-history benchmark we should reproduce?
4. Is a separate chronological-history or environment-output limit intended? If so, what should happen at the boundary: task termination, bootstrapped truncation, changed reward, or something else?
5. Must `full_detach` and `actor-summary` see the same task/trajectory eligibility policy for the intended comparison? What rejection rate, if any, is scientifically acceptable?
6. When infrastructure failures leave fewer than 12 siblings, are current prompt-mean/variance statistics and fixed-size critic mini-batches the intended estimator? Does backfilling from other prompts need additional weighting or accounting?

### Processing complete histories

7. Can a long episode run alone with a larger measured packing budget while preserving the current batch/loss normalization? Are there independent position, kernel or workspace limits beyond the packer?
8. The existing [detached-memory implementation](miles_plugins/models/detached_memory.py) already processes attention segments with detached prefix K/V and carries detached recurrent state. What is the actual peak-memory bottleneck: full-sequence activations, prefix K/V, recurrent state, temporary copies, top-k data, or something else?
9. If further streaming or rematerialization is needed, what reference outputs and gradients should it match? Which segment boundaries must retain versus stop gradients? Resetting history independently per chunk would change `full_detach` semantics.
10. Is context/tensor parallelism a supported alternative for this exact path? Current [Qwen detached attention](miles_plugins/models/qwen3_5_memory.py) explicitly requires context-parallel size 1, so we should not assume a topology change is immediately supported.

### Resume and checkpoint correctness

11. Can checkpoint 1 from run 008 be resumed across the terminator and trace-validation changes, or should it be used only after a queue compatibility audit? How should incompatible completed trajectories be handled without an undocumented sampling change?
12. Which invariants must match between uninterrupted and resumed execution: actor/critic weights, optimizer states, RNG, policy versions/staleness, data-source position, in-flight work and completed queue contents?
13. Is the approximately 118.1 GB rollout state expected at the current prefetch/top-k settings? Which fields can be encoded more compactly without changing probability values, sample identities or future consumption?
14. Are the CPU-offloaded optimizer and asynchronous checkpoint writers isolated from subsequent parameter/optimizer mutations in every supported lifecycle? Which preemption windows should we inject faults into?

### Failure accounting and observability

15. Should infrastructure-failed evaluation trials score zero, be retried, or be reported outside task-quality metrics? The present policy should be agreed independently of the training crash.
16. Which logs must survive hard preemption? Is retaining the driver traceback plus trial archives sufficient, or should we persist bounded per-worker Ray logs as well?
17. What evidence would you consider sufficient before calling the run healthy: critic-only updates, an actor update after warmup, post-update inference, a resumed optimizer step, and/or an evaluation cycle?

## Candidate work from our side and required validation

These are proposals for discussion, not claims of established algorithmic equivalence.

| Candidate work | Assessment | Evidence required before adopting it |
|---|---|---|
| Add history-length, task-ID, generated-token and rejection/failure telemetry without changing sample selection. | Useful diagnosis; should preserve learning behavior if logging remains bounded and side-effect free. | Confirm identical admitted samples and training inputs with instrumentation enabled. |
| Profile complete long histories on B200 and adjust the packing budget if capacity permits. | First candidate that can preserve full trajectories. Raising the limit above one observed failure is not a general bound. | Forward/backward memory and finite gradients at observed lengths and representative longer tails, including optimizer/offload coexistence and value alignment. |
| Reduce memory within the existing detached-memory forward, using state-preserving processing or rematerialization where appropriate. | Potentially correct, but requires model-owner review. Existing segmentation must be understood before adding another scheme. | Reference comparisons of values, losses and gradients; original positions, attention history, recurrent state, masks, detachment boundaries and normalization retained. |
| Audit restored queues before admission using the agreed training contract. | Necessary for reliable resume; detection and disposition are separate decisions. | Old-checkpoint tests covering valid long histories, malformed histories, policy versions, sample identity and unchanged valid-entry order. No silent queue clearing. |
| Introduce a chronological cap, truncate episodes, or reject long draws. | Changes the experiment unless this is already the intended contract. The local rejection patch belongs in this category. | Explicit algorithm agreement, reward/bootstrap semantics, comparable eligibility across critic modes, measured rejection/truncation rates and estimator review. |
| Harden preemption recovery and durable failure logs. | Infrastructure work we can own, retaining the agreed learning computation. | Interrupt at save, commit/reload, weight publication and resume boundaries; verify consistent actor/critic/rollout checkpoints, surfaced errors and no stale inference weights. |

Proposed order: agree on the length/eligibility contract; profile the existing full-history path; implement the smallest change preserving that contract; validate values/gradients and checkpoint recovery; then relaunch. A full run should be observed beyond initial critic warmup success, through the actor-update path and a recovery exercise.

## Validation already completed

- **1,319 targeted regression tests** passed on the reviewed upstream state. The separate oversized-trace reproduction still demonstrated the packing failure. Passing those regressions alone was insufficient for launch readiness.
- **340 targeted tests** passed with the local rejection workaround, including fresh/restore admission and real training-data conversion. This validates that policy's implementation, not the original experiment's statistical equivalence.
- The actor wake-up fix had **149 focused backend regression tests**, a GPU reproduction, and the production checkpoint-0 full actor comparison described above.
- Coordinated Volume reload was exercised on real two-node v2 mounts. A tiny CPU-model resume test matched the next optimizer step; it is not a substitute for a full Qwen resume test.
- Diagnostic test applications were stopped. Training remains stopped.

## Synthetic reproducer on the reviewed upstream commit

Run this as a pytest file with the repository's normal training-image dependencies and repo root on `PYTHONPATH`. The helper imports require the Megatron/training environment, although the trajectory itself is mocked. This test intentionally **passes when it reproduces the current exception**; success here means the bug is demonstrated, not fixed. The configuration is derived from `ScriptArgs` so this is a reproduction at the pinned commit rather than another maintained recipe.

```python
from types import SimpleNamespace

import pytest

from agentic_critic.miles_terminal import _samples_from_trace
from agentic_critic.terminal_env import Completion, TerminalAgent, TerminalConfig
from examples.easyppo.terminus_ppo import ScriptArgs
from miles.ray.rollout.train_data_conversion import build_critic_samples
from miles.utils.types import Sample
from tests.agentic_critic.test_terminal_env import Tokenizer, completion
from tests.fast.ray.rollout.test_memory_critic_minibatches import _executor


@pytest.mark.asyncio
async def test_valid_history_exceeds_critic_budget(monkeypatch):
    tokenizer = Tokenizer()
    config = TerminalConfig(
        max_steps=ScriptArgs.max_steps,
        max_context_tokens=ScriptArgs.max_context_tokens,
        compact_threshold=ScriptArgs.compact_threshold,
        max_new_tokens=ScriptArgs.max_new_tokens,
        summary_tokens=2048,
        max_total_tokens=ScriptArgs.max_total_tokens,
    )

    async def decode(prompt, limit):
        summary = "Summarize progress for a fresh context" in tokenizer.decode(prompt[-1000:])
        suffix = "progress" if summary else "\n```bash\ninspect\n```"
        generated = min(limit, 1024 if summary else 3072)
        padding = generated - len(completion(suffix).tokens)
        if padding < 0:
            return Completion([ord("x")] * limit, [-0.5] * limit, "x" * limit, "length")
        return completion("x" * padding + suffix)

    async def execute(_command, _timeout):
        return {"output": "observation" * 600, "returncode": 0}

    trace = await TerminalAgent(
        tokenizer=tokenizer, decode=decode, execute=execute, config=config
    ).run_async("task")
    assert trace.critic_memory_exact
    assert trace.generated_tokens <= ScriptArgs.max_total_tokens
    input = SimpleNamespace(
        args=SimpleNamespace(critic_context_mode="full_detach"),
        evaluation=False,
        sample=Sample(index=0, rollout_id=0, group_index=0, prompt="task"),
        state=SimpleNamespace(tokenizer=tokenizer),
    )
    samples = _samples_from_trace(
        input, trace, "/synthetic-trial", {}, "terminus-2", {}, 1.0, {}, 0
    ).samples
    assert max(len(sample.tokens) for sample in samples) <= ScriptArgs.max_context_tokens
    critic, _ = build_critic_samples(samples, context_mode="full_detach")
    assert max(len(sample.tokens) for sample in critic) > ScriptArgs.critic_max_tokens_per_gpu
    executor = _executor(
        monkeypatch, mode="full_detach", dp_size=1, balance=False,
        samples=samples, num_groups=1, fanout=1, critic_steps=1,
    )
    executor.args.num_critic_only_steps = 30
    executor.args.max_tokens_per_gpu = ScriptArgs.max_tokens_per_gpu
    executor.args.critic_max_tokens_per_gpu = ScriptArgs.critic_max_tokens_per_gpu
    with pytest.raises(ValueError, match="exceeds --critic-max-tokens-per-gpu"):
        await executor.get(0)
```
