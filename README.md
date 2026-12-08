# TRGN599-scDEAL-Reproduction

Partial reproduction for TRGN 599, Module 3: Paper Critique and Partial Reproduction.

## Paper and scope

Chen J, Wang X, Ma A, et al. Deep transfer learning of cancer drug responses by integrating bulk and single-cell RNA-seq data. Nature Communications 13, 6494 (2022). https://doi.org/10.1038/s41467-022-34277-7

This project evaluates the Data 6 F1-score in Figure 2a using the authors' released scDEAL demo and pretrained checkpoints. It does not retrain the model from scratch.

- Original repository: https://github.com/OSU-BMBL/scDEAL
- Original code commit: `c0efdbca505e99a6b0293163fdf487cc7a96d1ad`
- Dataset: [GSE110894](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE110894)
- Drug: I-BET-762
- Evaluated cells: 1,419

## Computing environment

USC CARC Discovery, CPU compute node, 4 allocated CPU cores, 32 GB allocated RAM.

| Software | Version |
|---|---|
| Python | 3.7.12 |
| PyTorch | 1.12.0+cu102 |
| Scanpy | 1.9.3 |
| scikit-learn | 1.0.2 |
| pandas | 1.3.5 |
| NumPy | 1.21.6 |

CUDA was unavailable. The authors' packed environment was used.

## Reproduction instructions

On a Linux compute node, clone the original repository and check out the recorded commit:

```bash
git clone https://github.com/OSU-BMBL/scDEAL.git
cd scDEAL
git checkout c0efdbca505e99a6b0293163fdf487cc7a96d1ad
```

Download the authors' environment archive and `scDEAL.zip` from the original repository README. Place both in the cloned scDEAL directory. The commands below assume the environment archive is named `scdeal.tar.gz`.

```bash
mkdir -p scDEALenv
tar -xzf scdeal.tar.gz -C scDEALenv
source scDEALenv/bin/activate
conda-unpack
unzip -n scDEAL.zip 'data/ALL_expression.csv' 'data/ALL_label_binary_wf.csv'
unzip -n scDEAL.zip 'data/GSE110894/*'
unzip -n scDEAL.zip 'save/*GSE110894*'
cp -a save checkpoint_backup
```

Copy the three scripts from this repository into the root of the cloned scDEAL directory. Run:

```bash
mkdir -p reproduction_logs
bash reproduce_data6.sh 2>&1 | tee reproduction_logs/full_run.log
python evaluate_data6.py
python plot_results.py
```

The model script uses the authors' demo parameters and checkpoint paths. The evaluation script independently computes the weighted F1-score from the saved AnnData labels and verifies agreement with the original script's output. The plotting script reads the resulting CSV.

## Results

| Metric | Value |
|---|---:|
| Published F1-score (Figure 2a, Source Data 1) | 0.9680 |
| Reproduced weighted F1-score | 0.9478627208056991 |
| Difference (reproduced minus published) | -0.02013727919430086 |
| Accuracy | 0.9478505990133897 |

![F1-score comparison](reproduction_results/f1_comparison.png)

The recorded model execution took 43 seconds, excluding setup and subsequent evaluation. The independently calculated score matched the score written by the authors' script.

## Deviations and limitations

The original model source files and demo hyperparameters were not intentionally modified. Only Data 6 and the required shared bulk data and checkpoints were extracted. The wrapper script added logging, CPU thread limits, PYTHONHASHSEED=42, and a noninteractive plotting backend, and removed duplicate command-line arguments. The original scripts use seed 42.

The published benchmark is an optimized result, whereas this run uses the released demo checkpoints. Whether checkpoint selection, computing environment, or other implementation differences explain the score gap remains unverified. Scanpy emitted a warning about applying rank_genes_groups to raw count data; its effect on the reported score was not established.

## Files

- `reproduce_data6.sh`: actual model execution script.
- `evaluate_data6.py`: independent evaluation and CSV export.
- `plot_results.py`: result visualization.
- `reproduction_results/`: aggregate evaluation results and figure.

Original data, model weights, and the packed environment are not redistributed here. Obtain them from the original repository.
