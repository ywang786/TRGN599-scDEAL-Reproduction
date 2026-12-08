#!/bin/bash
set -e
set -o pipefail

cd "$(dirname "$0")"
source scDEALenv/bin/activate

export PYTHONHASHSEED=42
export OMP_NUM_THREADS=4
export MKL_NUM_THREADS=4
export MPLBACKEND=Agg

mkdir -p reproduction_logs

echo "Dataset: GSE110894"
echo "Drug: I-BET-762"
echo "Random seed: 42"
echo "Compute node: $(hostname)"
echo "Start time: $(date)"

# Step 1: Load the pretrained bulk model
python -u bulkmodel.py \
    --drug "I.BET.762" \
    --dimreduce "DAE" \
    --encoder_h_dims "256,128" \
    --predictor_h_dims "128,64" \
    --bottleneck 512 \
    --data_name "GSE110894" \
    --sampling "upsampling" \
    --dropout 0.1 \
    --lr 0.5 \
    --printgene "F" \
    --mod "new" \
    --checkpoint "save/bulk_pre/integrate_data_GSE110894_drug_I.BET.762_bottle_512_edim_256,128_pdim_128,64_model_DAE_dropout_0.1_gene_F_lr_0.5_mod_new_sam_upsampling" \
    2>&1 | tee reproduction_logs/bulk_run.log

# Step 2: Load the pretrained single-cell model
python -u scmodel.py \
    --sc_data "GSE110894" \
    --dimreduce "DAE" \
    --drug "I.BET.762" \
    --bulk_h_dims "256,128" \
    --bottleneck 512 \
    --predictor_h_dims "128,64" \
    --dropout 0.1 \
    --printgene "F" \
    --mod "new" \
    --lr 0.5 \
    --sampling "upsampling" \
    --checkpoint "save/sc_pre/integrate_data_GSE110894_drug_I.BET.762_bottle_512_edim_256,128_pdim_128,64_model_DAE_dropout_0.1_gene_F_lr_0.5_mod_new_sam_upsampling_DaNN.pkl" \
    2>&1 | tee reproduction_logs/single_cell_run.log

echo "End time: $(date)"
echo "Reproduction run completed."
