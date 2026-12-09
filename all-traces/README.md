# All archived run019 training traces

**[Download the complete compressed export](https://github.com/nanjiangwill/EasyPPO/releases/tag/run019-traces)**

This export contains **92,201 archived training-role trial records**: **91,289 with agent traces** and **912 without an agent trace** (available outcome/log metadata is retained). They are from `tb21-9b-full-detach-019`, covering all **9,477 source archive shards**. It is **3.29 GB** across 4 Zstandard files, reduced from **47.71 GB** of already-compressed raw archives (**14.5× smaller**). Each episode is complete in one file.

**Coverage limitation:** these are all persisted training-role episodes, including unused/filtered ones where archived. Exact membership in training batches 40/60/80 was not recorded and cannot be recovered from this export. This is not an export of evaluation episodes or a claim that every archived episode was trained on.

## What you receive

The text preserves every actor context and response, the complete Harbor conversation (including model reasoning, commands and tool output), compactions, call metadata and policy versions, outcomes, verifier output where recorded, and trial logs. No conversation turns or long outputs were shortened by this exporter. Existing truncation in the original rollout remains visible.

Dense token IDs, loss masks, per-token log probabilities, critic token buffers, duplicate terminal pane captures, binary artifacts, and full runtime configuration files are omitted. These are unnecessary for reading behavior; this export is not a replayable training tensor batch. Credential-like values are replaced by explicit markers, with counts recorded per episode. The original archives remain on Modal.

The small `run019-index.csv.gz` is the starting point: task, trial ID, timestamps, raw verifier reward, derived reward if eligible, outcome, policy version range, text availability, and the data file/line containing that episode. `derived_effective_reward_if_eligible` follows the Terminus reward rule; it does **not** establish that the episode entered training. `training_step` is blank and `training_membership` is `unknown`.

## Download everything

```bash
gh release download run019-traces -R nanjiangwill/EasyPPO -D run019-traces
cd run019-traces
sha256sum -c SHA256SUMS
```

The files use Zstandard (`.zst`), which supports streaming without unpacking the entire dataset. The reader uses Python's standard library and the `zstd` CLI. Zstandard can be installed with `sudo apt install zstd` on Ubuntu or `brew install zstd` on macOS.

## Find and read one episode

Download just `run019-index.csv.gz` and `read_trace.py` first if you want to choose an episode before fetching a data file:

```bash
gh release download run019-traces -R nanjiangwill/EasyPPO \
  -p run019-index.csv.gz -p read_trace.py -D run019-traces
cd run019-traces
python3 read_trace.py --task games_20260601_053159_001 --limit 10
```

The last column names the required data asset. Download that file from the release, then render the chosen trial:

```bash
python3 read_trace.py --trial 'easyppo-trial-7u99rhoc/games_20260601_053159_001__65nDdHx' --output trace.md
```

The default view includes both complete model context/response streams and the structured action history. `--view actions` shows the Harbor steps, reasoning, commands and observations; `--view model` shows actor contexts and responses. `--json` returns the full exported record. No raw-text record is truncated by the reader.

## Relating policy versions to steps

[weight-versions.csv](weight-versions.csv) maps published inference policy versions to training rollout IDs and publication times. Policies published after training steps **40, 60 and 80** are versions **11, 31 and 51**, respectively. Filtering the index by generation policy version is useful for comparing behavior, but does not identify which training batch consumed those episodes. An episode may span more than one version; the call records retain the exact spans.

The previous [three illustrative traces](../training-traces/README.md) remain available for quick browser viewing. Their records are also present in this complete export.

## Verification and format

Each line of each decompressed data file is one JSON object. Each release file is a concatenation of independently verified Zstandard frames. Standard `zstd -dc` and the supplied reader process all frames. [manifest.json](manifest.json) lists coverage, field choices, counts, redactions, file sizes and hashes. `SHA256SUMS` covers every release asset other than itself.

All 96 export parts were decompressed and checked against their original exported-text SHA-256, and every record was checked against the index. Trial IDs are unique across the export. Per-record source-file hashes allow lookup of the unmodified originals in the Modal archives.
