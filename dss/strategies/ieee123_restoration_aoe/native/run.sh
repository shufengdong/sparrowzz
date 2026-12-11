#!/usr/bin/env bash
# 静态文件绑定后只启动一次 tensoreval，运行期不调用 Python 或外部 AOE 桥。
set -euo pipefail
script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
repo_dir=$(CDPATH= cd -- "$script_dir/../../../../.." && pwd)
cd "$repo_dir"
binary=${1:-target/psa-full-regression-cache-20261204/release/tensoreval}
output=${2:-sparrowzz/dss/strategies/ieee123_restoration_aoe/results_native_$(date +%Y%m%d_%H%M%S)}
if [ -d "$output" ] && [ -n "$(ls -A -- "$output")" ]; then
    echo '结果目录非空，拒绝覆盖' >&2
    exit 1
fi
base=sparrowzz/dss/strategies/ieee123_restoration_aoe/native
exec python3 "$base/../scripts/run.py" --tensoreval-bin "$binary" --output "$output"
