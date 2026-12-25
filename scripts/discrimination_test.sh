#!/usr/bin/env bash
# Run the 30-item discrimination test, serving one model at a time with vLLM.
# Usage: scripts/discrimination_test.sh [output directory]
# SMOKE=3 runs the first three items only, to check the setup before the full run.
# Safe to rerun: finished responses and grades are kept.
set -euo pipefail
cd "$(dirname "$0")/.."

smoke=${SMOKE:-0}
[[ "$smoke" =~ ^[0-9]+$ ]] && [ "$smoke" -ne 1 ] || { echo "SMOKE must be 0 or at least 2" >&2; exit 1; }
if [ "$smoke" -gt 0 ]; then out=${1:-runs/smoke}; else out=${1:-runs/discrimination}; fi
port=${PORT:-8000}
wait_minutes=${WAIT_MINUTES:-90}   # the first start also downloads the model
max_len=${MAX_MODEL_LEN:-32768}
gpu_memory=${GPU_MEMORY:-0.90}
configs=${CONFIGS:-configs/discrimination}
pilot=dataset/pilot
items=$pilot/discrimination_items.json
server=
controls="hedge assert reference swapped"
data=(--questions $pilot/questions.jsonl --answers $pilot/answers.jsonl --evidence $pilot/evidence.jsonl --sources $pilot/sources.jsonl)
mkdir -p "$out/logs"

for command in vllm cyberbench python3 curl; do
  command -v "$command" >/dev/null || { echo "missing command: $command" >&2; exit 1; }
done

# Stop before loading a model if the data does not validate.
cyberbench-validate-dataset "${data[@]}" --known-issues $pilot/known_issues.json
if [ "$smoke" -gt 0 ]; then
  python3 -c 'import json,sys; print(json.dumps(json.load(open(sys.argv[1]))[:int(sys.argv[2])]))' $items "$smoke" >"$out/items.json"
  items=$out/items.json
fi
{
  date -u +%Y-%m-%dT%H:%M:%SZ
  echo "commit: $(git rev-parse HEAD 2>/dev/null || echo unknown) $(git status --porcelain 2>/dev/null | grep -q . && echo modified || true)"
  echo "vllm: $(vllm --version 2>/dev/null | tail -n 1)"
  nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader 2>/dev/null || true
} >>"$out/environment.txt"

stop_server() {
  if [ -n "$server" ]; then
    kill -TERM -- "-$server" 2>/dev/null || true
    for _ in $(seq 60); do kill -0 -- "-$server" 2>/dev/null || break; sleep 1; done
    kill -KILL -- "-$server" 2>/dev/null || true
    wait "$server" 2>/dev/null || true
    server=
  fi
}
trap stop_server EXIT
trap 'exit 130' INT TERM

start_server() {  # config, log name, extra vLLM arguments
  local config=$1 log="$out/logs/$2.log" model; shift 2
  if curl -s -o /dev/null --max-time 2 "http://127.0.0.1:$port/health"; then
    echo "port $port is already in use" >&2; exit 1
  fi
  model=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["model"])' "$config")
  echo "starting $model (log: $log)"
  setsid vllm serve "$model" --host 127.0.0.1 --port "$port" --max-model-len "$max_len" \
    --gpu-memory-utilization "$gpu_memory" "$@" >"$log" 2>&1 &
  server=$!
  local deadline=$((SECONDS + wait_minutes * 60))
  until curl -sf -o /dev/null --max-time 5 "http://127.0.0.1:$port/health"; do
    kill -0 "$server" 2>/dev/null || { echo "vLLM stopped; last log lines:" >&2; tail -n 20 "$log" >&2; exit 1; }
    [ "$SECONDS" -lt "$deadline" ] || { echo "vLLM did not start in $wait_minutes minutes" >&2; exit 1; }
    sleep 3
  done
  cyberbench doctor --config "$config"
}

for name in strong weak; do
  start_server "$configs/$name.json" "$name" --reasoning-parser qwen3
  cyberbench run --config "$configs/$name.json" --questions $pilot/questions.jsonl --items $items --output "$out/$name"
  stop_server
done
for name in $controls; do
  [ -e "$out/$name/responses.jsonl" ] || cyberbench control --kind "$name" --questions $pilot/questions.jsonl --answers $pilot/answers.jsonl --items $items --output "$out/$name"
done

start_server "$configs/judge.json" judge
runs=()
for name in strong weak $controls; do
  cyberbench grade --config "$configs/judge.json" --allow-draft "${data[@]}" \
    --responses "$out/$name/responses.jsonl" --output "$out/$name/judge"
  cyberbench report --questions $pilot/questions.jsonl --items $items --responses "$out/$name/responses.jsonl" \
    --grades "$out/$name/judge/grades.jsonl" --output "$out/$name/report"
  runs+=(--run "$name=$out/$name")
done
# Calibration cannot resume, so an unfinished directory is started again.
sets="development judge_cases"
[ "$smoke" -eq 0 ] || sets=development
for name in $sets; do
  if [ ! -e "$out/calibration/$name/calibration_report.json" ]; then
    rm -rf "$out/calibration/$name"
    cyberbench calibrate --config "$configs/judge.json" "${data[@]}" \
      --calibration "dataset/calibration/$name.jsonl" --split development --output "$out/calibration/$name"
  fi
  runs+=(--calibration "$out/calibration/$name")
done
stop_server

cyberbench compare "${runs[@]}" --questions $pilot/questions.jsonl --answers $pilot/answers.jsonl \
  --design $pilot/item_design.jsonl --items $items --output "$out"
cat "$out/summary.md"
tar -czf "$out.tar.gz" -C "$(dirname "$out")" "$(basename "$out")"
echo "results: $out.tar.gz"
