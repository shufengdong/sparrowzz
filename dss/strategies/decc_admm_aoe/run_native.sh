#!/usr/bin/env bash
# 运行目录保留输入、适配和可执行文件身份，业务只执行一次原生CLI。
set -eu
if [ "$#" -ne 2 ]; then
    echo '用法：run_native.sh TENSOREVAL 新结果目录' >&2
    exit 2
fi
case_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
repo_dir=$(CDPATH= cd -- "$case_dir/../../../.." && pwd)
binary=$(realpath -- "$1")
output=$(realpath -m -- "$2")
if [ -e "$output" ]; then
    echo '结果目录必须不存在，以保护已有证据' >&2
    exit 2
fi
mkdir -p -- "$output/code"
cp -- "$case_dir/input.json" "$case_dir/decc.dss" "$case_dir/validation-lock.json" "$output/"
cp -R -- "$case_dir/native" "$output/model"
cp -R -- "$case_dir/aoes" "$output/aoes"
cp -- "$case_dir/"*.py "$case_dir/run_native.sh" "$output/code/"
cp -- "$case_dir/../../tools/aoe_build.py" "$output/code/aoe_build.py"
cp -- "$case_dir/../paper_reproductions/common.py" "$output/code/paper_support.py"
sha256sum -- "$binary" > "$output/tensoreval.sha256"
(cd "$output" && sha256sum code/*) > "$output/code.sha256"
cd -- "$repo_dir"
set +e
"$binary" --df "$case_dir/native/main.rss" --result-dir "$output/frames" \
    > "$output/cli.stdout" 2> "$output/cli.stderr"
status=$?
set -e
printf '%s\n' "$status" > "$output/cli.exit-code"
exit "$status"
