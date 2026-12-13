#!/usr/bin/env bash
# Python 只检查和冻结身份；唯一业务执行进程为原生 tensoreval。
set -eu
if [ "$#" -ne 2 ]; then
    echo '用法：run_native.sh TENSOREVAL 新结果目录' >&2
    exit 2
fi
case_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
repo_dir=$(CDPATH= cd -- "$case_dir/../../../.." && pwd)
binary=$(realpath -- "$1")
output=$(realpath -m -- "$2")
python3 "$case_dir/scripts/native_identity.py" start --binary "$binary" --output "$output"
cd -- "$repo_dir"
set +e
"$binary" --dataframe "$case_dir/native/main.rss" --result-dir "$output" > "$output/cli.stdout" 2> "$output/cli.stderr"
status=$?
set -e
printf '%s\n' "$status" > "$output/cli.exit-code"
if [ "$status" -ne 0 ]; then exit "$status"; fi
python3 "$case_dir/scripts/native_identity.py" finish --binary "$binary" --output "$output"
