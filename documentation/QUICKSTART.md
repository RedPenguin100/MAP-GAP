# MAP-GAP Quick Start

The short path from a clean machine to a working MAP-GAP installation. For the reasoning behind each step, follow the linked guides.

> **Compatibility note:** The CLI is installed as both `mapgap` and `tauso`; the internal Python package remains `tauso` for `v1.0.0` compatibility.

## 1. Install

```bash
mamba env create -f environment-dev.yml
mamba activate tauso
python -c "import tauso; print(tauso.__file__)"
mapgap --help
```

Building the environment downloads a large dependency set and takes several minutes. See [Installation](INSTALLATION.md) for the runtime-only and reproducible lockfile variants.

## 2. Choose a data directory

A full data setup is on the order of 10–12 GB. Decide where it lives **before** step 3, or it goes to `~/.local/share/mapgap` (reusing `~/.local/share/tauso` if that folder already exists):

```bash
mamba env config vars set MAPGAP_DATA_DIR=/path/to/your/data
mamba deactivate && mamba activate tauso
```

(`TAUSO_DATA_DIR` is still honored as a fallback if `MAPGAP_DATA_DIR` is unset.)

## 3. Download and build the data & model

```bash
mapgap setup-all            # genome + bowtie off-target index + omics + rRNA reference
mapgap build-cell-context   # per-cell expression, CAI weights, human tGCN
mapgap setup-model          # trained MAP-GAP v1.0.0 XGBoost booster (Zenodo 23001613)
```

Most of the time here is the genome download and the off-target index build — expect the better part of an hour. Pass `-t $(nproc)` to `setup-all` to parallelize indexing. See [Data Setup](DATA_SETUP.md) for the step-by-step path and what each dataset is for.

## 4. Run a quick design check

```bash
python notebooks/prediction/design_MALAT1.py --first-n 200
```

## Next

- [Data Setup](DATA_SETUP.md) — install datasets selectively and verify them.
- [Training Data](TRAINING_DATA.md) — prepare the dataset for model training.
- [Setup Reference](SETUP_REFERENCE.md) — command, disk, and time cheat sheet.
