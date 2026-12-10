#!/usr/bin/env bash
# 在独立结果目录复现两套快照及标量结果提取，不改模型和策略。
set -euo pipefail
REPORT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
TV_BIN="${TV_BIN:-tensoreval}"
if ! command -v "$TV_BIN" >/dev/null 2>&1; then
  echo "找不到tensoreval，请设置TV_BIN为可执行文件绝对路径。" >&2
  exit 2
fi
TV_EXECUTABLE="$(command -v "$TV_BIN")"
RESULT_ROOT="${1:-$REPORT_DIR/experiments/snapshot-replay}"
if [ -e "$RESULT_ROOT" ]; then
  echo "结果目录必须不存在，请换一个新目录：$RESULT_ROOT" >&2
  exit 2
fi
mkdir -p -- "$RESULT_ROOT"
RESULT_ROOT="$(cd -- "$RESULT_ROOT" && pwd)"
cd -- "$REPORT_DIR"
sha256sum "$TV_EXECUTABLE" > "$RESULT_ROOT/binary.sha256"
for CASE_MODE in gfl gfm; do
  "$TV_EXECUTABLE" --df "experiments/tensoreval-snapshot/$CASE_MODE.rss" \
    --result-dir "$RESULT_ROOT/$CASE_MODE" --output-format parquet \
    > "$RESULT_ROOT/$CASE_MODE.log" 2>&1
  "$TV_EXECUTABLE" --df experiments/tensoreval-snapshot/read-results.rss \
    --input "branch=$RESULT_ROOT/$CASE_MODE/branch.parquet" \
    --input "voltage=$RESULT_ROOT/$CASE_MODE/voltage.parquet" \
    --input "gfm=$RESULT_ROOT/$CASE_MODE/gfm.parquet" \
    --input "summary=$RESULT_ROOT/$CASE_MODE/summary.parquet" \
    --result-dir "$RESULT_ROOT/$CASE_MODE-readable" --output-format csv \
    > "$RESULT_ROOT/$CASE_MODE-readable.log" 2>&1
done
python3 experiments/check_snapshots.py "$RESULT_ROOT"
