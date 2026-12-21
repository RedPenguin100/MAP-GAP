# OligoGym baselines on the TAUSO / MAP-GAP split

[OligoGym](https://github.com/Roche/OligoGym) (Roche, Apache-2.0) is a benchmark suite for
oligonucleotide property prediction: curated datasets, featurizers that read HELM notation, and
classical + deep model wrappers. Its featurizers see only the oligo itself — sequence and
chemistry — with no genome, no accessibility, and no off-target search.

That makes it the bar genome-derived features have to clear. This folder fits OligoGym's
classical models on the **train+val rows of the frozen OligoAI split** and scores them on the
**same held-out test rows**, with the **same metric suite** (`notebooks/models/evaluate.py`), so
the numbers sit in one table next to the shipped `tauso_score_v1` model and published competitors.

## Files

| file | what it does |
|---|---|
| `helm_bridge.py` | converts `aso_sequence` / `chemical_pattern` / `ps_pattern` → a HELM string |
| `run_baselines.py` | fits each OligoGym featurizer × model on train+val, scores the test rows |
| `score_tauso.py` | scores the shipped `tauso_score_v1` booster on those same test rows (trains nothing) |
| `score_competitors.py` | fetches the competition shards (`Zenodo 24633887`) and scores them on those same rows |
| `compare.py` | merges all result JSONs into `results/comparison.txt` |
| `results/` | the generated `.txt` tables and `.json` records |

## Running it

OligoGym is not a repo dependency because it pins older packages (e.g., `scikit-learn==1.4.0`) and
its `oligogym/models.py` imports heavy optional libraries at module top. Run the OligoGym scripts in
a separate environment where OligoGym is installed (`git clone https://github.com/Roche/OligoGym`
and `pip install --no-deps -e /path/to/OligoGym`, alongside `scikit-learn`, `xgboost`, `pandas`,
`numpy`, `pyarrow`, and the runtime deps needed by `notebooks.models.common`), and run the TAUSO
and competitor reference scripts in the repo's `tauso` environment:

```bash
# OligoGym baselines (needs OligoGym + TAUSO_DATA_DIR / MAPGAP_DATA_DIR for the feature cache)
conda run -n oligogym_env python notebooks/competitors/oligogym/run_baselines.py --tag _plain
conda run -n oligogym_env python notebooks/competitors/oligogym/run_baselines.py \
    --extra dose transfection cell_line gene --tag _steelman

# Reference rows (needs the repo environment + TAUSO_DATA_DIR / MAPGAP_DATA_DIR)
conda run -n tauso python notebooks/competitors/oligogym/score_tauso.py
conda run -n tauso python notebooks/competitors/oligogym/score_competitors.py

# Combine into results/comparison.txt
python notebooks/competitors/oligogym/compare.py
```

All three scoring scripts import the dataset loader, frozen split, cohort definition, target
transforms, and evaluation metrics directly from `notebooks.models.common` so every row in
`results/comparison.txt` is evaluated on the exact same test rows by identical code.

## The HELM bridge

The dataset stores chemistry as three parallel strings; HELM writes it as a dotted list of
`sugar(base)phosphate` monomers with no phosphate on the last residue:

```text
RNA1{[cEt](G)[sp].[cEt](C)[sp].d(T)[sp].[cEt](A)}$$$$V2.0
```

The monomer vocabulary in `helm_bridge.py` matches OligoGym's own datasets
(`oligogym/resources/pkg_dataset/`). The corpus uses `M`/`C`/`d` sugars and `*`/`d` linkages,
which map to `[moe]`/`[cEt]`/`d` and `[sp]`/`p`.

Cross-check: OligoGym ships `Hwang_2024_1`, its own curation of the ASOptimizer collection, which
overlaps this dataset. On the 11,577 sequences present in both, **93.9% of the HELM strings this
bridge builds are byte-identical to OligoGym's own**. The remainder are gap-pattern disagreements
between the two curations of the same source ASOs, not encoding errors — this repo's chemistry
annotation is the reference here, since its split is being benchmarked.

## Result

Full table in `results/comparison.txt` (train+val 121,571 rows, held-out test 21,682 rows).
Representative rows:

| model | sees | exp_med | gxc_med | top5 | globP |
|---|---|---|---|---|---|
| `tauso_score_v1` | 679 genome-derived features | **0.611** | **0.548** | **76.0** | **0.595** |
| `oligo_ai_score` | sequence + transcript context | 0.435 | 0.320 | 67.5 | 0.461 |
| `kmers/xgboost/clean_exp` | sequence + chemistry | 0.345 | 0.330 | 62.5 | 0.346 |
| `onehot/xgboost/clean_exp` | sequence + chemistry | 0.329 | 0.287 | 61.5 | 0.318 |
| `thermo/xgboost/clean_exp` | sequence + chemistry | 0.329 | 0.322 | 63.5 | 0.349 |
| `OW_Break_Target` (best non-OligoAI tool) | OligoWalk target opening energy | 0.161 | 0.046 | 49.0 | 0.142 |
| `sfold_accessibility` | Sfold accessibility | 0.112 | 0.068 | 50.5 | 0.104 |
| `PFRED_PLS` | PFRED | 0.017 | 0.043 | 44.8 | -0.038 |
| `thermo/knn/reg` (weakest OligoGym model) | sequence + chemistry | 0.138 | 0.134 | 51.3 | 0.177 |

The best sequence-only baseline reaches 0.345 within-experiment Spearman against `tauso_score_v1`'s
0.611 (a gap of 0.266). OligoAI sits between them at 0.435. Every OligoGym configuration except
the two weakest (`thermo/linear/reg` at 0.153 and `thermo/knn/reg` at 0.138) beats every published
tool other than OligoAI — PFRED, OligoWalk (DNA parameters with target refolding), Sfold, and
miRanda all sit at or below `|exp_med| = 0.161`.

Competitor scores are evaluated as stored, with no sign flipping: each tool's intended direction
is its own convention. A negative `exp_med` (e.g., `OW_Overall` at -0.143) means the score ranks
opposite to inhibition; the magnitude is the signal it carries. Across the OligoGym grid, the
model family matters more than the featurizer: XGBoost and random forest cluster at 0.31–0.35
whichever featurizer feeds them, while ridge lands at 0.15–0.27 and kNN at 0.14–0.21. Fitting the
`clean_exp` target beats raw inhibition almost everywhere, by roughly 0.01–0.04.

## What the comparison is and is not

- Both sides are scored on identical test rows by identical code, so the ranking is fair.
- The plain baselines are **sequence + chemistry only**, while `tauso_score_v1` also has dose,
  cell line, and transfection method. Because `volume_nm`, `cell_line`, and `canonical_gene_name`
  are constant within each experiment (`custom_id`), they cannot improve the within-experiment
  ranking (`exp_med`). The `--extra dose transfection cell_line gene` (`_steelman`) run confirms
  this: adding those covariates does not raise the top `exp_med` (0.342 vs 0.345).
- Two targets are fitted, mirroring `notebooks/models/common.VARIANTS`: `reg` (raw
  `inhibition_percent`) and `clean_exp` (deviation from each experiment's mean).
