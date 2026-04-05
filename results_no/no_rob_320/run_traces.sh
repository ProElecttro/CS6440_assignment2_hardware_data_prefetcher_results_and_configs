#!/usr/bin/env bash
set -euo pipefail

RESULT_DIR="./"
TRACE_DIR="../pref_traces"
SIM="./bin/champsim"

# 🔥 Fast settings
WARMUP=20000000
SIMINST=50000000

mkdir -p "$RESULT_DIR"

echo "Running all traces in parallel"
echo "Warmup: $WARMUP | Sim: $SIMINST"
echo

for trace in "$TRACE_DIR"/*.xz; do
(
    name=$(basename "$trace" .xz)
    outfile="$RESULT_DIR/${name}.txt"

    echo "[START] $name"

    "$SIM" \
        --warmup-instructions $WARMUP \
        --simulation-instructions $SIMINST \
        "$trace" > "$outfile"

    echo "[DONE ] $name"
) &
done

# wait for all to finish
wait

echo
echo "================ IPC Summary ================"
grep -H "CPU 0 cumulative IPC" "$RESULT_DIR"/*.txt
echo "============================================"


