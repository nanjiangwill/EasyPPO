# Terminal PPO repetition regression investigation

**Status: stopped. Updated November 29, 2026, UTC.** This report concerns Qwen3.5-9B Terminus-2 asynchronous PPO, run `tb21-9b-full-detach-2n-b200-012`, with the `full_detach` critic. It records the observed regression, the trace evidence, plausible mechanisms, and a proposed investigation. It is intended for the repository author and experiment reviewers.

**Evaluation developed substantial repetitive generation as actor training progressed.** Evaluation repetition increased from **6.91% at rollout 29 to 65.12% at rollout 79**, while evaluation success decreased from **101/445 to 48/445 trials**. The earlier trace audit found repeated paragraphs inside individual model completions, including completions that exhausted their output budget. Training repetition also increased later, reaching **10.93% at rollout 79**. These observations justify investigating model behavior; they do not yet identify a particular loss implementation, sampling setting, or inference path as the cause.

The final operational failure was separate: the GPU function reached its configured **86,400-second timeout**. It stopped at **2026-11-29 17:57:36 UTC**, before the subsequent user stop request. The remaining **52 task sandboxes** were terminated at approximately **19:26 UTC**. Both run-owned apps are stopped, with zero active tasks or sandboxes. The latest published complete joint checkpoint is **82**. No training was relaunched for this investigation.

## Run identity and evidence scope

| Item | Value |
|---|---|
| Experiment | Qwen3.5-9B, Terminus-2, AgentPick training, Terminal-Bench 2.1 evaluation |
| W&B | [Run 012](https://forge.coreweave.com/wandb/nan-playground/miles-terminus_ppo/runs/tb21-9b-full-detach-2n-b200-012) |
| Executed source | [`4bc315712c1c05ddf3ba751accd684caac0a4325`](https://github.com/nanjiangwill/EasyPPO/commit/4bc315712c1c05ddf3ba751accd684caac0a4325) |
| Upstream base used by the final attempt | [`43af3e509`](https://github.com/nanjiangwill/EasyPPO/commit/43af3e509acf333d39a159a69920391b9d4ebb29), asynchronous rollout checkpoint serialization |
| Local changes on that base | Allocator split limit of 512 MiB; documentation/test alignment with the 204,800-token critic budget; expose the existing evaluation interval through the launch CLI |
| Final attempt | Started November 28 around 17:51 UTC; resumed the same run from joint checkpoint 33 |
| Evaluation cadence change | 15 to 5 rollout batches on that resume; decoding settings and training objective remained unchanged |
| Latest durable training state | Joint checkpoint 82; actor, critic and rollout state present |
| Last observed optimizer records | Actor step 82; critic step 335, belonging to in-flight rollout 83 |
| Last completed evaluation | Rollout 79 |
| W&B terminal state | `crashed`, following the function timeout |

The source links in this report refer to the executed revision, not a moving branch. Earlier findings concerning run 008 and its packing failure are historical context; they must not be substituted for run 012's configuration or outcome. See the [earlier handoff](https://github.com/nanjiangwill/EasyPPO/blob/ppo-handoff/ppo-handoff.md) and [author response](https://github.com/dyxg/EasyPPO_fork/blob/docs/terminus-ppo-handoff/docs/examples/terminus-ppo-handoff-response.md).

The complete checkpoint marker selects 82 even though later critic metrics exist. Actor and critic updates from an incomplete next batch are not a new joint checkpoint. Resume should follow the joint marker, rather than the highest W&B step or an independently advanced actor/critic tracker.

## Experiment configuration

These are the settings used by this run, not proposed defaults. The owners are the [Terminus recipe](https://github.com/nanjiangwill/EasyPPO/blob/4bc315712c1c05ddf3ba751accd684caac0a4325/examples/easyppo/terminus_ppo.py), [shared recipe](https://github.com/nanjiangwill/EasyPPO/blob/4bc315712c1c05ddf3ba751accd684caac0a4325/examples/easyppo/async_ppo.py), and saved W&B configuration.

| Area | Observed configuration |
|---|---|
| Model | `Qwen/Qwen3.5-9B`, revision `c202236235762e1c871ad0ccb60c8ee5ba337b9a` |
| Hardware | Two nodes × eight B200 GPUs, normal preemption; six trainer GPUs shared by actor/critic, eight rollout GPUs, two dedicated eval GPUs |
| Training data | 802 prepared AgentPick tasks, data revision `e2215165c` |
| Evaluation | 89 TB2.1 tasks × five draws = 445 trials per completed point |
| Logical training batch | 32 prompts × 12 trajectories = 384 admitted trajectories; partial groups can be backfilled |
| Update schedule | 150 planned rollout batches; first 30 critic-only; four critic optimizer updates per batch, then one actor update per batch after warmup |
| Actor objective | Score centering with PPO critic advantages, top-32 candidates, sampled rollout log probabilities, TIS clipped at 2 |
| Learning rates | Actor `3e-6`; critic `5e-6` |
| Regularization | `entropy_coef=0`, `kl_coef=0`, `use_kl_loss=false`, `kl_loss_coef=0` |
| Critic weighting | Return-STD floor `0.5/sqrt(12) ≈ 0.1443375673`; actor prompt-mean subtraction disabled |
| Critic context and admission | `full_detach`; complete chronological history capped at 204,800 tokens for training admission |
| Microbatch budgets | Actor 122,880 input tokens; critic 204,800 |
| Training decoding | Temperature 1.0, top-p 1.0, top-k -1; top-32 collection is an estimator side channel, not top-k=32 sampling |
| Evaluation decoding | Temperature 0.7, top-p 0.95, top-k -1 |
| Agent protocol | Terminus-2 XML, thinking enabled, 120-step limit |
| Context and generation | 32,768 context tokens; up to 8,192 generated tokens per action; 102,400 generated tokens per episode including summaries |
| Compaction | Summary compaction at 16,384 context tokens; up to 2,048 generated summary tokens |
| Async rollout | Maximum weight staleness 4 updates; finished-group buffer capacity four batches |
| Evaluation concurrency | 64 trials per eval GPU, 128 total; dedicated eval engines pin an exported actor snapshot |
| Checkpointing | Save each completed batch, retain three complete joint checkpoints; asynchronous writers with publication barriers |
| Infrastructure | Separate v2 Volumes for assets/trial archives and training checkpoints/eval snapshots; 64 CPUs and 1,024 GiB RAM per GPU node |

The initial baseline evaluation was interrupted in an earlier attempt. Completed evaluations 14 and 29 are useful pre-actor-update comparisons because they lie within the critic-only phase. They are not a claim that the original baseline evaluation resumed automatically. The later actor updates begin at rollout 30.

## What the repetition metric actually measures

The logged metric is implemented in [`_compute_metrics_from_samples`](https://github.com/nanjiangwill/EasyPPO/blob/4bc315712c1c05ddf3ba751accd684caac0a4325/miles/ray/rollout/metrics.py#L141):

```python
repetition_frac = mean(int(has_repetition(sample.response)) for sample in samples)
```

[`has_repetition`](https://github.com/nanjiangwill/EasyPPO/blob/4bc315712c1c05ddf3ba751accd684caac0a4325/miles/utils/metric_utils.py#L141) examines 10,000-character windows, normally at a 5,000-character stride. It widens the stride for long text to bound the scan at 32 windows and includes the final suffix. A window is flagged when its UTF-8 uncompressed byte length divided by its zlib-compressed length exceeds 10. Text shorter than 10,000 characters cannot trigger this detector.

There are four important consequences:

1. **The denominator is segments, not episodes or tokens.** A compacted episode may contribute several samples, and therefore several votes. A 65% value does not mean that 65% of generated tokens repeat or that 65% of tasks fail.
2. **The response includes masked context.** [`_samples_from_trace`](https://github.com/nanjiangwill/EasyPPO/blob/4bc315712c1c05ddf3ba751accd684caac0a4325/agentic_critic/miles_terminal.py#L368) decodes the entire response suffix. [`TerminalTrace.record`](https://github.com/nanjiangwill/EasyPPO/blob/4bc315712c1c05ddf3ba751accd684caac0a4325/agentic_critic/terminal_env.py#L220) and `append_context` include terminal observations and template/context gaps with loss mask zero. The metric does not apply that mask.
3. **Compression is a heuristic.** Long repetitive code, generated test fixtures, repeated shell output and repetitive model prose can all trigger it. A short loop can be missed. A flag alone does not prove defective reasoning.
4. **Filtering text changes window placement.** Assistant-only and full-transcript flags need not be subsets of each other. Removing environment text can expose an assistant loop to a 10,000-character window, while full-transcript text can have its own repetitive window.

Evaluation reward has a different denominator: the implementation deduplicates compacted segments back to the original draw before averaging rewards. `eval/tb21` is mean success across 445 trials, equivalent to the average of the five draws per task here. It is **not pass@5**. Infrastructure-failed eval trials count as zero under the agreed experiment policy and also have separate failure counters.

## Complete evaluation trend

The following table includes all twelve completed evaluation points returned by the final W&B history query. Training repetition is the metric at the same rollout index; async training draws can come from older policy versions, so it is not a controlled comparison of identical policies and prompts.

| Rollout | Eval repetition | Training repetition | Eval successes | Eval success rate | Mean generated tokens per eval episode | Eval infra failures |
|---:|---:|---:|---:|---:|---:|---:|
| 14 | 6.38% | 0.34% | 90 / 445 | 20.22% | 35,327 | 0 |
| 29 | 6.91% | 1.38% | 101 / 445 | 22.70% | 36,545 | 0 |
| 34 | 5.51% | 0.66% | 94 / 445 | 21.12% | 36,438 | 1 |
| 39 | 6.27% | 0.74% | 98 / 445 | 22.02% | 37,670 | 0 |
| 44 | 7.99% | 0.77% | 88 / 445 | 19.78% | 38,641 | 0 |
| 49 | 15.34% | 0.63% | 92 / 445 | 20.67% | 38,503 | 5 |
| 54 | 22.42% | 1.25% | 83 / 445 | 18.65% | 42,273 | 1 |
| 59 | 29.53% | 0.35% | 72 / 445 | 16.18% | 48,834 | 0 |
| 64 | 32.93% | 0.93% | 56 / 445 | 12.58% | 51,070 | 0 |
| 69 | 36.67% | 2.16% | 64 / 445 | 14.38% | 58,586 | 0 |
| 74 | 51.96% | 2.62% | 67 / 445 | 15.06% | 69,988 | 0 |
| 79 | 65.12% | 10.93% | 48 / 445 | 10.79% | 75,752 | 0 |

From rollout 29 to 79, mean generated length grew about **2.07×**, repetition grew about **9.43×**, and success fell by **11.91 percentage points**. Success is noisy and not monotonically decreasing; repetition is consistently increasing across the completed points from 44 onward. The five late evaluations 59–79 reported zero infrastructure failures. Thus, recorded infrastructure failures cannot explain their declining success rates.

The reported eval segment truncation fraction was approximately 75.25% at rollout 29 and 91.60% at rollout 79. That is a segment-weighted status metric, not an independent count of episodes or a count of length-stopped model calls. The trace analysis below measures individual calls separately.

Training eventually shows deterioration too. Segment-weighted repetition across training batches was:

| Rollout range | Logged batches | Training repetition | Mean admitted-episode reward | Logged overlength drops | Logged stale groups filtered |
|---|---:|---:|---:|---:|---:|
| 0–29 | 30 | 0.86% | 33.65% | 76 | 0 |
| 30–44 | 15 | 0.75% | 38.45% | 50 | 265 |
| 45–59 | 15 | 0.65% | 41.68% | 54 | 415 |
| 60–69 | 10 | 1.54% | 42.76% | 8 | 284 |
| 70–83 | 14 | 9.58% | 39.14% | 12 | 379 |

These are sums of the logged interval counters after selecting the latest record per rollout, not a reconstructed rejection probability. Overlength drops count draws; staleness filtering counts groups; their denominators differ. Rollout 83 was collected and critic updates ran, but its joint training checkpoint was not published. Training reward describes admitted AgentPick trajectories and cannot be compared directly with TB2.1 success as a generalization gap of a fixed magnitude.

## Trace audit method

The first audit read **222 archived trajectories**: 74 from the approximate eval-29 window, 71 from the eval-59 window, and 77 from the concurrent training window. The later audit extends this to the final completed evaluation; its results appear below.

Trial archives are immutable `.tar.zst` shards under `archives/train` and `archives/eval` on the assets Volume. Each trajectory contains exact token IDs, response lengths, loss masks, model-call spans and counters in `agent/easyppo-trajectory.json`. The accompanying `result.json` identifies the task and completion/exception status.

For each segment, the audit decoded:

- **Full response:** the last `response_length` token IDs, matching the logged metric's input.
- **Assistant-only response:** those response tokens whose recorded loss mask is one. This includes sampled thinking and summary tokens as well as visible action text.
- **Environment-only response:** tokens whose mask is zero, including inserted context/template content.

The audit applied the same detector to each decoded string. It also decoded each model call independently using its recorded `segment` and `token_span`; a flag there cannot be caused solely by concatenating separate calls or by terminal output. Excerpts were selected from the strongest flagged window, not treated as representative of every completion.

The sampling procedure shuffled eligible archive shards with seed 37 and read whole shards until at least 70 complete archived trajectories were available per cohort. Cohorts use archive modification-time windows, not a direct join to eval IDs embedded in every trial. The first windows were November 28 15:26–17:06 UTC for eval 29, and November 29 05:38–07:08 UTC for eval 59 and concurrent training. A final-window extension uses the eval completion timestamp minus its reported duration, with a one-minute margin.

**This is a diagnostic sample, not a uniform random sample of episodes.** Shards differ in size, completion time can affect inclusion, and training archives include trajectories that might never be admitted to an optimizer batch. The exact W&B training batch was not reconstructed. The sample supports the existence and nature of model loops; the complete W&B series supports the run-wide metric trend. These two types of evidence should not be substituted for one another.

## Trace audit results

| Cohort | Trajectories | Segments | Full-response flags | Assistant-only flags | Environment-only flags | Flagged individual model calls |
|---|---:|---:|---:|---:|---:|---:|
| Eval 29 window | 74 | 347 | 11 / 347 | 4 / 347 = 1.15% | 29 / 347 | 3 / 5,509 |
| Eval 59 window | 71 | 336 | 105 / 336 | 106 / 336 = 31.55% | 18 / 336 | 114 / 4,451 |
| Concurrent training | 77 | 416 | 6 / 416 | 2 / 416 = 0.48% | 20 / 416 | 1 / 6,491 |

At eval 59, **100 of 105 full-response flagged segments were also flagged after retaining assistant tokens alone**. Only five full-response flags disappeared under that transformation. The increase therefore cannot be dismissed as repeated terminal output contaminating the existing metric.

Assistant-only repetition occurred in 4/74 sampled earlier-eval episodes, 40/71 sampled eval-59 episodes, and 2/77 sampled concurrent-training episodes. These are episode-any rates in the diagnostic sample, distinct from the segment fractions above.

Of the 114 flagged individual eval-59 calls, **113 ended with `finish_reason="length"`** and one ended normally. All 114 were action calls, rather than summary calls. Many action calls used all 8,192 permitted tokens. This does not establish that compaction is irrelevant: earlier summaries can condition a later action even when the repetitive completion itself is an action call.

Environment-only flags can outnumber full-response flags because masking changes text adjacency and window boundaries. They are not counts that should be subtracted from full-response flags.

The final extension inspected another **144 trajectories**, bringing the total to **366**. Its archive window was November 29 **15:14:20–16:46:54 UTC**, around the final completed evaluation.

| Cohort | Trajectories | Segments | Full-response flags | Assistant-only flags | Environment-only flags | Flagged individual model calls |
|---|---:|---:|---:|---:|---:|---:|
| Eval 79 window | 70 | 364 | 237 / 364 | 237 / 364 = 65.11% | 5 / 364 | 320 / 2,890 |
| Concurrent late training | 74 | 315 | 47 / 315 | 52 / 315 = 16.51% | 5 / 315 | 53 / 3,011 |

In the final eval sample, **63/70 episodes** contained an assistant-only flag. Of 237 full-response flags, **233** also flagged on assistant-only text. **319/320** repetitive individual calls ended by length, and all 320 were action calls. Terminal-output contamination cannot account for most of this late signal.

In the late training sample, **31/74 episodes** contained an assistant-only flag; 46/53 repetitive calls ended by length, while seven ended normally. Recorded training call spans included policy versions **50 and 51**. Eval traces omit that training staleness metadata; the eval cohort is identified from the evaluation window and snapshot-dispatch evidence. This sample demonstrates loops in training generation as well as eval. Its raw archived trajectories are not the exact admitted batch behind the 10.93% W&B point.

## Concrete examples

The excerpts below are model outputs from recorded calls. Call indices are zero-based. Task names identify the original benchmark tasks.

### Model extraction with ReLU logits

In the eval-59 sample, `terminal-bench/model-extraction-relu-logits` had seven flagged calls among 34 calls. Call 5 generated 8,192 tokens and ended by length. A repeated passage included:

> The issue is that I don't know the mask. But maybe I can estimate the mask from the gradients.
>
> Let me try a different approach: use the fact that the mask is binary to estimate it from the gradients.

The same reasoning sequence reappears repeatedly in the completion. The strongest 10,000-character window had a compression ratio of about 13.72. The episode generated **102,400 tokens**, performed 19 commands, and ended with `EpisodeTokenLimit`. This is model-generated circular reasoning consuming the episode budget.

### Installing Windows 3.11

In `terminal-bench/install-windows-3.11`, call 44 generated 8,192 tokens and ended by length. The completion repeatedly asserted that the VM and VNC were ready, then returned to the same unresolved question about the desktop:

> Let me try to:
> 1. Check if the VM is at the boot menu
> 2. If so, boot into the Windows 3.11 image
> 3. Check if the VM is at the Windows 3.11 desktop

The sampled compression window repeated the sentence beginning “Actually, I think the task is already complete” 19 times. The episode had three flagged calls, generated **80,850 tokens**, and ended with `TurnLimit`. Repetition reflects stalled progress despite continued output.

### Multi source data merger

In `terminal-bench/multi-source-data-merger`, call 27 repeatedly revisited how pandas merge suffixes affect `name_a` and `name_b`. It generated 8,192 tokens and ended by length. The episode nevertheless eventually submitted and received verifier reward **1.0**.

This counterexample matters: a repetitive episode can still succeed. The evidence supports wasted generation and increased failure risk in aggregate, not a rule that every flagged episode is a failed task.

### Earlier baseline and benign repetitive content

Earlier eval traces already contained occasional loops. A `constraints-scheduling` completion repeated a Friday availability line 124 times within the selected 10,000-character window and hit its 8,192-token limit. The issue was not wholly absent before actor training.

The concurrent-training sample's single flagged call included a very long parentheses string and repeated editing commands in a software-engineering task; it ended normally. Some highly compressible output is task content, so automatic flags need contextual interpretation. The later eval examples include extended repeated prose within individual calls, which is stronger evidence of pathological generation than compressibility alone.

### Final eval and training examples

In the eval-79 window, `terminal-bench/prove-plus-comm` had eight flagged calls. One completion repeatedly printed alternative Coq proofs, followed by “This should work. Let me try it,” then returned to another version of the same proof. The episode generated **81,149 tokens** while issuing **13 commands**. This illustrates that large token use need not correspond to many executed actions.

The concurrent training task `tw_485539` had four flagged calls. One repeatedly revisited whether output from `curl http://localhost:8080/` had appeared, with passages such as “Let me wait for the output,” without advancing the reasoning in that completion. The episode generated **76,897 tokens**, eventually submitted, and received reward **1.0**. This is direct evidence that the late behavior is not confined to the dedicated evaluation path.

## Why training and evaluation can differ

Several differences are established by source and configuration. Their causal contributions have not been isolated.

**Different decoding distributions.** Training is unfiltered temperature-one sampling; evaluation uses temperature 0.7 and top-p 0.95. A policy can behave differently under those settings. The training top-32 records are candidate probabilities for score centering; they do not make training top-k-32 decoding. Lower-temperature/nucleus decoding is a plausible amplifier of repetitive behavior, but a same-checkpoint comparison is required to measure that effect.

**Different tasks and selection.** Training uses AgentPick and evaluation uses TB2.1. Training metrics are computed after admission, infrastructure handling and staleness filtering. Training excludes full histories exceeding the critic budget, whereas eval does not apply that training admission rule. Async completion and filtering can change the task/length mix. Logging only admitted draws can conceal behavior in rejected or unconsumed trajectories.

**Different policy ages.** Training can consume draws up to four weight versions old. Eval loads a fixed actor snapshot and reports against its rollout index after the evaluation completes. Wall-clock alignment alone does not match policies. The observed eval latency is roughly 1.5–1.8 hours, so the latest training point at the moment an eval arrives may be several updates newer.

**Different weighting in the metric.** Long episodes with more compactions contribute more segments. Length growth can amplify a segment-weighted repetition rate even if the fraction of affected episodes changes less. The sampled per-call and episode-any diagnostics are intended to expose that distinction.

These differences can explain part of the initial gap. They do not by themselves establish a cause for the large worsening over successive evaluations with the same configured eval sampling and task set. Training repetition increasing later also makes an exclusively eval-specific explanation insufficient without further evidence.

## Potential causes and tests that distinguish them

### Policy drift under the actor objective

This is a leading interpretation of the timing, not a confirmed implementation defect. The actor begins updating after the 30-batch warmup; early evaluations remain around 5–8% repetition, followed by sustained growth from rollout 44 onward. Generated length grows, eval success weakens, and training repetition eventually grows too.

The recipe uses a score-centering actor loss with PPO advantages, rather than assuming every safeguard of a conventional clipped-PPO actor objective. Reference KL and entropy regularization are disabled. Those settings allow changes in the policy without a penalty specifically tied to distance from the initial model or low entropy. They are deliberate recipe choices; their presence is not proof that the implementation is wrong.

Useful measurements are entropy, top-one probability, reference-model divergence on fixed prompts, and the advantage/gradient contributions of repetitive spans. The logged `train/train_rollout_kl` compares the current policy to the rollout policy on sampled tokens. A small value does **not** demonstrate small cumulative drift from the base model. Likewise, high top-32 probability mass is not an entropy measurement and does not identify whether one token dominates.

### Credit assignment and length weighting

Binary episode rewards are used with long, compacted trajectories and a full-history critic. Repetition in a successful episode can share credit with useful actions; the data-merger example shows that success and loops can coexist. Conversely, an inaccurate critic can assign locally favorable advantages to unproductive continuations even when the final result is poor. Neither mechanism has been demonstrated by the current trace-only audit.

Inspect the recorded token spans, masks, returns, values, and advantages for successful/failed repetitive and nonrepetitive trajectories. Trace which tokens actually contribute to the score-centering update, including summaries and length-limited turns. Verify the intended reduction across variable-length segments and episodes before changing weights, masking or rewards. The configured return-STD floor and disabled prompt-mean subtraction should be reviewed as part of that intended objective, not silently replaced.

### Decoding sensitivity

The eval sampling settings can make an evolving policy's high-probability continuations more dominant. A controlled comparison should hold the checkpoint, task subset, prompt rendering, limits and infrastructure fixed while changing only `(temperature, top_p)` from `(0.7, 0.95)` to `(1.0, 1.0)`.

A large reduction in loops under training-like decoding would demonstrate sensitivity, not automatically establish that the evaluation settings are incorrect. Evaluate both success and cost. Changing the reported benchmark decoding just to lower repetition would redefine the comparison.

### Summary compaction and agent continuation

Compaction replaces actor context with the original task and a visible summary; thinking remains part of the recorded generation. A bad summary or repeated unresolved plan could seed recurring loops. Length-limited thinking can also leave the agent without a usable visible action, consuming budget before recovery.

Measure loop onset relative to compaction, summary content, format errors and prior length stops. Replay selected contexts with the same policy before and after the original summary boundary. The sampled eval-59 repetitive calls are all actions, so there is no evidence that summary calls alone account for the flags. Disabling compaction globally would change context semantics and should be a separate experiment.

### Selection bias and asynchronous policy age

The training metric may underrepresent slow, stale, very long, failed or unconsumed trajectories. The original audit found only 27 logged overlength drops across batches 55–63 against 3,456 admitted trajectories, so overlength filtering alone is not an established explanation for the full gap. This is a comparison of counts, not a measured candidate rejection rate. Staleness drops, missing draws and archive-to-batch membership require their own accounting.

Build an episode-level join from generation to admission and consumption. Record task ID, prompt/draw ID, generation versions, completion time, history length, reward, loop flags and disposition. Compare pre-admission and post-admission distributions without changing which samples are selected.

### Eval weight loading or numerical execution differences

Training rollout engines receive live weight publications; eval engines load exported HF snapshots. [`_pin_fleet`](https://github.com/nanjiangwill/EasyPPO/blob/4bc315712c1c05ddf3ba751accd684caac0a4325/miles/ray/rollout/eval_fleet.py#L126) loads every eval engine and verifies its advertised weight version. Successful version checks and exports reduce the likelihood of a simple stale-engine mix, but do not prove equality of every parameter or log probability.

Compare the exact same checkpoint through live publication and disk loading on matching engines, with identical tokenized prompts, decoding parameters, cache state and dtype. Check selected-token log probabilities or logits with justified numerical tolerances, along with targeted parameter hashes where feasible. Include Qwen3.5 dense and recurrent/linear-attention state, model-specific configuration, tokenizer IDs and chat template. No matched-path numerical comparison for the degraded checkpoints has been completed here.

### Infrastructure and metric artifacts

Masked terminal output and segment weighting explain why the headline metric is not a pure model-loop rate. They do not explain away the assistant-only and individual-call evidence. Zero reported infra failures at late eval points rules out those counted failures as the direct explanation for their low scores; it does not rule out all latency, timeout or environment effects. Agent time limits are not necessarily classified as infrastructure failures, so zero infra count is not the same as zero time-limited episodes.

The separate 24-hour function timeout terminated the allocation. It is not evidence that repetition caused an OOM, that checkpoint files were corrupt, or that a preemption occurred.

## Operational findings and preservation

During the first audit around 07:28 UTC, both GPU containers and all 12 actor/critic worker processes were alive. Actor step 63 and critic step 255 had completed; no fatal trainer error was detected in the inspected worker logs. Joint checkpoint 63 was published. Recoverable allocator retry warnings were present, but that observation was not a fatal OOM diagnosis.

The final function result is `FunctionTimeoutError` with an 86,400-second limit, matching the [launcher timeout](https://github.com/nanjiangwill/EasyPPO/blob/4bc315712c1c05ddf3ba751accd684caac0a4325/modal_launchers/terminal.py#L160). W&B's final heartbeat was 17:56:54 UTC and the GPU app stopped at 17:57:36 UTC. When the user subsequently requested a stop, 52 task sandboxes remained under the run's dedicated owner app. They were terminated and a second check found zero active sandboxes, zero run-owned GPU containers, and both apps at zero tasks.

The launcher has cleanup in `finally`, but these survivors show that its shutdown path did not fully clean this timeout event. A bounded run-owner cleanup mechanism outside the terminated GPU function, or an explicit deadline-aware shutdown, should be tested. It must target only this run and should not cancel healthy training based on a delayed W&B upload.

The latest joint marker is **82**. Its actor and critic directories each contain six nonempty distributed checkpoint shards plus metadata; rollout state includes data-source, executor and generator files. The generator state file is **60,410,392,389 bytes**. File/marker checks do not establish optimizer-state equality to uninterrupted execution, and the 60.4 GB file was not deserialized as part of this report.

Complete HF eval snapshots found after shutdown were **14, 29, 69, 74 and 79**. The early snapshots survive from earlier attempts; do not assume every intermediate checkpoint or eval snapshot is retained. These surviving snapshots permit a pre-actor versus degraded-policy comparison without starting a new training run. Joint checkpoint 82 additionally preserves the current optimizer/rollout state if a later, explicitly chosen resume is needed.

Raw trial archives and W&B history remain available. Ephemeral per-worker Ray logs and unflushed local trial tails may be lost on hard timeout. Earlier milestone extracts were saved before the containers ended. Diagnostic CPU readers used for this report do not resume training or execute benchmark tasks.

## Proposed investigation and acceptance criteria

### First establish comparable behavior

1. **Freeze the evidence and checkpoint references.** Use surviving eval snapshot 29 as the pre-actor comparison and 79 as the degraded checkpoint, plus the pinned base model where useful. Keep joint checkpoint 82 intact. Record source SHA, task IDs, seeds, prompt rendering and effective decoding parameters.
2. **Check model-loading parity.** Before blaming the optimizer, compare disk-loaded and live-synchronized copies of the same weights on fixed tokenized prompts. A significant mismatch leads to an inference/export fix and a rerun of affected evals before algorithm tuning.
3. **Run a paired checkpoint-by-decoding comparison.** Evaluate early versus late checkpoint, each at `(0.7, 0.95)` and `(1.0, 1.0)`, on the same held-out task subset with matched draw seeds. Include tasks with observed loops and tasks without them; follow with the full benchmark if the subset result changes the decision. Keep generation budgets, compaction, verifier and environment fixed.
4. **Analyze at the task level.** Report success, assistant-only repetition, per-call repetition, episode-any repetition, generated length, length stops, compactions and exit reason. For uncertainty on success differences, pair by task and account for five correlated draws per task rather than treating all 445 draws as unrelated tasks.

These comparisons distinguish a sampling-sensitive policy regression from a loading discrepancy and from a changed task/selection mix. They do not require changing the training objective to obtain evidence.

### Add observation without changing the experiment

Retain the existing `repetition_frac` series for continuity and add separately named diagnostics:

- Assistant-only repetition by segment, applying the existing loss mask.
- Repetition by individual generated call, split by action versus summary.
- Episode-any repetition, counted once per original draw.
- Generated-token totals, repeated-span estimates, length-stop rates and exit-status counts.
- Task/draw IDs and generated/consumed policy versions, including dropped and unconsumed draws.
- Policy entropy/top-one concentration and divergence from a fixed reference on a bounded probe set.

An implementation should bound CPU and serialization overhead. Validate that logging leaves admitted sample IDs, their order, masks, log probabilities, rewards, advantages and update inputs unchanged. Offline trace analysis is the first option where it can answer the question without touching the live collector.

### Inspect the update before proposing a treatment

For selected looped and nonlooped episodes, inspect token-level credit assignment and score-centering inputs. Check the sign and scale of advantages on repetitive spans, terminal reward placement across compaction, handling of summaries, zero-mask positions, candidate IDs/log probabilities, normalization, and importance weights. Compare a small fixed batch through the intended reference calculation and the fused implementation where practical.

Only after those checks should separate experimental branches test actor LR, regularization, score-centering settings, summary behavior, or length incentives. Each is a change to the experiment, even when it improves a metric. Arbitrarily discarding repetitive samples, adding a repetition penalty, masking all truncated trajectories, or changing eval temperature would not be a demonstrated semantics-preserving bug fix.

A useful acceptance threshold is stronger than “optimizer steps are finite”: correct loaded weights, faithful metrics, intended sample/advantage semantics, and repeated held-out evaluations with stable or improving task success without escalating loops. Recovery and deadline cleanup need separate lifecycle checks; neither is evidence of learning quality.

### Work that can be owned independently

| Work | Proposed responsibility | Boundary |
|---|---|---|
| Offline full-archive metrics and task/draw joins | Our side | Observe existing traces; preserve training and scoring semantics. |
| Bounded live diagnostics | Our side, reviewed with the author | Prove logging does not alter selected samples or update inputs. |
| Frozen-checkpoint decoding comparison and loading parity | Our side with agreed evaluation protocol | Inference/evaluation only; no continuation training needed. |
| Advantage, normalization and score-centering reference checks | Joint review with the repository author | Establish the intended objective before calling behavior a code defect. |
| Deadline-aware shutdown and run-owned sandbox cleanup | Our infrastructure side | Preserve checkpoint publication rules; validate timeout/preemption paths separately. |
| LR, KL/entropy, loss, truncation or sampling changes | Explicit experiment decision | Separate treatments with matched baselines, not silent fixes to this run. |

## Questions for the repository author and experiment reviewers

1. Is the temperature-one training versus temperature-0.7/top-p-0.95 evaluation split intentional for this model and benchmark? Which matched baseline should define success?
2. What repetition, entropy, output-length and task-success trajectories are expected after critic warmup? Are comparable Qwen3.5-9B runs available?
3. Is `repetition_frac` intended to include environment text and weight compacted segments separately, or should new assistant/episode metrics become the preferred diagnostic?
4. Is the score-centering actor objective expected to retain stable behavior without reference KL or entropy regularization at this actor LR and update count? Which diagnostics or ablations are recommended before changing it?
5. How should long repetitive spans in eventually successful episodes receive credit? Are summaries and length-limited action tokens included exactly as intended?
6. Are per-token/per-segment reductions, partial-group backfill, prompt-mean behavior and return-STD weighting correct for this recipe's length distribution? What reference batch can verify them?
7. Can the training admission policy or completion-order sampling materially underweight repetitive, slow trajectories? What candidate denominator and disposition logging should be standard?
8. Is a four-version staleness limit appropriate for long tool episodes here? Should behavior comparisons align by actual generation versions rather than batch index?
9. Is numerical parity between HF-export/disk-load eval and live rollout publication already tested for this exact Qwen3.5 backend and precision configuration?
10. Could reasoning termination, summary rendering, cache reset, or recurrent-state handling differ between those inference paths?
11. Which frozen checkpoint should be the starting point for a controlled continuation if an algorithm change is chosen? Latest checkpoint 82 is recoverable storage state, not evidence that it is the best model.
12. What should happen at the 24-hour allocation deadline, and which owner is responsible for removing run-specific sandboxes if the GPU function cannot finish its cleanup?

## Evidence locations and reproduction

The shareable findings are contained in this file. Raw evidence is retained by the run owner under `~/scratch/easyppo-modal-review/repetition-audit-20261129/` and in the run's persistent Volumes. These local paths are provenance, not public download links; the W&B run also requires the appropriate access.

| Artifact | Purpose |
|---|---|
| `metrics.json` | W&B history/configuration captured during the initial morning audit |
| `final-metrics.json` | Final W&B history, selected configuration, checkpoint file inventory and surviving eval snapshots |
| `traces.json` | Initial 222-trajectory audit, per-segment flags, per-call examples and original archive/member references |
| `late-traces.json` | Final eval-window and concurrent-training extension |
| `logs.json` | Selected driver milestones, weight publication/export events and critic diagnostics saved before shutdown |
| `progress.json`, `health.json` | Morning GPU/trainer health and checkpoint observations |
| `stop-confirmation.json`, `stop-verified.json` | Timeout result, run-specific sandbox cleanup and zero-active verification |
| `traces_remote.py`, `late-trace-source.py` | Exact read-only trace-analysis code used for each sample |

The audit uses the tokenizer from the pinned base model and the detector from executed source `4bc315712`. It reads tar members as streams rather than extracting arbitrary archive paths. A minimal reconstruction of the metric inputs is:

```python
from miles.utils.metric_utils import has_repetition

def inspect_segment(tokenizer, segment):
    response = segment["tokens"][-segment["response_length"]:]
    mask = segment["loss_mask"]
    assert len(response) == len(mask)
    full = tokenizer.decode(response)
    assistant = tokenizer.decode([
        token for token, keep in zip(response, mask, strict=True) if keep
    ])
    return {
        "full": has_repetition(full),
        "assistant": has_repetition(assistant),
    }

def inspect_call(tokenizer, trace, call):
    segment = trace["segments"][call["segment"]]
    start, end = call["token_span"]
    return has_repetition(tokenizer.decode(segment["tokens"][start:end]))
```

To reproduce the complete tables, retain only non-null metric records, select the latest record for each logical rollout/eval point after accounting for resumed history, and preserve the distinct denominators described above. Do not average missing metrics as zeros. The pointwise table joins train/eval by rollout index for description; it is not the matched-checkpoint experiment proposed earlier.

### Exact archive references

Paths below are relative to `outputs/tb21-9b-full-detach-2n-b200-012/archives/` on the assets Volume. Each member contains the full recorded episode; the call index selects the quoted completion. The adjacent `result.json` contains the task outcome.

**eval59 — `terminal-bench/model-extraction-relu-logits` — call 5**

```text
eval/shard_59196776ecd64edd977b03b32364c14a.tar.zst
easyppo-trial-s8zxtbke/model-extraction-relu-logits__vXrPYDB/agent/easyppo-trajectory.json
```

**eval59 — `terminal-bench/install-windows-3.11` — call 44**

```text
eval/shard_59196776ecd64edd977b03b32364c14a.tar.zst
easyppo-trial-d_i3phy5/install-windows-3.11__823nnHt/agent/easyppo-trajectory.json
```

**eval59 — `terminal-bench/multi-source-data-merger` — call 27**

```text
eval/shard_39cc326b2f3c40dba8ce37d50d752545.tar.zst
easyppo-trial-q3v02okm/multi-source-data-merger__dJRnxCa/agent/easyppo-trajectory.json
```

**eval29 — `terminal-bench/constraints-scheduling` — call 2**

```text
eval/shard_9252e6710a2045b9bbe8b64a97dbfaf3.tar.zst
easyppo-trial-9o8znmzq/constraints-scheduling__SYomZ7S/agent/easyppo-trajectory.json
```

**train_recent — `software-engineering_20260510_062946_021` — call 14**

```text
train/shard_a9def4a019d14395b75142b60b3204ce.tar.zst
easyppo-trial-0huvf2e8/software-engineering_20260510_06__VBTSVfy/agent/easyppo-trajectory.json
```

**eval79 — `terminal-bench/prove-plus-comm` — call 5**

```text
eval/shard_1de8595dcd4340e99f986e5cd57004ab.tar.zst
easyppo-trial-tfs8pb2c/prove-plus-comm__TuLPG7X/agent/easyppo-trajectory.json
```

**train_late — `tw_485539` — call 11**

```text
train/shard_8f7f23eff5104ee780ad8ae99efccdf7.tar.zst
easyppo-trial-_5i6dcw7/tw_485539__StS3LVK/agent/easyppo-trajectory.json
```

### Evidence checksums

These SHA-256 values identify the retained audit files. They allow a later evidence transfer to be checked without publishing raw trajectories in this branch.

| File | SHA-256 |
|---|---|
| `final-metrics.json` | `9190faf02e44e82ff766d509ee49dc360867e7f7ec52f1c1844ecefe6c69c828` |
| `traces.json` | `a164f79dc28293877c3a46b273d407c968d889e0a134f9a0dff8e0f732af9dfc` |
| `late-traces.json` | `6fdaa294868844b33a1c8e162bf30c73d57316b746656b2af0685266016c3087` |
| `logs.json` | `59bc3f0ab36e8b6c947c3d7c26b22ba292542a15228d5c8eafb7a55169f6945f` |
| `stop-verified.json` | `fc0974740af620669fe9d79f6f41e5ad8137f60c04d57f94cd9e528e9604bd4b` |

## Limits of the conclusions

There is direct evidence of repetitive assistant generation, increasing generation cost and worsening held-out success. The report does not establish that every repetitive completion fails, that all flags are pathological, or that a specific implementation bug has been found. The archive sample is not statistically representative enough to replace a full episode-level analysis. No controlled decoding ablation, fixed-reference drift measurement, late-checkpoint loading-parity test, or token-level gradient attribution was completed for this report.

No model, data, objective, sampling parameter or admission rule was changed during this investigation. The only lifecycle actions were the requested shutdown/cleanup and bounded CPU evidence reads. The report's proposals are investigation steps and separately testable treatments, not already validated fixes.
