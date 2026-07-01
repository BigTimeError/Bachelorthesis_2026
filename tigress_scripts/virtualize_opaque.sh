#!/bin/bash

# Check if at least one argument is given
if [ -z "$1" ]; then
    echo "Usage: $0 <input_file> [seed]"
    exit 1
fi

INPUT_FILE="$1"

# Default seed = 1, falls nicht angegeben
SEED="${2:-1}"

FILENAME=$(basename -- "$INPUT_FILE")
NAME="${FILENAME%.*}"

BASE_DIR="$(pwd)"

OUTPUT_DIR="$BASE_DIR/obfuscated_algorithms/$NAME"
mkdir -p "$OUTPUT_DIR"
OUTPUT_FILE="$OUTPUT_DIR/${NAME}-virtualize_opaqe.c"

tigress \
    --Environment=x86_64:Linux:Gcc:4.6 \
    --Seed="$SEED" \
    --Transform=InitBranchFuns \
    --InitBranchFunsCount=1 \
    --Transform=Virtualize \
    --Functions=* \
    --VirtualizePerformance=PointerStack \
    --VirtualizeDispatch=direct \
    --VirtualizeNumberOfThreads=4 \
    --VirtualizeBranchFunctions=true \
    --VirtualizeOperands=stack,registers \
    --VirtualizeSuperOpsRatio=1.0 \
    --VirtualizeMaxMergeLength=2 \
    --VirtualizeNumberOfBogusFuns=2 \
    --Transform=InitEntropy \
    --Transform=InitOpaque \
    --InitOpaqueStructs=list,array \
    --Functions=* \
    --Transform=AddOpaque \
    --Functions=* \
    --AddOpaqueStructs=array \
    --AddOpaqueCount=50 \
    --AddOpaqueKinds=true \
    --Transform=CleanUp \
    --Functions=* \
    --CleanUpKinds=names,annotations \
    "$INPUT_FILE" --out="$OUTPUT_FILE"