[![CC BY-NC 4.0][cc-by-nc-shield]][cc-by-nc]

[cc-by-nc]: https://creativecommons.org/licenses/by-nc/4.0/
[cc-by-nc-shield]: https://img.shields.io/badge/License-CC%20BY--NC%204.0-lightgrey.svg

# MAP-GAP

**MAP-GAP** is a mechanistic feature-extraction and machine-learning toolkit for designing and ranking antisense oligonucleotide (ASO) gapmers (2′-MOE 5-10-5 20-mers and cEt 3-10-3 16-mers). An interactive web interface is available at **[map-gap.com](https://map-gap.com)**.

> **Naming & compatibility note:** MAP-GAP originated from the Tel Aviv University TAUSO project. While the package transition is in progress, the internal Python import package remains `tauso` and the companion C++ off-target engine remains `pyrisearch-tauso`. The CLI is installed as both `mapgap` and `tauso`, and `MAPGAP_DATA_DIR` takes precedence with automatic fallback to `TAUSO_DATA_DIR`.

## Key Capabilities

* **679 mechanistic features** spanning transcript context, target accessibility, ASO self-structure, sequence & motifs, hybridization thermodynamics, MD-derived ASO:RNA duplex shape, RNase H1 cleavage preferences, RBP binding, cell-line expression & half-life, off-target burden, chemistry, and toxicity heuristics.
* **XGBoost ranking model** trained on 143,253 curated gapmer knockdown measurements across 260 genes and 37 cell lines.
* **End-to-end data & design tooling** to download GRCh38 annotations, build Bowtie off-target indices, compute per-cell-line context, and score candidate ASOs against endogenous or custom target sequences.

## Getting Started

**→ New users:** See the [Quick Start Guide](documentation/QUICKSTART.md) for step-by-step instructions.

## Installation

```bash
git clone https://github.com/RedPenguin100/MAP-GAP.git
cd MAP-GAP

# Build the conda environment and install MAP-GAP (editable, with dev extras)
mamba env create -f environment-dev.yml
mamba activate tauso
mapgap --help
```

**→ Complete guide:** [Installation Guide](documentation/INSTALLATION.md)

## Data & Model Setup

Reference genomes, off-target indices, omics tables, and trained model weights are downloaded locally (~10–12 GB total) into `MAPGAP_DATA_DIR` (defaults to `~/.local/share/mapgap`, automatically reusing an existing `~/.local/share/tauso` directory if present):

```bash
mapgap setup-all              # genome, bowtie off-target index, omics, rRNA reference
mapgap build-cell-context     # per-cell expression, CAI weights, human tGCN
mapgap setup-model            # trained MAP-GAP v1.0.0 XGBoost booster (Zenodo 23001613)
```

**→ Complete guide:** [Data Setup Guide](documentation/DATA_SETUP.md)

## Usage

Score and rank candidate ASOs programmatically via `design_asos` (or see the worked scripts `notebooks/prediction/design_MALAT1.py` and `notebooks/prediction/design_DIAPH3.py`):

```python
from tauso.aso_generation import design_asos, summarize_design

# Rank candidates for a GRCh38 gene in a target cell line
ranked = design_asos("MALAT1", cell_line="A549", first_n=200, n_jobs=4)
print(summarize_design(ranked).head(10))

# Or pass a custom / mutated target sequence directly
ranked_custom = design_asos(
    "CUSTOM_TARGET",
    gene_sequence="ACGT...",
    cds_start=50,
    cds_end=500,
    cell_line="A549",
    n_jobs=4,
)
```

Feature computation is the main runtime cost — scoring a full human pre-mRNA can take tens of minutes on a workstation; use `first_n` for quick checks or increase `n_jobs`.

## Archived Models & Datasets (Zenodo)

| Artifact | Zenodo Record / DOI | Notes |
|---|---|---|
| Trained MAP-GAP `v1.0.0` XGBoost models | [10.5281/zenodo.23001613](https://doi.org/10.5281/zenodo.23001613) | Fetched by `mapgap setup-model` |
| 679-feature matrix (`atlas_v3.parquet`) & competitor baselines | [10.5281/zenodo.24633887](https://doi.org/10.5281/zenodo.24633887) | Fetched by `mapgap setup-features` |
| Raw ASO Atlas dataset (from `barneyhill/OligoAI`, Apache-2.0) | [10.5281/zenodo.20794660](https://doi.org/10.5281/zenodo.20794660) | Used by `notebooks/data/OligoAI/setup_data.py` |
| Cytoplasmic rRNA off-target reference (NCBI RefSeq) | [10.5281/zenodo.21071791](https://doi.org/10.5281/zenodo.21071791) | Fetched by `mapgap setup-rrna` |
| ATtRACT RBP motif mirror | [10.5281/zenodo.20366079](https://doi.org/10.5281/zenodo.20366079) | Fetched by `mapgap setup-attract` |
| TTDB mRNA half-life mirror | [10.5281/zenodo.20368324](https://doi.org/10.5281/zenodo.20368324) | Fetched by `mapgap setup-mrna-halflife` |

## License & Third-Party Components

* **MAP-GAP source code** in this repository is freely available for non-commercial use under [Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)](LICENSE).
* **[`pyrisearch-tauso`](https://github.com/RedPenguin100/risearch)** (`pyrisearch-tauso==0.5.0`, C++ SIMD rewrite of RIsearch1 by Wenzel & Corsi) is an external PyPI dependency licensed under **GPL-3.0-or-later**.
* **ViennaRNA** is installed as an external dependency under its own terms (free for non-commercial use; contact the ViennaRNA authors for commercial distribution).
* Third-party datasets (DepMap Public 25Q3, OligoAI/ASO Atlas, ATtRACT, TTDB, Ensembl GRCh38, GtRNAdb) retain their respective upstream terms.

## Citation & Contact

See [`CITATION.cff`](CITATION.cff) for citation metadata. For collaborations or questions, contact `igem.tau.official@gmail.com`.
