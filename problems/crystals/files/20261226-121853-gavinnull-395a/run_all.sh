#!/bin/sh
# runs every check of this verification; output collected in output.txt
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PY=${PY:-python3}
{
echo '$ python indep_check.py certificate.json'
$PY -B indep_check.py certificate.json | grep -v '^  leaves'
for c in scan no_reward p_down_1e-6 q_down_1e-3; do
  echo; echo "\$ python indep_check.py certificate.json $c"
  $PY -B indep_check.py certificate.json $c | grep -E 'cost_float|control_scan|middle_failed|ALL_PASS|claimed'
done
echo; echo '$ python sec3_check.py upper.json'
$PY -B sec3_check.py upper.json
for c in drop_last w_up; do
  echo; echo "\$ python sec3_check.py upper.json $c"
  $PY -B sec3_check.py upper.json $c | grep -E 'delta|upper bound'
done
echo; echo '$ python lemma_check.py certificate.json'
$PY -B lemma_check.py certificate.json
} 2>&1 | sed -E 's/ \[[0-9]+\.[0-9]s\]$//'
