# Trial gate

## Does balancing clear the gate on other customers?

**HOLD.** Adjusting the cutoff from 0.5 to training prevalence increased balanced accuracy by 7.42 percentage points. The paired bootstrap interval spans 4.47 to 10.58 points. Its lower bound falls below the required six points. We resampled the same test customers for both decisions 1,000 times with the fitted model fixed. [Inspect the CPU run](retest.txt) · [Reproduce](#local-retest)

**Should the winning experiment reach retest?** Only probability balancing clears a 0.06 balanced-accuracy lift in eight seconds without losing over 0.001 AUC. Switch the objective to ROC AUC and the build fails.

**[▶ Watch and try the interactive replay](https://himanshu748.github.io/tabpfn-workshop/gate/)** · [Download MP4](https://raw.githubusercontent.com/himanshu748/tabpfn-workshop/main/gate/walkthrough.mp4) · [Actual terminal output](transcript.txt) · [Code](run.py)

## [How close was each trial to rejection?](study.md)

The winner cleared the required lift by only 0.1631 percentage points. Raising the gate from 6.0 to 6.2 points blocks every trial.

[Reproduce the comparison](https://github.com/himanshu748/tabpfn-workshop/blob/main/STUDIES.md)

![Results](https://raw.githubusercontent.com/himanshu748/tabpfn-workshop/main/gate/result.png)

## How it works

Read Autofit Arena JSONL with --input. Return exit status 1 if no candidate survives. The gate explicitly excludes the failed 12-estimator trial. Passing earns a fresh validation run, never automatic promotion. Runtime is one measured run, not a latency guarantee.

## Run locally

From this directory with Python 3.12, run the following commands.


```bash
python run.py
python run.py --metric roc_auc
```

## Evidence and reproduction

This project uses **existing model runs** from [autofit-arena](https://github.com/himanshu748/autofit-arena). The new contribution is the analysis or decision logic above. No fresh inference is implied. The linked repository contains the model pipeline and data preparation steps. Fresh hosted runs consume allowance. The default demo uses only the Python standard library.

This integration consumes [Autofit Arena's Python port](https://github.com/himanshu748/autofit-arena/blob/main/scripts/run_arena.py) of the iterative Autofit workflow, not the official Claude Code CLI. Its open-model planner proposed TabPFN-4 experiments using an OpenAI-compatible endpoint. [Session report](https://github.com/himanshu748/autofit-arena/blob/main/results/report.md) and [local session](session.json) include the benchmark evidence. The local copy omits service identifiers and usage metadata. The rejected trial is retained.

IBM Telco churn used 1,800 training and 600 validation rows. The same validation set selected the winner and informed this analysis. The results are optimistic until retested. Follow the upstream setup to run a new session and pass its results/experiments.jsonl via --input. This tool needs no LLM for replay.

[Apache 2.0](LICENSE) covers the project code. Upstream data and models keep their own terms.

## Verify against the source experiment

[Included session report](session-report.md) · [Trial records](session.json). The interface is the Arena Python port. The command below reads its raw run log directly.

From this project directory, check out the exact upstream revision and use its outputs directly. For new model calls, follow the [upstream instructions](https://github.com/himanshu748/autofit-arena/tree/85aefb733e0d67893486a79c0db3cb402e8c2ae1).

```bash
SRC=$(mktemp -d)
git clone https://github.com/himanshu748/autofit-arena.git "$SRC"
git -C "$SRC" checkout --detach 85aefb733e0d67893486a79c0db3cb402e8c2ae1
python run.py --input "$SRC/results/experiments.jsonl"
```

## Offline check

Run `python check.py` from the repository root with Python 3.12. This checks the decision logic with bundled inputs without making model calls.

The [interactive demo](https://himanshu748.github.io/tabpfn-workshop/gate/) is hosted in the shared gallery. This repository contains the standalone project extracted from [the original folder](https://github.com/himanshu748/tabpfn-workshop/tree/main/gate).

## Local retest

The original hosted run used 1,800 training rows and 600 validation rows. This local TabPFN v1 experiment excludes both sets using the original stratified seed-0 split. It draws 600 context rows and 1,000 test rows from the remainder. These public records have also been used in related experiments. This is a transfer check on one split, not a repeat of the hosted v4 session. Customer IDs are excluded. All preprocessing is fitted on context rows.

In an isolated Python 3.12 environment run

```bash
python -m pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install numpy==2.3.5 scikit-learn==1.6.1 pandas requests 
python -m pip install --no-deps tabpfn==0.1.11
python checkpoint.py
python scripts/fetch_demo_data.py
OMP_NUM_THREADS=3 python retest.py data/telco_churn.csv
```

The checkpoint helper checks the official v1 weights by SHA-256. The code license does not change the model or dataset terms.