#!/usr/bin/env bash
# Lab 4 end-to-end: train kernel models, test, build the XDP object and the IDS image, run the Docker stack.
# Needs Docker (no sudo: the user is in the docker group). Task 1 needs sudo and is printed at the end.
set -euo pipefail
CALLER_PWD=$PWD  # a user-given CSV path is relative to where the user ran the script
cd "$(dirname "${BASH_SOURCE[0]}")"

usage() { echo "usage: bash run.sh [--quick] [CSV]" >&2; exit 2; }
QUICK=0
INPUT=""
for arg in "$@"; do
  case "$arg" in
    --quick) QUICK=1 ;;
    -*) usage ;;
    *) [ -z "$INPUT" ] || usage; INPUT=$arg ;;
  esac
done
if [ -n "$INPUT" ]; then
  case "$INPUT" in /*) ;; *) INPUT=$CALLER_PWD/$INPUT ;; esac
  if [ ! -f "$INPUT" ]; then
    echo "CSV not found: $INPUT" >&2
    exit 1
  fi
fi

# CSV classified in the kernel at step 7 (training always uses the Friday CSV or the fixture).
if [ -z "$INPUT" ]; then
  if [ "$QUICK" = 1 ]; then INPUT=tests/fixtures/sample_ddos.csv; else INPUT=Friday-WorkingHours-Afternoon-DDos.csv; fi
fi

# Files written by the privileged container are chowned to this user (CLAUDE.md 9).
LAB4_UID=$(id -u)
LAB4_GID=$(id -g)
export LAB4_UID LAB4_GID

CSV=Friday-WorkingHours-Afternoon-DDos.csv
if [ ! -f "$CSV" ] || head -c 24 "$CSV" | grep -q '^version https://git-lfs'; then
  echo "$CSV is missing or a git-lfs pointer; run: git lfs pull" >&2
  exit 1
fi

echo "== 1/9 Environment"
[ -d .venv ] || uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt

echo "== 2/9 Train the kernel models (DT + XGBoost), export, parity check"
if [ "$QUICK" = 1 ]; then
  MODELS=models_quick
  OUT=outputs_quick
  .venv/bin/python script/train.py --csv tests/fixtures/sample_ddos.csv --out outputs_quick --models-dir "$MODELS"
else
  MODELS=models
  OUT=outputs
  .venv/bin/python script/train.py
fi

echo "== 3/9 Unit tests"
if [ "$QUICK" = 1 ]; then
  .venv/bin/pytest -m "not e2e and not kernel and not docker" -q
else
  .venv/bin/pytest -m "not kernel and not docker" -q
fi

echo "== 4/9 Build the XDP object (no root)"
make -C xdp

echo "== 5/9 Build the IDS image"
docker compose build ids

echo "== 6/9 Kernel tests (BPF_PROG_TEST_RUN inside the IDS image)"
docker run --rm --privileged -v "$PWD/$MODELS:/lab4/models:ro" lab4-ids:latest \
  python3 -m pytest tests/test_kernel.py -m kernel -q

CSV_ABS=$(realpath "$INPUT")
NAME=$(basename "$INPUT")
NAME=${NAME%.*}
echo "== 7/9 Classify $INPUT in the kernel (DT + XGBoost via classify_test)"
docker run --rm --privileged -e LAB4_UID -e LAB4_GID -v "$PWD/$MODELS:/lab4/models:ro" \
  -v "$PWD/$OUT:/lab4/outputs" -v "$CSV_ABS:/data/input.csv:ro" lab4-ids:latest \
  python3 script/csv_kernel.py --csv /data/input.csv --name "$NAME" --model ALL

echo "== 8/9 Docker stack, Task 4 check, 10 s agent run"
docker compose up -d
sleep 5
bash docker/task4_check.sh
docker compose exec -T ids python3 script/agent.py --iface ext0 --model ALL --timespan 10

echo "== 9/9 Done"
echo "Kernel CSV verdicts: $OUT/live_csv/${NAME}_ALL.csv"
echo "Task 3 UI (host only): http://172.28.0.2:8080"
echo "Stop the stack: docker compose down"
echo "Task 1 needs sudo (see xdp_tools/README.md): sudo bash xdp_tools/task1_demo.sh 2>&1 | tee xdp_tools/logs/task1_demo.log"
