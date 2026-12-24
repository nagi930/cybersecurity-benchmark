#!/usr/bin/env bash
# Run the 15-item discrimination test, serving one model at a time with vLLM.
# Usage: scripts/discrimination_test.sh [output directory]
# Safe to rerun: finished responses and grades are kept.
set -euo pipefail
cd "$(dirname "$0")/.."

out=${1:-runs/discrimination}
port=${PORT:-8000}
wait_minutes=${WAIT_MINUTES:-90}   # the first start also downloads the model
max_len=${MAX_MODEL_LEN:-32768}
gpu_memory=${GPU_MEMORY:-0.90}
configs=${CONFIGS:-configs/discrimination}
pilot=dataset/pilot
items=$pilot/discrimination_items.json
server=
mkdir -p "$out/logs"

for command in vllm cyberbench python3 curl; do
  command -v "$command" >/dev/null || { echo "missing command: $command" >&2; exit 1; }
done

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
for name in hedge assert; do
  [ -e "$out/$name/responses.jsonl" ] || cyberbench control --kind "$name" --questions $pilot/questions.jsonl --items $items --output "$out/$name"
done

start_server "$configs/judge.json" judge
for name in strong weak hedge assert; do
  cyberbench grade --config "$configs/judge.json" --allow-draft --questions $pilot/questions.jsonl \
    --answers $pilot/answers.jsonl --evidence $pilot/evidence.jsonl --sources $pilot/sources.jsonl \
    --responses "$out/$name/responses.jsonl" --output "$out/$name/judge"
  cyberbench report --questions $pilot/questions.jsonl --items $items --responses "$out/$name/responses.jsonl" \
    --grades "$out/$name/judge/grades.jsonl" --output "$out/$name/report"
done
stop_server

python3 - "$out" <<'PY'
import json, sys
from pathlib import Path
out = Path(sys.argv[1])
names = ("strong", "weak", "hedge", "assert")
reports = {n: json.loads((out/n/"report/report.json").read_text(encoding="utf-8")) for n in names}
f = lambda v: "-" if v is None else f"{v:.2f}"
lines = ["# 변별력 시험 요약", "", "| 대상 | 문항 평균 | 하한 | 응답 완료율 | 채점 완료율 |", "|---|---|---|---|---|"]
for n in names:
    r = reports[n]
    lines.append(f"| {n} | {f(r['item_mean'])} | {f(r['floor_mean'])} | {f(r['completion_rate'])} | {f(r['grading_rate'])} |")
lines += ["", "| 문항 | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
scores = {n: {i["item_id"]: i["score"] for i in reports[n]["items"]} for n in names}
for item in scores["strong"]:
    lines.append(f"| {item} | " + " | ".join(f(scores[n][item]) for n in names) + " |")
(out/"summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
PY
tar -czf "$out.tar.gz" -C "$(dirname "$out")" "$(basename "$out")"
echo "results: $out.tar.gz"
