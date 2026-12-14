#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export MPLBACKEND=Agg
python scripts/run_pipeline.py | tee results/pipeline_run.log
