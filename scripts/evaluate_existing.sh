#!/usr/bin/env bash
set -euo pipefail
PERSONAL_ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
MODEL_SOURCE=${1:?Provide the absolute source model directory}
source "$PERSONAL_ROOT/baseline/teammate/runtime_env.sh"
export CV4_ROOT="$PERSONAL_ROOT"
RUN="$PERSONAL_ROOT/runs/eval_${JH_JOBID:-${LSB_JOBID:-$(date +%Y%m%d_%H%M%S)}}"
mkdir -p "$RUN"
cp "$MODEL_SOURCE/metadata.json" "$MODEL_SOURCE/hierarchy.ply" "$RUN/"
cp "$PERSONAL_ROOT/baseline/teammate/eval_geometry.py" "$RUN/"
python - "$PERSONAL_ROOT/baseline/teammate/evaluate_run.py" "$RUN/evaluate_run.py" <<'PY'
from pathlib import Path
import sys
text = Path(sys.argv[1]).read_text()
old = "root = Path('/hpc/home/aiaa3201_001/aiaa3201_phase2')"
assert text.count(old) == 1
text = text.replace(old, "root = Path(os.environ['CV4_ROOT'])")
Path(sys.argv[2]).write_text(text)
PY
printf 'MODEL_SOURCE=%s\nOUTPUT=%s\n' "$MODEL_SOURCE" "$RUN"
date -Is
python -u "$RUN/evaluate_run.py" "$RUN"
date -Is
