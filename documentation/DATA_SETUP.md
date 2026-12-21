# MAP-GAP Data Setup

MAP-GAP computes its features from a genome, an off-target alignment index, and several omics datasets. These are downloaded and built locally with the `mapgap` CLI (also aliased as `tauso`) rather than shipped with the package. A complete setup is on the order of 10–12 GB and is dominated by downloading the genome and constructing the bowtie off-target index — there is no shortcut around either if you want off-target analysis.

Install MAP-GAP first ([Installation](INSTALLATION.md)). Everything below writes to `MAPGAP_DATA_DIR` (falling back to `TAUSO_DATA_DIR`, default `~/.local/share/mapgap`); fix that location before you start — see [Choosing a data directory](INSTALLATION.md#choosing-a-data-directory).

## All at once

```bash
mapgap setup-all            # genome + bowtie index + omics + rRNA reference
mapgap build-cell-context   # per-cell expression, CAI weights, human tGCN
mapgap setup-model          # trained MAP-GAP v1.0.0 XGBoost booster (Zenodo 23001613)
```

`setup-all` is idempotent: datasets already present are verified by hash and skipped unless `--force` is given. On a multi-core machine, pass `-t $(nproc)` to parallelize the bowtie index. Expect the better part of an hour, most of it in indexing.

> **Note:** `setup-all` covers the genome, Bowtie index, omics tables, and rRNA reference. Run `mapgap build-cell-context` and `mapgap setup-model` afterwards to enable per-cell features and model inference (and see [Training Data](TRAINING_DATA.md) if you want to retrain models or run the full test suite).

## One step at a time

### Genome and annotations (required)

```bash
mapgap setup-genome [--genome GRCh38]
```

Downloads the FASTA genome and GTF/GFF annotations and builds a gffutils database for fast gene lookups. GRCh38 (human) is supported; GRCm39 (mouse) is a work in progress and not yet fully supported. The FASTA and the annotation database are the largest single items, several GB each.

### Bowtie off-target index (required for off-target analysis)

```bash
mapgap setup-bowtie [-t THREADS] [--mem-per-thread MB]
```

Builds the bowtie index used for off-target search. Single-threaded this takes 30–60 minutes and scales with `-t`. Default memory is 800 MB/thread.

### Omics datasets (required for cell-context features)

```bash
mapgap setup-omics          # all of the below at once
```

or individually:

```bash
mapgap setup-depmap         # DepMap cell-line expression (Public 25Q3), CSV → Parquet
mapgap setup-mrna-halflife  # mRNA half-life (TTDB)
mapgap setup-tgcn           # tRNA gene copy numbers (GtRNAdb), used for tAI
mapgap setup-attract        # ATtRACT RNA-binding-protein motifs
mapgap setup-riboseq        # 40S scanning + 80S elongation tracks (Wagner 2020)
```

### Cell context (required for per-cell features)

```bash
mapgap build-cell-context [CELL_NAMES...] [--reset] [--no-cai]
```

Registers a cohort of cell lines (a default set of 30 if none are named), extracts per-cell expression from DepMap, computes per-cell CAI (Codon Adaptation Index) weights, and sets up the human tGCN data.

```bash
mapgap build-cell-context                      # default cohort
mapgap build-cell-context HEPG2 HELA A549      # custom cohort (append)
mapgap build-cell-context --reset HEPG2 HELA   # replace the cohort
mapgap build-cell-context --no-cai             # skip CAI weights
```

Writes `cell_cohort.json`, `processed_expression/`, and `cai_weights.json` to the data directory.

### Trained model weights (required for scoring / `design_asos`)

```bash
mapgap setup-model
```

Downloads the trained MAP-GAP `v1.0.0` XGBoost booster from Zenodo (`10.5281/zenodo.23001613`), verifies its MD5 checksum, and caches it under `<MAPGAP_DATA_DIR>/models/`.

## Verifying

```bash
# Active data directory
python -c "from tauso.data.data import get_data_dir; print(get_data_dir())"

# What has been downloaded
ls -lh "$(python -c 'from tauso.data.data import get_data_dir; print(get_data_dir())')"
```

A complete GRCh38 setup contains, among others, `GRCh38.fa`, `GRCh38.gtf.db`, `GRCh38_bowtie_index/`, the DepMap Parquet files, the mRNA half-life and tGCN tables, `attract/`, the two ribo-seq bigWigs (`human_unselected_40S.RiboProElong.bw` + `human_unselected_80S.RiboCov.bw` — Wagner et al. 2020, HEK293T Sel-TCP-seq, GSE139131, mirrored at Zenodo 10.5281/zenodo.20435808), `processed_expression/`, `cell_cohort.json`, and `cai_weights.json`.

## Training data

Preparing the model training data is a separate step, needed only to train models or run the test suite. See [Training Data](TRAINING_DATA.md).
