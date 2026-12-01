# Terminal Bench trace report: runs 001–014

This report covers the Terminal Bench experiment series, rather than a single launch. It combines W&B histories for runs **001–014** with a reproducible sample of successful task episodes from every run with readable archives, **007–014**. The archive inventory and W&B histories were captured on **2026-12-01, before the fresh run015 launch**. Run014 was stopped for an upstream update; its final observed optimizer records are not evidence of a crash.

“Successful episode” means a task verifier returned reward 1 with no recorded exception. It does **not** mean the training job completed, the episode reached an optimizer batch, or PPO improved the policy. In this series, only run012 has recorded actor updates. The other sampled runs expose base-policy behavior, despite sometimes completing critic updates.

## What this adds to the earlier report

The [run013 report](https://github.com/nanjiangwill/EasyPPO/blob/run013-report/run013-report.md) remains a valid, narrower case study. This report adds the other archived runs, a run-by-run inventory, explicit policy-stage attribution, a larger reproducible sample, and comparisons with the complete evaluation history. The separate [repetition investigation](https://github.com/nanjiangwill/EasyPPO/blob/repetition-report/repetition-report.md) contains the earlier failure-focused audit; its sampling method differs from the success-only sample here.

## Experiment inventory

All run IDs below expand to `tb21-9b-full-detach-2n-b200-NNN`. Optimizer indices are zero-based. Historical runs log critic losses under `train/critic-*` and their index under `train/step`; runs013–014 use `critic_train/*`. Actor updates are identified by non-null `train/pg_loss`, not by the presence of a generic `train/step` field. Restarted runs can log the same optimizer index again, so metric-row counts are not treated as unique completed updates.

| Run / W&B | Highest logged critic index | Recorded actor updates (distinct indices) | Latest joint checkpoint | Archived trace coverage |
|---|---:|---:|---:|---|
| [001](https://forge.coreweave.com/wandb/nan-playground/miles-terminus_ppo/runs/tb21-9b-full-detach-2n-b200-001) | None recorded | 0 | -1 | No archives found |
| [002](https://forge.coreweave.com/wandb/nan-playground/miles-terminus_ppo/runs/tb21-9b-full-detach-2n-b200-002) | 11 | 0 | -1 | No archives found |
| [003](https://forge.coreweave.com/wandb/nan-playground/miles-terminus_ppo/runs/tb21-9b-full-detach-2n-b200-003) | None recorded | 0 | -1 | No archives found |
| [004](https://forge.coreweave.com/wandb/nan-playground/miles-terminus_ppo/runs/tb21-9b-full-detach-2n-b200-004) | 19 | 0 | -1 | No archives found |
| [005](https://forge.coreweave.com/wandb/nan-playground/miles-terminus_ppo/runs/tb21-9b-full-detach-2n-b200-005) | None recorded | 0 | -1 | No archives found |
| [006](https://forge.coreweave.com/wandb/nan-playground/miles-terminus_ppo/runs/tb21-9b-full-detach-2n-b200-006) | 11 | 0 | -1 | No archives found |
| [007](https://forge.coreweave.com/wandb/nan-playground/miles-terminus_ppo/runs/tb21-9b-full-detach-2n-b200-007) | 7 | 0 | 1 | 431 shards |
| [008](https://forge.coreweave.com/wandb/nan-playground/miles-terminus_ppo/runs/tb21-9b-full-detach-2n-b200-008) | 7 | 0 | 1 | 352 shards |
| [009](https://forge.coreweave.com/wandb/nan-playground/miles-terminus_ppo/runs/tb21-9b-full-detach-2n-b200-009) | None recorded | 0 | -1 | 8 shards |
| [010](https://forge.coreweave.com/wandb/nan-playground/miles-terminus_ppo/runs/tb21-9b-full-detach-2n-b200-010) | None recorded | 0 | -1 | 163 shards |
| [011](https://forge.coreweave.com/wandb/nan-playground/miles-terminus_ppo/runs/tb21-9b-full-detach-2n-b200-011) | None recorded | 0 | -1 | 11 shards |
| [012](https://forge.coreweave.com/wandb/nan-playground/miles-terminus_ppo/runs/tb21-9b-full-detach-2n-b200-012) | 335 | 53 | 82 | 7884 shards |
| [013](https://forge.coreweave.com/wandb/nan-playground/miles-terminus_ppo/runs/tb21-9b-full-detach-2n-b200-013) | 15 | 0 | -1 | 313 shards |
| [014](https://forge.coreweave.com/wandb/nan-playground/miles-terminus_ppo/runs/tb21-9b-full-detach-2n-b200-014) | 41 | 0 | 4 | 578 shards |

“No archives” means no trial trees or archive shards were found in the inspected assets-volume output directory. It does not prove that a task never ran, nor that all historical copies have been lost. The report does not invent successful traces for those runs. W&B states such as `crashed` or `finished` are also insufficient to establish why a job ended; manual stops and earlier restarts can leave misleading terminal labels.

Run013 completed two rollout batches and 16 critic updates, then failed while packing the third batch: `Cannot align packed microbatches across DP ranks under the token budget`. Its complete-checkpoint marker was -1. Run014 progressed beyond that point: five complete batches were saved in joint checkpoint 4, and critic indices 40–41 were additionally logged in the next, unsaved batch. The job was still running when stopped for the requested update. Frequent allocator retry warnings were observed, but no fatal trainer OOM was established by the pre-stop checks.

The archived runs also used different recipes. These are the latest W&B configuration values captured for each run; a resumed run can have earlier phases with different settings. In particular, run012 changed its evaluation interval from 15 to five during its lifetime.

| Runs | Critic input-token budget | Critic steps per rollout | Summary output cap | Evaluation temperature / top-p | Save / eval interval |
|---|---:|---:|---:|---|---|
| 007–008 | 153,600 | 4 | 2,048 | 0.7 / 0.95 | 1 / 15 |
| 009–011 | 245,760 | 4 | 2,048 | 0.7 / 0.95 | 1 / 15 |
| 012 | 204,800 | 4 | 2,048 | 0.7 / 0.95 | 1 / 5 at final capture |
| 013–014 | 196,608 | 8 | 6,144 | Inherits training: 1.0 / 1.0 | 5 / 5 |

All of these configurations reserve the first 30 rollout batches for critic-only training and use `full_detach`. Recipe changes and different amounts of completed training matter when interpreting trace differences.

## Sampling and provenance

For each archived run, all shards listed in the frozen inventory were streamed and their `result.json` records indexed. For training and evaluation separately:

1. Keep records with `verifier_result.rewards.reward == 1` and no `exception_info`.
2. Sort by `(archive path, trial path)`.
3. Use Python `random.Random(2000 + run_number)` independently for each role.
4. Draw three records without replacement, or all eligible records when fewer than three exist.
5. Decode the selected `easyppo-trajectory.json` files with the pinned Qwen3.5-9B tokenizer. Read the associated Harbor trajectory and verifier logs. Record each raw trajectory file’s SHA-256.

Repeated task names are retained. Replacing them with more interesting tasks would change the random sample. Runs009 and011 have very small evaluation populations, so their samples are necessarily dominated by the same early-finishing task. Selection is uniform over eligible archived records within a run and role; it is not uniform over task identities, all launched draws, or an entire experiment series.

| Run | Training successful / all archived records | Eval successful / all archived records | Selected train / eval |
|---|---:|---:|---:|
| 007 | 874 / 2,774 | 84 / 445 | 3 / 3 |
| 008 | 1,164 / 4,052 | 80 / 276 | 3 / 3 |
| 009 | 62 / 95 | 1 / 3 | 3 / 1 |
| 010 | 652 / 2,292 | 60 / 188 | 3 / 3 |
| 011 | 76 / 134 | 2 / 3 | 3 / 2 |
| 012 | 18,858 / 58,004 | 1,028 / 5,620 | 3 / 3 |
| 013 | 840 / 2,772 | 80 / 403 | 3 / 3 |
| 014 | 1,596 / 4,600 | 83 / 469 | 3 / 3 |

The table counts persisted results, including results with infrastructure exceptions in the denominator. It is **not a comparison of benchmark success rates**: runs ended at different times, pending and unflushed trials are absent, training archives may include draws later rejected or never consumed, and some evaluation archives contain more than one evaluation dispatch. For example, run014 includes the complete baseline evaluation plus part of the next evaluation. The W&B evaluation points below use their own completed-evaluation denominators.

The sample contains **45 successful episodes across eight runs**, with **386,927 generated tokens**, **858 model calls**, **1,028 commands**, and **17 compactions**. There are 0 flagged model calls out of 858, and full/assistant/environment flags in 0/0/0 of 62 actor segments. All 45 selected episodes record Submitted, an untruncated final episode and `critic_memory_exact=true`. Individual-turn truncation is recorded in 2 episodes and format errors in 3. Those are distinct from the final episode status.

The detector was applied consistently to individual model completions and three views of each actor segment: its full response suffix, assistant tokens selected by the loss mask, and environment/context tokens selected by the inverse mask. It flags a 10,000-character window when the UTF-8 byte length divided by zlib-compressed length exceeds 10, scanning at most 32 windows. Text shorter than 10,000 characters cannot trigger it. Zero flags therefore do not mean zero wasted effort, zero repeated commands, or zero semantic loops.

## Selected episode walkthroughs

The cases below were chosen for closer explanation **after** the random samples were drawn. They do not replace the other sampled episodes. The complete sample table and source appendix retain every draw.

### Run007: a correct result after a long editing loop

The scientific-computing episode `LhhnebY` needed to remove five kinds of restriction-enzyme recognition sites from a supplied DNA sequence while preserving its translated protein. The agent inspected `gene.fasta`, repeatedly rewrote `remove_restrictions.py`, ran it, and checked the output. Its attempts included changes to codon tables, script syntax, sequence representation and the site-removal search. Several post-compaction actions revisited the input and existing script rather than continuing directly from the previous attempt.

It eventually produced `gene_clean.fasta`; the verifier passed **11 tests**, including protein preservation, output length and removal of all requested sites. The verifier recorded **12 nucleotide changes**. This success cost **75,758 generated tokens, 74 model calls, 63 shell commands and six compactions**. Two model turns were truncated and one format error was recorded, although the final episode status was Submitted and the episode itself was not marked truncated. The six summaries contained 582, 511, 594, 447, 341 and 558 generated tokens.

No individual call triggered the compression-based repetition detector. This is an example of substantial semantic repetition and repeated repair work that the metric can miss. The trace supports the existence of costly recovery; it does not establish that compaction caused the errors. Recorded training policy version: **0**.

### Run008: environment repair around a compiled extension

Episode `SkNneYZ` had to build a `fastsum` C extension in an existing Python 3.7 virtual environment, install `cmsis-pack-manager==0.2.8`, and write and execute a script importing both modules. The trace shows inspection of the build specification, extension construction, investigation of interpreter and installation paths, attempts to repair the environment, and final checks of the generated evidence files.

The verifier passed **12 tests**, including the interpreter version, package version, extension/evidence requirements and a no-shortcut check. The episode used **13,404 generated tokens, 40 calls, 73 commands and one compaction**. This illustrates why command counts and call counts differ: one model response can submit multiple shell commands. Passing the verifier establishes the tested final state; it does not mean every intermediate environment operation was necessary. Recorded training policy version: **0**.

Another random run008 success, `elastic__curator-603 / 2uSnhJY`, used **18,194 tokens and two compactions** to repair regex escaping. Its trace includes several attempts to express the edit correctly before a one-test verifier pass. This reinforces the distinction between a correct final patch and an efficient editing trajectory.

### Run009: a successful task before any optimizer update

Episode `UiULb8A` extracted selected commands from a CLI transcript into `result.txt`. Its first `grep` expression used `\Q` and `\E` inside extended regular expressions; the agent inspected the result and replaced the expression, then checked the resulting file. The verifier passed **two tests** for file existence and content.

The episode took **3,157 tokens, eight calls and six commands**, with no compaction. Run009 has no recorded optimizer update. This solution is evidence that the rollout/task path executed successfully, not that training succeeded. Recorded policy version: **0**.

### Run010: a multi-stage OCR, model and API task

Episode `NQgoqPz` worked through a task involving an image containing processing rules, a small tabular dataset, a PyTorch model and HTTP endpoints. The trace includes inspecting the files, extracting the image’s text, implementing preprocessing/model serving, a compaction, and endpoint checks. Its final checks expected two dropped outliers and two imputed missing values, then requested a prediction. The verifier passed **three tests**.

The episode used **14,597 tokens, 29 calls and 28 commands**. The same task appeared in the older run013 report, but these are different draws; this report does not interpret their different lengths as a controlled policy comparison. Benchmark authentication strings and request headers are omitted. Run010 has no recorded optimizer update; the training trace records version **0**.

### Run011: repeated task identities remain in the sample

All three randomly selected training successes in run011 are different episodes of `task_003732_d381586c`. The task required recovering a deleted Base64 configuration from Git’s dangling objects, correcting decode and loop-boundary errors in `build.sh`, and implementing the weighted sum `sum(value * (index + 1))`.

In `sVA8SBB`, the agent inspected the repository and script, handled Git’s ownership check, used `git fsck` and `git cat-file` to recover the file, repaired the script, and wrote a final score of **625**. The verifier passed **two tests**. The three selected draws used **4,299, 4,305 and 5,115 tokens**, respectively, with **10, nine and 15 calls** and no compactions.

These repeated identities were kept deliberately. The run’s small archived population and shared prompt groups make such repetition unsurprising. They are three successful draws of one task, not three different benchmark tasks, and no actor or critic update is recorded for run011.

### Run012: successful later-policy behavior still exists amid the regression

The reverse-proxy configuration episode `LrDpo7L` started at `2026-11-29T14:40:41Z` and records training **weight version 49** throughout its call spans. The task required reading YAML routes, writing a raw JSON path-to-backend mapping, and generating a user-space Nginx configuration on port 9000. The agent inspected the input, checked its Python/YAML dependencies, generated the files, and attempted Nginx configuration validation. The verifier passed **three tests**.

This later-policy success used **7,591 tokens, 12 calls and 11 commands**, with no compaction and one recorded format error. No model completion triggered the compression detector. It demonstrates that a policy from the deteriorating run could still produce a short, successful solution. It does not contradict the falling aggregate evaluation success or establish that version 49 is better than the base model.

The sampled `modernize-scientific-stack / R2i2wSj` evaluation episode started at `2026-11-29T12:49:05Z`. It read the legacy Python 2 climate-analysis program and data, produced a separate Python 3 implementation and dependency file, and passed **two verifier tests**. It used **7,108 tokens, 13 calls and 12 commands**, without compaction; one format error was recorded. Late calls included further completion confirmations, but no call-level compression flag fired. The exact evaluation weight version is absent from this trace and is therefore left unspecified.

The run012 random sample also contains two training episodes with recorded version **0**, and evaluation successes for `sqlite-with-gcov` and `pypi-server`. Thus even one experiment’s archived successes mix stages of training and task families. Per-trace policy metadata is more informative than assigning every episode the run’s final checkpoint number.

### Run013: tool exploration and repeated completion messages

Episode `gKiaoBV` generated a LaTeX proof-tree PDF using supplied transformation tools. The agent inspected the tools and templates, explored their argument conventions, interrupted a command that was waiting for input, fixed template assembly, compiled with `pdflatex`, and placed the final PDF at the requested location. The verifier passed **three tests** covering the PDF and intermediate/source artifacts.

The episode used **16,899 tokens, 54 calls, 52 commands and one compaction**. Late calls continued checking or confirming completion after the file had been created. No call-level compression flag fired. The trajectory therefore exposes avoidable coordination overhead without implying a detector malfunction. Run013’s actor never updated; the recorded training policy version is **0**.

### Run014: short repair and long deployment successes coexist

The DDP-debugging episode in the sample rewrote a supplied training script to use a consistent optimizer setup and DDP, then ran `torchrun --nproc-per-node=2 /app/train.py`. The verifier passed **three tests**. It used **4,108 tokens, six calls and four commands**, with no compaction. The change was a broad rewrite, so verifier success should not be presented as proof that every original behavior was preserved. This is a benchmark task about DDP, separate from the infrastructure of the PPO experiment itself.

In contrast, the sampled `configure-git-webserver` evaluation episode used **14,663 tokens, 47 calls, 70 commands and one compaction** to configure a Git repository, deployment hook, SSH access and a web server. Its verifier passed **one integration test**. The sampled `git-multibranch` success was longer still: **20,244 tokens, 76 calls, 131 commands and two compactions**, also passing its integration verifier. These differences reflect task and trajectory differences, not a measured improvement between policy checkpoints.

Run014 had only critic updates before the report cutoff. Its sampled training calls record policy version **0**. Evaluation traces do not contain the same per-call training weight-version metadata; no exact snapshot version is invented for them.

## Complete evaluation metrics provide the missing context

A success-only sample cannot answer whether policy quality improved. The complete W&B history shows that run012’s evaluation deteriorated after actor updates began. The following are completed evaluation points, with five trials for each of 89 tasks; reward is mean episode success, **not pass@5**.

| Run012 rollout | Eval successes / 445 | Mean episode success | Logged segment repetition |
|---:|---:|---:|---:|
| 14 | 90 / 445 | 20.22% | 6.38% |
| 29 | 101 / 445 | 22.70% | 6.91% |
| 34 | 94 / 445 | 21.12% | 5.51% |
| 39 | 98 / 445 | 22.02% | 6.27% |
| 44 | 88 / 445 | 19.78% | 7.99% |
| 49 | 92 / 445 | 20.67% | 15.34% |
| 54 | 83 / 445 | 18.65% | 22.42% |
| 59 | 72 / 445 | 16.18% | 29.53% |
| 64 | 56 / 445 | 12.58% | 32.93% |
| 69 | 64 / 445 | 14.38% | 36.67% |
| 74 | 67 / 445 | 15.06% | 51.96% |
| 79 | 48 / 445 | 10.79% | 65.12% |

At rollout 29, run012 succeeded on **101/445** eval trials; at rollout 79, it succeeded on **48/445**. The logged repetition metric increased from **6.91% to 65.12%**. That metric is weighted over actor segments and includes environment/context text in the response suffix, unlike the per-call and assistant-only measurements in this report. The earlier failure-focused audit also found repetition in assistant tokens and individual completions, so the entire regression cannot be explained by repeated terminal output alone.

Run012 used a different evaluation decoding recipe from runs013–014. Checkpoints, recipe changes, incomplete evaluations, asynchronous admission and different task mixes prevent a causal ranking of experiments from these tables. Run014’s completed baseline evaluation was **73/445 (16.40%)**, with **1.01%** logged segment repetition; its subsequent evaluation was incomplete when stopped. Neither result measures an updated actor.

## Findings and questions for the author

1. **Separate infrastructure progress from learning progress.** Several jobs generated convincing successful traces without reaching an optimizer update. Most jobs that did update only trained the critic. Dashboards and reports should identify actor updates, critic updates, rollout completion and durable joint checkpoints separately.
2. **Measure repeated work as well as text compression.** Run007’s long rewrite/reinspect loop and run013’s tool exploration/completion confirmations were costly without triggering call-level repetition flags. A complementary diagnostic could count repeated commands, repeated file rewrites, unchanged state and completion confirmations. These should be observational metrics before being turned into training filters or rewards.
3. **Audit compaction continuity.** Long successes sometimes re-inspect files and restart plans after a summary. Compare the actual terminal state, previous action and retained summary at each boundary. A same-task comparison with different summary budgets would be needed to attribute a cause; these traces alone do not establish that summaries are wrong.
4. **Keep benchmark verifier scope visible.** A reward of one proves the supplied checks passed. It does not prove minimal edits, production suitability, retention of all previous behavior or absence of shortcuts beyond what the verifier checks. Run014’s broad DDP rewrite is a useful example to review.
5. **Attach evaluation snapshot identity to persisted traces.** Training calls have weight-version spans, but sampled eval calls lack equivalent per-call metadata. Persist the evaluation dispatch ID, rollout index and checkpoint/weight version with each trial. Until then, timestamps and dispatch logs can support a cohort assignment but should not be substituted for exact per-trace attribution.
6. **Join diagnostic traces to optimizer admission.** The archive contains successful and unsuccessful draws that may never be trained on. An explicit trial-to-batch mapping, admission reason and actual behavior-policy versions would let us distinguish actor quality from queue, staleness, length and infrastructure selection effects.
7. **Evaluate the new packing recipe against explicit invariants.** Upstream commit `873af418c` shuffles whole episodes across critic mini-batches and lowers the critic input budget from 196,608 to 163,840. The shuffle changes optimizer-step composition; it should retain each accepted episode and its actor/critic alignment while leaving prompt-level reward statistics correctly associated. Lowering the budget can exclude additional long histories under the existing admission rule. Track those exclusions by length, task and reward rather than describing the budget reduction as sampling-neutral.
8. **Test the run012 regression with controlled comparisons.** Use the same checkpoint, tasks, seeds and decoding settings to compare eval and training inference, then vary one recipe component at a time. The new scheduling and memory changes are not yet evidence that the behavioral regression is fixed.

## Relaunch associated with this report

The next experiment is **fresh run015 from the pinned base model**. The source is upstream `873af418c` plus the existing local allocator, evaluation-cadence and checkpoint-test-fixture commits; launch commit `d044fd4ce`. Run014’s checkpoint 4 and original settings were retained separately.

The launch uses 2 × 8 B200 GPUs with normal preemption, the personal W&B destination, and save/eval intervals of five rollout batches. The updated image passed **1,317 targeted tests**; 115 optional reference-parity cases were skipped because their separate EasyPPO reference checkout was not installed. Preflight and actual optimizer progress are tracked separately from those tests. This report’s samples exclude run015 and any future data.

## Complete sample index

All entries below have verifier reward 1 and no recorded exception. `Calls` counts model requests, including summaries; `Commands` counts shell commands. `V` is the set of recorded training weight-version spans; a dash for evaluation means unavailable, not version zero. Source keys resolve to exact archive members and hashes in the next section.

| Source | Task | Role | Tokens | Calls | Commands | Compactions | Flagged calls | V |
|---|---|---|---:|---:|---:|---:|---:|---|
| [007-T1](#007-t1) | scientific-computing_20260508_180627_004 | train | 75,758 | 74 | 63 | 6 | 0 | 0 |
| [007-T2](#007-t2) | model-training_20260418_190236_001 | train | 3,136 | 9 | 7 | 0 | 0 | 0 |
| [007-T3](#007-t3) | task_006425_4b39c264 | train | 4,260 | 9 | 7 | 0 | 0 | 0 |
| [007-E1](#007-e1) | largest-eigenval | eval | 7,316 | 11 | 10 | 0 | 0 | — |
| [007-E2](#007-e2) | cancel-async-tasks | eval | 9,567 | 5 | 3 | 0 | 0 | — |
| [007-E3](#007-e3) | openssl-selfsigned-cert | eval | 3,252 | 6 | 16 | 0 | 0 | — |
| [008-T1](#008-t1) | rts_task_e1c8c5fa243d311f29c1d6b6 | train | 13,404 | 40 | 73 | 1 | 0 | 0 |
| [008-T2](#008-t2) | tw_102792 | train | 8,047 | 28 | 26 | 0 | 0 | 0 |
| [008-T3](#008-t3) | elastic__curator-603 | train | 18,194 | 35 | 31 | 2 | 0 | 0 |
| [008-E1](#008-e1) | headless-terminal | eval | 9,448 | 14 | 12 | 0 | 0 | — |
| [008-E2](#008-e2) | pypi-server | eval | 4,239 | 15 | 18 | 0 | 0 | — |
| [008-E3](#008-e3) | git-leak-recovery | eval | 3,423 | 15 | 13 | 0 | 0 | — |
| [009-T1](#009-t1) | tw_345797 | train | 3,157 | 8 | 6 | 0 | 0 | 0 |
| [009-T2](#009-t2) | tw_147333 | train | 2,209 | 7 | 6 | 0 | 0 | 0 |
| [009-T3](#009-t3) | task_003732_d381586c | train | 4,066 | 10 | 19 | 0 | 0 | 0 |
| [009-E1](#009-e1) | cancel-async-tasks | eval | 4,295 | 5 | 7 | 0 | 0 | — |
| [010-T1](#010-t1) | task_000318_4bf545ba | train | 14,597 | 29 | 28 | 1 | 0 | 0 |
| [010-T2](#010-t2) | tw_432894 | train | 5,812 | 23 | 22 | 0 | 0 | 0 |
| [010-T3](#010-t3) | task_003657_4ca05b86 | train | 3,603 | 9 | 7 | 0 | 0 | 0 |
| [010-E1](#010-e1) | openssl-selfsigned-cert | eval | 3,493 | 6 | 16 | 0 | 0 | — |
| [010-E2](#010-e2) | kv-store-grpc | eval | 3,504 | 12 | 9 | 0 | 0 | — |
| [010-E3](#010-e3) | configure-git-webserver | eval | 5,058 | 26 | 25 | 0 | 0 | — |
| [011-T1](#011-t1) | task_003732_d381586c | train | 4,299 | 10 | 14 | 0 | 0 | 0 |
| [011-T2](#011-t2) | task_003732_d381586c | train | 4,305 | 9 | 20 | 0 | 0 | 0 |
| [011-T3](#011-t3) | task_003732_d381586c | train | 5,115 | 15 | 18 | 0 | 0 | 0 |
| [011-E1](#011-e1) | cancel-async-tasks | eval | 4,881 | 6 | 4 | 0 | 0 | — |
| [011-E2](#011-e2) | cancel-async-tasks | eval | 8,236 | 10 | 14 | 0 | 0 | — |
| [012-T1](#012-t1) | task_001011_daf5764a | train | 7,591 | 12 | 11 | 0 | 0 | 49 |
| [012-T2](#012-t2) | task_006486_83be373e | train | 7,079 | 20 | 19 | 0 | 0 | 0 |
| [012-T3](#012-t3) | task_003209_8bd1fcc5 | train | 6,289 | 12 | 27 | 0 | 0 | 0 |
| [012-E1](#012-e1) | sqlite-with-gcov | eval | 7,595 | 23 | 43 | 1 | 0 | — |
| [012-E2](#012-e2) | pypi-server | eval | 5,862 | 17 | 19 | 0 | 0 | — |
| [012-E3](#012-e3) | modernize-scientific-stack | eval | 7,108 | 13 | 12 | 0 | 0 | — |
| [013-T1](#013-t1) | security_20260614_141608_001 | train | 2,824 | 5 | 4 | 0 | 0 | 0 |
| [013-T2](#013-t2) | tw_96480 | train | 16,899 | 54 | 52 | 1 | 0 | 0 |
| [013-T3](#013-t3) | task_003538_037af2cd | train | 3,835 | 13 | 11 | 0 | 0 | 0 |
| [013-E1](#013-e1) | largest-eigenval | eval | 23,733 | 40 | 35 | 2 | 0 | — |
| [013-E2](#013-e2) | nginx-request-logging | eval | 4,094 | 10 | 19 | 0 | 0 | — |
| [013-E3](#013-e3) | nginx-request-logging | eval | 3,589 | 6 | 15 | 0 | 0 | — |
| [014-T1](#014-t1) | software-engineering_20260414_080620_023 | train | 4,108 | 6 | 4 | 0 | 0 | 0 |
| [014-T2](#014-t2) | pypa__setuptools-4676 | train | 5,018 | 16 | 15 | 0 | 0 | 0 |
| [014-T3](#014-t3) | tw_42586 | train | 2,433 | 7 | 13 | 0 | 0 | 0 |
| [014-E1](#014-e1) | configure-git-webserver | eval | 14,663 | 47 | 70 | 1 | 0 | — |
| [014-E2](#014-e2) | git-multibranch | eval | 20,244 | 76 | 131 | 2 | 0 | — |
| [014-E3](#014-e3) | fix-git | eval | 7,289 | 35 | 34 | 0 | 0 | — |

## Reproduction and exact trace sources

The raw decoded traces, frozen archive inventory, W&B histories, result metadata and sampling receipts are retained under `~/scratch/easyppo-modal-review/trace-report/`. They are not committed into this public report. The shared assets volume contains the immutable source archives under `/mnt/easyppo/outputs/<run-id>/archives/<role>/`. The appendix lists each archive filename, exact trajectory member and SHA-256; it also records the associated result member. A reader with access can stream the zstd tar archive and select those members without extracting arbitrary paths.

To reproduce a sample, enumerate the frozen shard list, read all `result.json` records, apply the predicate and sort described above, then call `random.Random(2000 + N).sample(eligible, min(3, len(eligible)))` separately for each role. The detector source is `miles/utils/metric_utils.py` from launch commit `25e4eee86`; the same implementation was applied to all sampled runs for this report. Model/tokenizer identity is `Qwen/Qwen3.5-9B` at revision `c202236235762e1c871ad0ccb60c8ee5ba337b9a`.

### 007-T1

Run 007, train; task `scientific-computing_20260508_180627_004`. Started `2026-11-26T09:49:42.225517Z`, finished `2026-11-26T10:19:55.919427Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-007/archives/train/shard_46084c72dc6e49159c2529f763ab0749.tar.zst`
- Trajectory member: `easyppo-trial-acznmmot/scientific-computing_20260508_18__LhhnebY/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-acznmmot/scientific-computing_20260508_18__LhhnebY/result.json`
- Trajectory SHA-256: `338d621bfd904d2b04c58eebcfe688f10d92a44c8a4ece8478f484171340f2cc`

### 007-T2

Run 007, train; task `model-training_20260418_190236_001`. Started `2026-11-26T09:49:41.437429Z`, finished `2026-11-26T09:55:00.993557Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-007/archives/train/shard_eb6f5285e1ad4800b2037171e7b0b440.tar.zst`
- Trajectory member: `easyppo-trial-dak8tb_s/model-training_20260418_190236_0__peuwHgs/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-dak8tb_s/model-training_20260418_190236_0__peuwHgs/result.json`
- Trajectory SHA-256: `027eb2164729b95002a710f2ed2c986841aabcd7b18c890c816230eb7c386946`

### 007-T3

Run 007, train; task `task_006425_4b39c264`. Started `2026-11-26T10:21:38.227819Z`, finished `2026-11-26T10:24:16.366427Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-007/archives/train/shard_cc90a930f72a44e292236aa2110b9d5d.tar.zst`
- Trajectory member: `easyppo-trial-xfwsyrtj/task_006425_4b39c264__NX3GdNj/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-xfwsyrtj/task_006425_4b39c264__NX3GdNj/result.json`
- Trajectory SHA-256: `993a36c6c0169fe3fd6501ff74352d45a99af08564f04412f652601220459af1`

### 007-E1

Run 007, eval; task `terminal-bench/largest-eigenval`. Started `2026-11-26T10:29:55.749065Z`, finished `2026-11-26T10:32:50.700051Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-007/archives/eval/shard_68d2e1978d794cb39afa910981171c07.tar.zst`
- Trajectory member: `easyppo-trial-3cm6z2pm/largest-eigenval__MafXAsV/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-3cm6z2pm/largest-eigenval__MafXAsV/result.json`
- Trajectory SHA-256: `f43222f32d1a85d2fb8001745d3fdd538686fad66b33519bf897bc8ab4d75b17`

### 007-E2

Run 007, eval; task `terminal-bench/cancel-async-tasks`. Started `2026-11-26T09:50:04.370869Z`, finished `2026-11-26T09:52:30.518532Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-007/archives/eval/shard_20417e29c97142878d6c8b6554a9857a.tar.zst`
- Trajectory member: `easyppo-trial-opfp2zfq/cancel-async-tasks__yLdV9YT/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-opfp2zfq/cancel-async-tasks__yLdV9YT/result.json`
- Trajectory SHA-256: `92a1611edebd44051fe6c7f66e2bd035cf241e464ace8d0d6fa4b3e93ec478f9`

### 007-E3

Run 007, eval; task `terminal-bench/openssl-selfsigned-cert`. Started `2026-11-26T10:43:52.537418Z`, finished `2026-11-26T10:45:38.801692Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-007/archives/eval/shard_b41ad825f6dd4824be9b8b90ac907433.tar.zst`
- Trajectory member: `easyppo-trial-c50lzd86/openssl-selfsigned-cert__SKgckKL/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-c50lzd86/openssl-selfsigned-cert__SKgckKL/result.json`
- Trajectory SHA-256: `c32e9a96c9eab4e4f6507ba9a84692ac8c0fe28eb0a06b1b8bad5e0f3290ef1f`

### 008-T1

Run 008, train; task `rts_task_e1c8c5fa243d311f29c1d6b6`. Started `2026-11-26T19:48:03.667351Z`, finished `2026-11-26T19:55:10.612999Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-008/archives/train/shard_440090c143bd4edd9cdb614fb39d40de.tar.zst`
- Trajectory member: `easyppo-trial-0d5unvva/rts_task_e1c8c5fa243d311f29c1d6b__SkNneYZ/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-0d5unvva/rts_task_e1c8c5fa243d311f29c1d6b__SkNneYZ/result.json`
- Trajectory SHA-256: `83de771c8050cae8a556db850cf843e65b4d30c52c84345ac4928d3a0e0ca647`

### 008-T2

Run 008, train; task `tw_102792`. Started `2026-11-26T19:48:15.560450Z`, finished `2026-11-26T19:52:05.149674Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-008/archives/train/shard_f5e17599106b4dfc93c544ae38a3f696.tar.zst`
- Trajectory member: `easyppo-trial-qjf2vzxb/tw_102792__zvqrRar/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-qjf2vzxb/tw_102792__zvqrRar/result.json`
- Trajectory SHA-256: `13746789f7946ef4c6428ab7b888541fbe269f1684175afdbe2495504ba85a28`

### 008-T3

Run 008, train; task `elastic__curator-603`. Started `2026-11-26T19:52:50.888743Z`, finished `2026-11-26T20:01:06.100876Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-008/archives/train/shard_b108c3619d9b4f4f9363084571893dd5.tar.zst`
- Trajectory member: `easyppo-trial-qxz_jqrb/elastic__curator-603__2uSnhJY/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-qxz_jqrb/elastic__curator-603__2uSnhJY/result.json`
- Trajectory SHA-256: `b37245902c0deec7046d23edcab4d27948ceb8ccb61c85393afd59ed8b1d556c`

### 008-E1

Run 008, eval; task `terminal-bench/headless-terminal`. Started `2026-11-26T20:19:45.124633Z`, finished `2026-11-26T20:22:39.083872Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-008/archives/eval/shard_30b28a4b443f458bbcff8b0ad7a1d65a.tar.zst`
- Trajectory member: `easyppo-trial-mydeqbj2/headless-terminal__ATDpB8V/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-mydeqbj2/headless-terminal__ATDpB8V/result.json`
- Trajectory SHA-256: `674bccbc6fbb32934d1012220b9913df7ab57299228b1b4dffbf176a9fcaca70`

### 008-E2

Run 008, eval; task `terminal-bench/pypi-server`. Started `2026-11-26T20:44:42.652181Z`, finished `2026-11-26T20:46:48.266706Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-008/archives/eval/shard_da8023da97684e7b97437a1cad0c1a39.tar.zst`
- Trajectory member: `easyppo-trial-e3nn09xl/pypi-server__VGU7YE8/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-e3nn09xl/pypi-server__VGU7YE8/result.json`
- Trajectory SHA-256: `2aadfc7b46bdf4f82fc10093db088395599a156dabdeb5b8d1ee6553dbd01f39`

### 008-E3

Run 008, eval; task `terminal-bench/git-leak-recovery`. Started `2026-11-26T20:18:05.678979Z`, finished `2026-11-26T20:19:48.149404Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-008/archives/eval/shard_7def955a050d4fc79dad94013790252d.tar.zst`
- Trajectory member: `easyppo-trial-k2fnfpct/git-leak-recovery__b32ZvWa/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-k2fnfpct/git-leak-recovery__b32ZvWa/result.json`
- Trajectory SHA-256: `59224c5df04e6aef8c20521316bf88b92bc260de3dec613d2310a103a10d07a2`

### 009-T1

Run 009, train; task `tw_345797`. Started `2026-11-27T22:52:09.944209Z`, finished `2026-11-27T22:54:21.755155Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-009/archives/train/shard_56473516a02a4207b41ad54b41725570.tar.zst`
- Trajectory member: `easyppo-trial-tm38l23b/tw_345797__UiULb8A/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-tm38l23b/tw_345797__UiULb8A/result.json`
- Trajectory SHA-256: `1772714b80243142c95da52308569c7d8b4e070684c88a5891baf4c55f054757`

### 009-T2

Run 009, train; task `tw_147333`. Started `2026-11-27T22:52:06.683026Z`, finished `2026-11-27T22:54:09.152563Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-009/archives/train/shard_e43a7eb4324f4a10919ddf86afe46e3a.tar.zst`
- Trajectory member: `easyppo-trial-ccf6he7p/tw_147333__StfzD4R/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-ccf6he7p/tw_147333__StfzD4R/result.json`
- Trajectory SHA-256: `f30c2fca7cf6ffd1d49524c3d004120085086a160540d4bae13bbde6bcb9885a`

### 009-T3

Run 009, train; task `task_003732_d381586c`. Started `2026-11-27T22:52:12.024043Z`, finished `2026-11-27T22:54:38.201023Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-009/archives/train/shard_f339c67377884159a30cac9cc49ad003.tar.zst`
- Trajectory member: `easyppo-trial-ix3iei12/task_003732_d381586c__uaszr8p/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-ix3iei12/task_003732_d381586c__uaszr8p/result.json`
- Trajectory SHA-256: `f57257c57a0f53e22e559a9b75eba7934fafc2fa16bd0423eb8dd402527d7a8e`

### 009-E1

Run 009, eval; task `terminal-bench/cancel-async-tasks`. Started `2026-11-27T22:52:31.935851Z`, finished `2026-11-27T22:54:27.578262Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-009/archives/eval/shard_c70de6057ccb4577811b8d79fc5df8cf.tar.zst`
- Trajectory member: `easyppo-trial-ilrc9hra/cancel-async-tasks__HHqs6YX/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-ilrc9hra/cancel-async-tasks__HHqs6YX/result.json`
- Trajectory SHA-256: `cc18809938a059bda849e5272fc4226d90990e88c43825a59afb2411afb8f517`

### 010-T1

Run 010, train; task `task_000318_4bf545ba`. Started `2026-11-27T23:19:33.649017Z`, finished `2026-11-27T23:26:15.737113Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-010/archives/train/shard_5d1dfc5b00214fa1a3e7f65595df1cb9.tar.zst`
- Trajectory member: `easyppo-trial-7vj8d6no/task_000318_4bf545ba__NQgoqPz/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-7vj8d6no/task_000318_4bf545ba__NQgoqPz/result.json`
- Trajectory SHA-256: `208edf5ea5535feeb8eaeb8ae94f7e9a4f32840e0f6bb86d548bafae525601a4`

### 010-T2

Run 010, train; task `tw_432894`. Started `2026-11-27T23:25:22.644577Z`, finished `2026-11-27T23:30:42.144952Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-010/archives/train/shard_c9ea74896460443189b81185aba20d91.tar.zst`
- Trajectory member: `easyppo-trial-ldnlc6xl/tw_432894__LJbHRwB/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-ldnlc6xl/tw_432894__LJbHRwB/result.json`
- Trajectory SHA-256: `3776cd48041c52c10b37ef0c2e6c150f66447b77256a00c45f0ece8e5eec40c9`

### 010-T3

Run 010, train; task `task_003657_4ca05b86`. Started `2026-11-27T23:37:17.591954Z`, finished `2026-11-27T23:40:00.151435Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-010/archives/train/shard_c0e9c00bf99f42d19f9dcf6a469bdcb2.tar.zst`
- Trajectory member: `easyppo-trial-xxcu8kcn/task_003657_4ca05b86__mSsBwqK/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-xxcu8kcn/task_003657_4ca05b86__mSsBwqK/result.json`
- Trajectory SHA-256: `508237dddbb8549a2f6b4af365fd3958262b5c7ca98bf0e05c687093adc98337`

### 010-E1

Run 010, eval; task `terminal-bench/openssl-selfsigned-cert`. Started `2026-11-27T23:43:42.320521Z`, finished `2026-11-27T23:45:56.301118Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-010/archives/eval/shard_11ff26f3e1964ad0879a41497bacb5a1.tar.zst`
- Trajectory member: `easyppo-trial-3xl6xtk6/openssl-selfsigned-cert__6pa6JmX/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-3xl6xtk6/openssl-selfsigned-cert__6pa6JmX/result.json`
- Trajectory SHA-256: `c79672a201140313452ff3ba82ccbf9ba912e9120709e3b2fed3e635cfe9ffd9`

### 010-E2

Run 010, eval; task `terminal-bench/kv-store-grpc`. Started `2026-11-27T23:35:42.380687Z`, finished `2026-11-27T23:38:26.374638Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-010/archives/eval/shard_fa7feb5760ae4aadaba2a0b1059ec7c7.tar.zst`
- Trajectory member: `easyppo-trial-9dj2eqtw/kv-store-grpc__8CHyQhz/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-9dj2eqtw/kv-store-grpc__8CHyQhz/result.json`
- Trajectory SHA-256: `819e4f99aa678b2a58f5c0b2cb79bc6fec5e7ad5b6b28f34af88d7843cbd674b`

### 010-E3

Run 010, eval; task `terminal-bench/configure-git-webserver`. Started `2026-11-27T23:19:54.336432Z`, finished `2026-11-27T23:23:08.558969Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-010/archives/eval/shard_77861f97d82140fea867df5a895fa7e9.tar.zst`
- Trajectory member: `easyppo-trial-ydclkl4c/configure-git-webserver__akrfXsB/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-ydclkl4c/configure-git-webserver__akrfXsB/result.json`
- Trajectory SHA-256: `09267ca9bae1469fc1119a56b5bb6b6302341e355e14a797083a22bab94bc6cc`

### 011-T1

Run 011, train; task `task_003732_d381586c`. Started `2026-11-28T00:16:15.748728Z`, finished `2026-11-28T00:18:43.497860Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-011/archives/train/shard_e67fd4df98b04d83bc3d5b681fc99683.tar.zst`
- Trajectory member: `easyppo-trial-9bvuxdql/task_003732_d381586c__sVA8SBB/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-9bvuxdql/task_003732_d381586c__sVA8SBB/result.json`
- Trajectory SHA-256: `5cd8c65e7d39625377aa19aa030bfd6c049487f1c9e30af219c526a4ebe869c2`

### 011-T2

Run 011, train; task `task_003732_d381586c`. Started `2026-11-28T00:16:14.775048Z`, finished `2026-11-28T00:18:40.699159Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-011/archives/train/shard_e67fd4df98b04d83bc3d5b681fc99683.tar.zst`
- Trajectory member: `easyppo-trial-d1aem9fu/task_003732_d381586c__KTYgtns/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-d1aem9fu/task_003732_d381586c__KTYgtns/result.json`
- Trajectory SHA-256: `243efb0be6fc621d3c6905a3b3f7c703c73907b9197d23b56353071efca1327a`

### 011-T3

Run 011, train; task `task_003732_d381586c`. Started `2026-11-28T00:16:13.928434Z`, finished `2026-11-28T00:18:59.803032Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-011/archives/train/shard_73326ad0a7ba4da4a2339a746ff01efe.tar.zst`
- Trajectory member: `easyppo-trial-hau8y833/task_003732_d381586c__v8Xdq3g/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-hau8y833/task_003732_d381586c__v8Xdq3g/result.json`
- Trajectory SHA-256: `641dc62aa858f725b80613fde74a24432faa8cad6aa0f7f08210d64ebe07fc4a`

### 011-E1

Run 011, eval; task `terminal-bench/cancel-async-tasks`. Started `2026-11-28T00:16:20.066711Z`, finished `2026-11-28T00:18:21.384306Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-011/archives/eval/shard_1f40378f5cb44f318b0c4412a6bcba2f.tar.zst`
- Trajectory member: `easyppo-trial-3yoie0is/cancel-async-tasks__QHXRhYo/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-3yoie0is/cancel-async-tasks__QHXRhYo/result.json`
- Trajectory SHA-256: `72ee4aaaf2dbf89558851d95c8ea62fdaadc3ac6d2acaf4ffbb614aa401e4ddf`

### 011-E2

Run 011, eval; task `terminal-bench/cancel-async-tasks`. Started `2026-11-28T00:16:18.697904Z`, finished `2026-11-28T00:19:10.205031Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-011/archives/eval/shard_77142206dbb94a47960b2596ab0145d3.tar.zst`
- Trajectory member: `easyppo-trial-8ej06__4/cancel-async-tasks__EA9PgmY/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-8ej06__4/cancel-async-tasks__EA9PgmY/result.json`
- Trajectory SHA-256: `682c45cf88ae969f94e2a4c9769f41b4f2e1f45b63fe473ad6b1ac0574f78913`

### 012-T1

Run 012, train; task `task_001011_daf5764a`. Started `2026-11-29T14:40:41.069381Z`, finished `2026-11-29T14:43:32.972433Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-012/archives/train/shard_2a88247b1ff645f9b40f436f3b79e710.tar.zst`
- Trajectory member: `easyppo-trial-v1plgn83/task_001011_daf5764a__LrDpo7L/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-v1plgn83/task_001011_daf5764a__LrDpo7L/result.json`
- Trajectory SHA-256: `ec0b08feb1864ef7773db10ffb677df0744b32ddb6c72a0fa42207dfe0802185`

### 012-T2

Run 012, train; task `task_006486_83be373e`. Started `2026-11-28T02:38:45.681712Z`, finished `2026-11-28T02:43:14.540724Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-012/archives/train/shard_d3d43c6165d242c29ac0711284336f06.tar.zst`
- Trajectory member: `easyppo-trial-8d63d_a3/task_006486_83be373e__yrKjHSM/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-8d63d_a3/task_006486_83be373e__yrKjHSM/result.json`
- Trajectory SHA-256: `679ba5a9a87b5addcb1c07ef2e3e3adbc9c41ac5af274e0d1b8d6b59580b028d`

### 012-T3

Run 012, train; task `task_003209_8bd1fcc5`. Started `2026-11-28T09:11:52.961707Z`, finished `2026-11-28T09:16:21.839410Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-012/archives/train/shard_a406cea8e71a440ab8c71793c401cf73.tar.zst`
- Trajectory member: `easyppo-trial-b5ur1bw5/task_003209_8bd1fcc5__s2ujQKK/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-b5ur1bw5/task_003209_8bd1fcc5__s2ujQKK/result.json`
- Trajectory SHA-256: `3def5e7c0d96cea40584968c8b4bfa4ff82d4e540a5184f0bdd0f9105d578c39`

### 012-E1

Run 012, eval; task `terminal-bench/sqlite-with-gcov`. Started `2026-11-28T23:56:29.476630Z`, finished `2026-11-29T00:01:28.284087Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-012/archives/eval/shard_352832bbac214aaa82bffb89f45a608d.tar.zst`
- Trajectory member: `easyppo-trial-bvk4htd5/sqlite-with-gcov__wnoxgVR/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-bvk4htd5/sqlite-with-gcov__wnoxgVR/result.json`
- Trajectory SHA-256: `ba9c10ad53c56dfc3807e1e96496117695ff028ad5a32c51bc304df954de20ad`

### 012-E2

Run 012, eval; task `terminal-bench/pypi-server`. Started `2026-11-28T23:51:52.255351Z`, finished `2026-11-28T23:54:09.910645Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-012/archives/eval/shard_f5f0ceff2b7746d7bce3baca2e48d596.tar.zst`
- Trajectory member: `easyppo-trial-vt1w2rjf/pypi-server__svArsjL/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-vt1w2rjf/pypi-server__svArsjL/result.json`
- Trajectory SHA-256: `ecdd1d5df7601efe5511e636bed17a2a7fd6b9a079dd5da5da2e51c2bf9de55c`

### 012-E3

Run 012, eval; task `terminal-bench/modernize-scientific-stack`. Started `2026-11-29T12:49:05.886320Z`, finished `2026-11-29T12:51:44.497676Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-012/archives/eval/shard_bfb09189d37647a29b665159d7c39658.tar.zst`
- Trajectory member: `easyppo-trial-73jjr0p_/modernize-scientific-stack__R2i2wSj/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-73jjr0p_/modernize-scientific-stack__R2i2wSj/result.json`
- Trajectory SHA-256: `8c880f33a4adad7fb50a13aff1d83fea61c293e277867c608239859ea8da3b51`

### 013-T1

Run 013, train; task `security_20260614_141608_001`. Started `2026-11-30T20:23:00.792725Z`, finished `2026-11-30T20:24:38.499715Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-013/archives/train/shard_7901184a6edf4564a04710a5cfeae5e7.tar.zst`
- Trajectory member: `easyppo-trial-7zh37b64/security_20260614_141608_001__NkoHjFe/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-7zh37b64/security_20260614_141608_001__NkoHjFe/result.json`
- Trajectory SHA-256: `5b55ff65938fafabc270a549c44957915889bf13250845040209f3288efa21fc`

### 013-T2

Run 013, train; task `tw_96480`. Started `2026-11-30T19:49:43.089955Z`, finished `2026-11-30T19:56:39.734746Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-013/archives/train/shard_1fb8fc740a7446939787d0cf6ca5e1f9.tar.zst`
- Trajectory member: `easyppo-trial-amkss5fx/tw_96480__gKiaoBV/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-amkss5fx/tw_96480__gKiaoBV/result.json`
- Trajectory SHA-256: `45c2089d0509e22fdd0af4aa3abe50c002a3c1ec4556cf8524f4b23e3fd2fb09`

### 013-T3

Run 013, train; task `task_003538_037af2cd`. Started `2026-11-30T20:30:53.558944Z`, finished `2026-11-30T20:32:54.030292Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-013/archives/train/shard_7212e8d477e84d43bffb289a711dab2c.tar.zst`
- Trajectory member: `easyppo-trial-bd9ncuqe/task_003538_037af2cd__TyW3zWh/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-bd9ncuqe/task_003538_037af2cd__TyW3zWh/result.json`
- Trajectory SHA-256: `f50b8bbf60d48bf68466f2e8375f5feb4754e196904f522309857e98e566685b`

### 013-E1

Run 013, eval; task `terminal-bench/largest-eigenval`. Started `2026-11-30T20:05:39.927398Z`, finished `2026-11-30T20:16:23.092559Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-013/archives/eval/shard_a9a8b4ce4bbd4b93810e5edbab0cc200.tar.zst`
- Trajectory member: `easyppo-trial-6uy1edse/largest-eigenval__8u69gNL/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-6uy1edse/largest-eigenval__8u69gNL/result.json`
- Trajectory SHA-256: `0da3d5fc039dc9f4747ffd8841a9e2a74194f92d74970188686203fab0d34b43`

### 013-E2

Run 013, eval; task `terminal-bench/nginx-request-logging`. Started `2026-11-30T20:13:01.006971Z`, finished `2026-11-30T20:14:52.024978Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-013/archives/eval/shard_2c9626cc8c6642acad3363e6af98b9ca.tar.zst`
- Trajectory member: `easyppo-trial-1n5pndgs/nginx-request-logging__JrZbzmy/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-1n5pndgs/nginx-request-logging__JrZbzmy/result.json`
- Trajectory SHA-256: `99f3900ff46a0680e12e90fe59a145f725dda6e0ed282b0979a2129f53952222`

### 013-E3

Run 013, eval; task `terminal-bench/nginx-request-logging`. Started `2026-11-30T20:13:07.316461Z`, finished `2026-11-30T20:14:49.432182Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-013/archives/eval/shard_9f13cde41d734b408b015736a35a24c6.tar.zst`
- Trajectory member: `easyppo-trial-vreivvt8/nginx-request-logging__R5955bM/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-vreivvt8/nginx-request-logging__R5955bM/result.json`
- Trajectory SHA-256: `52fc4b69dbd40bcaf912e2fe19aa5b804d7199e2a6e4aae9d68ac29eb9f37ddf`

### 014-T1

Run 014, train; task `software-engineering_20260414_080620_023`. Started `2026-12-01T18:47:13.921725Z`, finished `2026-12-01T18:50:14.213841Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-014/archives/train/shard_6946a47f7b0743789ef7c7b85fa7b246.tar.zst`
- Trajectory member: `easyppo-trial-_dpxvkev/software-engineering_20260414_08__rLtvHXR/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-_dpxvkev/software-engineering_20260414_08__rLtvHXR/result.json`
- Trajectory SHA-256: `c150732a6eefb1fda24e9abdba17ebf340579e03dd75e1cbea97496658f65593`

### 014-T2

Run 014, train; task `pypa__setuptools-4676`. Started `2026-12-01T18:56:57.606887Z`, finished `2026-12-01T18:59:12.963720Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-014/archives/train/shard_c5d33aef63504a5b83554de24eba9c8c.tar.zst`
- Trajectory member: `easyppo-trial-wwwpd0bq/pypa__setuptools-4676__qRHtTKE/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-wwwpd0bq/pypa__setuptools-4676__qRHtTKE/result.json`
- Trajectory SHA-256: `dd667cf981a3ca8e3b01287eb9cd2d416945a5538e6b21462ac4351438d5ac23`

### 014-T3

Run 014, train; task `tw_42586`. Started `2026-12-01T19:38:36.779424Z`, finished `2026-12-01T19:40:22.173555Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-014/archives/train/shard_8bf1cf306d424b12b8a3bb5d2e352344.tar.zst`
- Trajectory member: `easyppo-trial-ulowvadr/tw_42586__ybd72Uv/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-ulowvadr/tw_42586__ybd72Uv/result.json`
- Trajectory SHA-256: `8cf4e9764834dd7e1d02441954ecea9aa23857b00a8213a71854438654a0ae2b`

### 014-E1

Run 014, eval; task `terminal-bench/configure-git-webserver`. Started `2026-12-01T18:23:53.962339Z`, finished `2026-12-01T18:30:17.187486Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-014/archives/eval/shard_7d25e03f52d9453bb42a8ed774c7e660.tar.zst`
- Trajectory member: `easyppo-trial-np231d7k/configure-git-webserver__hXQWtbp/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-np231d7k/configure-git-webserver__hXQWtbp/result.json`
- Trajectory SHA-256: `ee9aa308be5f06be7530d89fe4903e3d99d75fca0649b64b77d59971854016ac`

### 014-E2

Run 014, eval; task `terminal-bench/git-multibranch`. Started `2026-12-01T18:35:28.955701Z`, finished `2026-12-01T18:43:48.336953Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-014/archives/eval/shard_e10969e8a217449d8f752169fcc3d02a.tar.zst`
- Trajectory member: `easyppo-trial-mpq81wh4/git-multibranch__uZQVrDP/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-mpq81wh4/git-multibranch__uZQVrDP/result.json`
- Trajectory SHA-256: `60d62841a81dfb7607998e15647a9dd2f186a9f043d298962c6e5afb0888e219`

### 014-E3

Run 014, eval; task `terminal-bench/fix-git`. Started `2026-12-01T18:32:17.186937Z`, finished `2026-12-01T18:35:38.700113Z`.

- Archive: `/mnt/easyppo/outputs/tb21-9b-full-detach-2n-b200-014/archives/eval/shard_93d0e54b57fd423890af22fbfda53d4c.tar.zst`
- Trajectory member: `easyppo-trial-uzt5tx26/fix-git__hbG83sD/agent/easyppo-trajectory.json`
- Result member: `easyppo-trial-uzt5tx26/fix-git__hbG83sD/result.json`
- Trajectory SHA-256: `2a9dc22527eaf9589de826c76659cebbfd3bca1e75745a23f0b423a9b7a36cb9`
