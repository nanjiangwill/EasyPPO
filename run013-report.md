# Run013 successful trajectory report

Run013 produced successful task solutions with error recovery and context compaction before a distributed batch-packing exception stopped training. This report examines eight randomly selected successful episodes: four AgentPick training episodes and four Terminal-Bench 2.1 evaluation episodes. The sample contains no repetition flags under the repository's detector, but it is selected for success and cannot establish the run's overall reliability.

**These are base-policy trajectories.** Run013 completed two critic-only rollout batches, totaling 16 critic optimizer updates. The actor had not started updating. All recorded training-call weight spans in the four sampled training episodes are version `0`; evaluation used the baseline snapshot. The findings therefore do not show PPO improving or degrading the actor.

## Run and failure context

- Run: `tb21-9b-full-detach-2n-b200-013`, November 30, 2026 UTC.
- [W&B run](https://forge.coreweave.com/wandb/nan-playground/miles-terminus_ppo/runs/tb21-9b-full-detach-2n-b200-013).
- Model: `Qwen/Qwen3.5-9B`, pinned revision `c202236235762e1c871ad0ccb60c8ee5ba337b9a`; fresh initialization.
- Code: upstream `1f2d243c4`, local launch revision `25e4eee8605235b0a037226ba203e1bfc0843829`.
- Allocation: 16 B200 GPUs, with six shared by actor and critic, eight for training rollout, and two for evaluation.
- Recipe: `full_detach`, eight critic updates per full rollout batch, 30 critic-only warmup batches, critic token budget 196,608. Saving and evaluation were configured every five rollout batches.
- First critic update completed at 20:18:20 UTC. Last completed update was critic step index 15 at 20:40:47 UTC, with value loss 0.869508 and gradient norm 55.8275.
- Fatal exception at 20:42:33 UTC while preparing rollout index 2: `Cannot align packed microbatches across DP ranks under the token budget`, raised in `miles/ray/rollout/train_data_conversion.py:593` on the critic packing path.
- No training checkpoint was published: `latest_complete_ppo_checkpoint.txt` remained `-1`; there was no critic checkpoint directory. The first scheduled save would have followed batch five.

The fatal traceback identifies a packing failure. Earlier allocator OOM warnings recovered, and optimizer updates completed afterward. A task-image build failure and a live-log archive race also occurred, but neither is the exception that terminated the driver.

## Sampling and scope

On December 1, 2026, the reader indexed all 313 persisted archive shards: 194 training shards and 119 evaluation shards. It read **2,772 training results** and **403 evaluation results**. Of those, **840 training results** and **80 evaluation results** had `verifier_result.rewards.reward == 1` and no `exception_info`.

For each role independently, the reader sorted eligible episodes by `(archive path, trial path)` and selected four with `random.Random(1313).sample(eligible, 4)`. Selection was at the episode level, without replacement. Two draws happened to select the same evaluation task; they are retained rather than replaced to make the sample look more diverse. There are eight episodes covering seven distinct tasks.

The archive population includes asynchronous work beyond the two consumed training batches and shutdown cancellations. It is not the set of episodes used in optimizer updates. The evaluation archive also falls short of the planned 89 × 5 = 445 trials, and W&B had no completed aggregate evaluation in the inspected summary. These counts must not be reported as a completed benchmark score or used to compare training and evaluation accuracy.

All eight selected episodes have verifier reward 1, `exit_status=Submitted`, `truncated=false`, zero recorded truncated turns, zero recorded format-error counters, and `critic_memory_exact=true`. This does not imply that their first implementations were correct or that every parser warning would increment the format-error counter.

## Sample overview

Generated tokens include summary generation. Calls include summary calls. Commands use the recorded `n_commands` counter. Duration is elapsed trial time from `started_at` through `finished_at`, including setup and verification; it is not pure model inference time.

| Episode | Role | Generated tokens | Model calls | Commands | Compactions | Minutes |
|---|---|---:|---:|---:|---:|---:|
| Configuration ETL | train | 18,532 | 30 | 29 | 1 | 5.79 |
| C++ distribution fitter | train | 7,717 | 12 | 20 | 0 | 3.65 |
| OCR and model API | train | 7,188 | 22 | 20 | 0 | 3.00 |
| Setuptools debug ABI | train | 3,635 | 12 | 10 | 0 | 1.88 |
| Binary analysis task | eval | 19,924 | 49 | 46 | 3 | 6.63 |
| Eigenvalue solver, long path | eval | 23,733 | 40 | 35 | 2 | 10.72 |
| Portfolio C extension | eval | 5,149 | 11 | 9 | 0 | 4.87 |
| Eigenvalue solver, short path | eval | 5,428 | 16 | 12 | 0 | 4.39 |

Together the sample contains **91,306 generated tokens, 192 model calls, 14 actor context segments, and six compactions**. The eight histories range from 10,073 to 51,057 critic input tokens, well below the run's 196,608-token ceiling. This successful sample does not recreate the long-history distribution that triggered the packer failure.

## Training episode findings

### Configuration ETL

Task `task_002307_b945c419`, trial suffix `JGakWyk`.

The agent inspected mixed JSON and CSV configuration files, wrote `/home/user/process_configs.py`, and tried to normalize timestamps, map schema fields, deduplicate records, and emit sorted JSON plus a pipeline log. Its first execution failed with `AttributeError: 'NoneType' object has no attribute 'replace'`: the timestamp mapping did not correctly handle the CSV schema.

It inspected the raw CSV with `csv.DictReader`, revised the mapping, and continued across one compaction at call 16. The summary retained the file paths and the mapping problem. Later calls re-read the files and corrected the output. Recorded terminal output confirms **six raw records became three unique records**, with `[INFO] Processed 6 raw records. Exported 3 unique records.` The independent verifier reported **2 passed**.

This is a successful recovery trajectory, but an inefficient one: multiple complete rewrites and repeated file inspection preceded success. It also deleted its own generated output and log during debugging. The verifier pass covers the task's final state, not a general guarantee that repeated production executions preserve every historical log entry.

### C++ distribution fitter

Task `task_007169_83929304`, trial suffix `VdRwbXe`.

The agent built a CMake/C++11 project to solve `lambda * exp(lambda) = 15`, construct a normalized truncated Poisson distribution, and compare it with a CSV empirical distribution using KL divergence. The first build used the nonexistent `std::factorial`, producing a compiler error. After replacing it with a local helper, the program still produced invalid output because it read the CSV's state-index column as probabilities.

The agent added diagnostic output, saw `P values: 0 1 2 3 4` and a NaN term, then corrected the CSV column selection. The final terminal read of `/home/user/kl_result.txt` was **`0.045819`**. The verifier reported **5 passed**. This example shows compiler feedback and intermediate numerical output leading to concrete repairs without compaction.

### OCR and model API

Task `task_000318_4bf545ba`, trial suffix `fs2neWC`.

The agent used Tesseract to read a task-provided rules image, inspected sensor data and a PyTorch state dict, and reconstructed a `3 → 16 → 8 → 1` MLP. It wrote a Flask service for `/stats` and `/predict` with the authentication required by the task.

The initial service crashed during data cleaning with an `Index`/`DataFrame` misuse. The agent rewrote that section and restarted the service. Terminal responses then showed **two dropped outliers, two imputations**, and a numerical prediction. It also sent an unauthenticated request to check rejection. The verifier reported **3 passed**. The task's fixed authentication string is omitted here.

### Setuptools debug ABI

Task `pypa__setuptools-4676`, trial suffix `u3vVSUe`.

The agent inspected `setuptools/command/bdist_wheel.py`, added a `hasattr(sys, "gettotalrefcount")` check that appends `d` to the CPython ABI tag for a debug build, compiled the Python file, and reviewed the diff. This was the shortest selected training episode: **3,635 generated tokens and 10 commands**.

The agent's own visible checks were syntax compilation and diff inspection. The subsequent verifier logs recorded passing tests, including a chunk ending **25 passed**, and `pytest_rc.txt` reported `chunk_0=0`, `chunk_1=0`, `worst=0`. The reward is supported by the verifier, rather than solely by the agent's final claim.

## Evaluation episode findings

### Binary analysis task

Task `terminal-bench/vulnerable-secret`, trial suffix `9hRjhKf`.

Inside the benchmark sandbox, the agent inspected the supplied executable with `strings`, `objdump`, and `readelf`, encountered unavailable debugging tools, and eventually decoded the task's embedded secret from the binary data. It wrote the required answer file. The verifier reported **3 passed**, including the expected-content and file-format checks. The answer string is omitted.

This episode crossed **three compactions** at calls 18, 32, and 46. It revisited binary inspection commands after summaries and had some malformed-looking summary prose, but completed successfully. The compression-based repetition detector did not flag it. Repeated investigation and wasted actions can therefore exist even when the repetition metric is zero.

### Eigenvalue solver with a long search path

Task `terminal-bench/largest-eigenval`, trial suffix `8u69gNL`.

The task required a dominant eigenpair for small, potentially nonsymmetric real matrices, including complex eigenpairs, faster than the provided NumPy reference. The agent first tried power iteration and repeatedly revised it after convergence and residual checks failed. Two compactions occurred at calls 13 and 23. The summaries preserved the unresolved convergence problem, although the second also carried action-plan/XML formatting.

At call 29 it switched to `scipy.linalg.eig`, selected the largest-magnitude eigenvalue, and re-ran the supplied evaluation. Final residual checks reached approximately machine precision. The independent verifier reported **27 passed**, spanning eigenpair correctness, dominance, and speed tests for matrix sizes 2 through 10.

Success required **23,733 generated tokens, 40 calls, 35 commands, and 10.72 minutes**. The repeated attempts changed algorithms and were driven by feedback; no individual call or assistant-only segment crossed the repetition detector's threshold.

### Portfolio C extension

Task `terminal-bench/portfolio-optimization`, trial suffix `FjPN2cq`.

The agent inspected the baseline and skeleton files, implemented the risk/return computation in a NumPy-aware C extension, supplied a Python wrapper, built it with `python3 setup.py build_ext --inplace`, and ran `python3 benchmark.py`. It completed without compaction in **5,149 generated tokens and nine commands**.

The verifier reported **6 passed**, including correctness and performance/scalability cases at 5,000, 6,000, and 8,000 assets. This is the clearest direct implementation/build/verify path in the evaluation sample.

### Eigenvalue solver with a short search path

The second draw of `terminal-bench/largest-eigenval`, trial suffix `f7A8Y8s`, inspected the same task files, compared SciPy and NumPy, installed SciPy, and moved directly to `scipy.linalg.eig`. It used **5,428 generated tokens, 16 calls, 12 commands, no compaction, and 4.39 minutes**. Its verifier also reported **27 passed**.

The long attempt used **4.37 times as many generated tokens** and roughly **2.44 times the elapsed trial time**, despite reaching the same library-based solution and verifier outcome. This is a useful example of solution-path variance under the same baseline policy. Two attempts do not estimate a task-level efficiency distribution, and their elapsed times include different runtime conditions.

## Compaction and repetition findings

The six summary calls produced 428; 781, 602, 911; and 534, 1,374 tokens across the ETL, binary-analysis, and long-eigenvalue episodes respectively. All are below the configured 6,144-token summary cap. Subsequent calls demonstrate continued task progress after each of those compactions.

Using the run's tokenizer and its `miles/utils/metric_utils.py` detector:

- **0/192 individual model calls** were flagged as repetitive.
- **0/14 assistant-only context segments** were flagged.
- **0/14 full response segments**, including environment/context tokens, were flagged.
- **0/14 environment-only segments** were flagged.

The detector looks for a highly compressible 10,000-character window, with zlib compression ratio above 10 and at most 32 sampled windows. Short outputs cannot trigger it. A zero flag is not evidence that every action was useful: several traces revisit files, repeat tests, or retry unsuccessful approaches. This is also a success-conditioned sample of a fresh actor, so it cannot establish that run012's later-training repetition problem has been resolved.

## Practical conclusions and follow-up questions

1. **Keep outcome and process quality separate.** All eight episodes have externally recorded success, but successful paths range from a short patch to lengthy trial-and-error. Track generated tokens, command counts, and compactions alongside reward.
2. **Compaction can preserve useful state.** These three compacted successes retained enough context to finish. Some summaries contain action/XML boilerplate; a broader success/failure comparison would show whether that formatting correlates with repeated work or lost state. Do not change summary semantics from these eight examples alone.
3. **Preserve training integrity when fixing packing.** The new upstream commits `1c3e03da4` and `ea2057c55` rebalance episodes and improve packing. The successful trace sample neither validates the failing production batch nor justifies dropping more trajectories. A failed-packing diagnostic should include per-rank row lengths, step membership, and token budgets so the exact layout can be replayed.
4. **Separate runtime failures from model errors.** Run013's driver exception was a packer error. Within task episodes, a compiler error or failed candidate implementation can be useful learning feedback if the agent recovers. Missing images, archive races, and cancelled sandboxes need separate infrastructure accounting.
5. **Next behavioral comparison:** after actor updates begin in a stable run, compare base and trained snapshots on the same tasks and decoding settings. Sample failures as well as successes, and measure assistant-only repetition separately from terminal output.

## Trace provenance

Archives live in the `easyppo-terminal-assets-v2` volume. Each entry below gives the archive, the complete trial member path, and the SHA-256 of the original `easyppo-trajectory.json` bytes. The sibling `result.json`, `agent/trajectory.json`, and `verifier/` files support outcomes and command observations. Raw traces remain in the volume and the private local analysis artifacts; this report contains selected evidence only.

### 1 Configuration ETL

- Task: `task_002307_b945c419`.
- Archive: `outputs/tb21-9b-full-detach-2n-b200-013/archives/train/shard_c6102215277d43e7bad57f4ba7461b79.tar.zst`.
- Trace member: `easyppo-trial-tyu1skxi/task_002307_b945c419__JGakWyk/agent/easyppo-trajectory.json`.
- Trace SHA-256: `cf88d8bc8ebf0f2e4383c14e7dcca4f83873dd8760a2f7c1bc300bcb6b0a24eb`.
- Trial time: 2026-11-30T20:01:43.911484Z to 2026-11-30T20:07:31.456411Z.

### 2 C++ distribution fitter

- Task: `task_007169_83929304`.
- Archive: `outputs/tb21-9b-full-detach-2n-b200-013/archives/train/shard_749cc30667e246a9bee6e832136ee631.tar.zst`.
- Trace member: `easyppo-trial-mmot72za/task_007169_83929304__VdRwbXe/agent/easyppo-trajectory.json`.
- Trace SHA-256: `e0df2596f11e50898604499f21539d92023c7a57720014a0955f9a69af7fb4bf`.
- Trial time: 2026-11-30T19:59:09.662789Z to 2026-11-30T20:02:48.427510Z.

### 3 OCR and model API

- Task: `task_000318_4bf545ba`.
- Archive: `outputs/tb21-9b-full-detach-2n-b200-013/archives/train/shard_3e02b312e9494265b90c871fbbca623c.tar.zst`.
- Trace member: `easyppo-trial-srgjwlti/task_000318_4bf545ba__fs2neWC/agent/easyppo-trajectory.json`.
- Trace SHA-256: `4f6007a061ab046a4556cfe1013dbc7284fe55cd48833e141b66aaf0b65fbd9e`.
- Trial time: 2026-11-30T19:55:27.549330Z to 2026-11-30T19:58:27.755755Z.

### 4 Setuptools debug ABI

- Task: `pypa__setuptools-4676`.
- Archive: `outputs/tb21-9b-full-detach-2n-b200-013/archives/train/shard_d2e062e2c73a45f99f1a7f1eeb4722b7.tar.zst`.
- Trace member: `easyppo-trial-q8o4xpr8/pypa__setuptools-4676__u3vVSUe/agent/easyppo-trajectory.json`.
- Trace SHA-256: `db905f45adeaece87691b217ed9882505c5cabaa51fca477fcd0fb415284d51a`.
- Trial time: 2026-11-30T20:22:11.214298Z to 2026-11-30T20:24:03.734327Z.

### 5 Binary analysis task

- Task: `terminal-bench/vulnerable-secret`.
- Archive: `outputs/tb21-9b-full-detach-2n-b200-013/archives/eval/shard_ff86c130661c4da7aa1d645cdefb2960.tar.zst`.
- Trace member: `easyppo-trial-2leep04c/vulnerable-secret__9hRjhKf/agent/easyppo-trajectory.json`.
- Trace SHA-256: `23837735e717a355fb40169ef463a500ecb0ab0406641cd3b93d24e07688ce3c`.
- Trial time: 2026-11-30T20:30:55.759282Z to 2026-11-30T20:37:33.812592Z.

### 6 Eigenvalue solver, long path

- Task: `terminal-bench/largest-eigenval`.
- Archive: `outputs/tb21-9b-full-detach-2n-b200-013/archives/eval/shard_a9a8b4ce4bbd4b93810e5edbab0cc200.tar.zst`.
- Trace member: `easyppo-trial-6uy1edse/largest-eigenval__8u69gNL/agent/easyppo-trajectory.json`.
- Trace SHA-256: `0da3d5fc039dc9f4747ffd8841a9e2a74194f92d74970188686203fab0d34b43`.
- Trial time: 2026-11-30T20:05:39.927398Z to 2026-11-30T20:16:23.092559Z.

### 7 Portfolio C extension

- Task: `terminal-bench/portfolio-optimization`.
- Archive: `outputs/tb21-9b-full-detach-2n-b200-013/archives/eval/shard_5c5ac3dcaf114a089396437910481530.tar.zst`.
- Trace member: `easyppo-trial-mc977qpa/portfolio-optimization__FjPN2cq/agent/easyppo-trajectory.json`.
- Trace SHA-256: `a176bb225b10f591f400afdacd8e9d1fc968dc302e9ee5a0ea374b189510dfdb`.
- Trial time: 2026-11-30T20:15:58.271099Z to 2026-11-30T20:20:50.628016Z.

### 8 Eigenvalue solver, short path

- Task: `terminal-bench/largest-eigenval`.
- Archive: `outputs/tb21-9b-full-detach-2n-b200-013/archives/eval/shard_fb3ff2dccda4471a9149ad62b7a339d0.tar.zst`.
- Trace member: `easyppo-trial-ad65inna/largest-eigenval__f7A8Y8s/agent/easyppo-trajectory.json`.
- Trace SHA-256: `13d67067c7d6dc4458f43ef3e49de270ca4de1eb2db2f22505675ca1a0f88b06`.
- Trial time: 2026-11-30T20:05:38.716192Z to 2026-11-30T20:10:02.414074Z.

