#!/usr/bin/env bash
# 仅调度24次彼此独立的薄入口；任何失败都保留日志并返回非零。
set -euo pipefail
if [ "$#" -lt 2 ] || [ "$#" -gt 3 ]; then
    printf '%s\n' '用法：run_suite.sh TENSOREVAL OUTPUT_DIR [WORKERS]' >&2
    exit 2
fi
binary=$(realpath "$1")
output=$(realpath -m "$2")
workers=${3:-2}
[[ "$workers" =~ ^[1-9][0-9]*$ ]] || { printf '%s\n' 'WORKERS 必须是正整数' >&2; exit 2; }
[ ! -e "$output" ] || { printf '%s\n' '输出路径必须不存在' >&2; exit 2; }
mkdir -p "$output/_binary"
cp --reflink=auto "$binary" "$output/_binary/tensoreval"
printf '%s\n' "$binary" > "$output/_binary/original-path.txt"
chmod a-w "$output/_binary/tensoreval"
binary=$(realpath "$output/_binary/tensoreval")
export AOE_SNAPSHOT_SHARED_BINARY="$binary"
native=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
for directory in "$native/cases/"*; do
    scenario=$(basename "$directory")
    mkdir "$output/$scenario"
    for policy in optimized rule; do
        printf '%s\0%s\0%s\0' "$scenario" "$policy" "$output/$scenario/$policy"
    done
done | xargs -0 -n 3 -P "$workers" bash -c '
    set -euo pipefail
    native=$1; binary=$2; scenario=$3; policy=$4; destination=$5
    if "$native/run.sh" "$binary" "$scenario" "$policy" "$destination" > "${destination}.log" 2>&1; then
        printf "%s %s 通过\n" "$scenario" "$policy"
    else
        status=$?
        printf "%s %s 失败，退出码%s，日志%s.log\n" "$scenario" "$policy" "$status" "$destination" >&2
        exit "$status"
    fi
' _ "$native" "$binary"
