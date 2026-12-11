#!/usr/bin/env bash
# 冻结运行输入和身份后，恰好启动一次 tensoreval；不执行案例控制逻辑。
set -euo pipefail
if [ "$#" -ne 4 ]; then
    printf '%s\n' '用法：run.sh TENSOREVAL SCENARIO optimized|rule OUTPUT_DIR' >&2
    exit 2
fi
binary=$(realpath "$1")
scenario=$2
policy=$3
case_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
case "$policy" in optimized|rule) ;; *) printf '%s\n' '策略必须为 optimized 或 rule' >&2; exit 2 ;; esac
case "$scenario" in *[!a-zA-Z0-9_]*|'') printf '%s\n' '场景名称包含非法字符' >&2; exit 2 ;; esac
[ -x "$binary" ] || { printf '%s\n' 'tensoreval 不可执行' >&2; exit 2; }
[ -f "$case_root/native/cases/$scenario/$policy.json" ] || { printf '%s\n' '场景配置不存在' >&2; exit 2; }
output=$(realpath -m "$4")
[ ! -e "$output" ] || { printf '%s\n' '输出路径必须不存在，拒绝覆盖旧结果' >&2; exit 2; }
case "$output/" in "$case_root/native/"*|"$case_root/source/"*|"$case_root/templates/"*|"$case_root/aoes/"*|"$case_root/scenarios/"*)
    printf '%s\n' '输出不能放在待冻结的输入目录内' >&2; exit 2 ;;
esac
mkdir -p "$output/_inputs/case"
frozen="$output/_inputs/case"
for directory in source templates aoes scenarios native; do
    cp -a "$case_root/$directory" "$frozen/$directory"
done
for file in points.json source-lock.json scenarios.json IEEELineCodes.DSS; do
    cp "$case_root/$file" "$frozen/$file"
done
(
    cd "$frozen"
    find source templates aoes scenarios native -type f -print0 | sort -z | xargs -0 sha256sum
    sha256sum points.json source-lock.json scenarios.json IEEELineCodes.DSS
) > "$output/_inputs/case-sha256.txt"
if [ "${AOE_SNAPSHOT_SHARED_BINARY:-}" = "$binary" ]; then
    # 批量入口已冻结且不再修改的同卷二进制只共享inode，逻辑路径和SHA不变。
    ln "$binary" "$output/_inputs/tensoreval"
else
    cp --reflink=auto "$binary" "$output/_inputs/tensoreval"
fi
( cd "$output/_inputs" && sha256sum tensoreval ) > "$output/_inputs/binary-sha256.txt"
printf '%s\n' "$binary" > "$output/_inputs/binary-path.txt"
repo=$(cd "$case_root/../../../.." && pwd)
git -C "$repo" rev-parse HEAD > "$output/_inputs/git-head.txt"
core="$output/_inputs/core-source"
mkdir -p "$core"
for crate in psa eig-aoe eig-expr mems; do
    mkdir -p "$core/$crate"
    cp -a "$repo/$crate/src" "$core/$crate/src"
    cp "$repo/$crate/Cargo.toml" "$core/$crate/Cargo.toml"
done
cp "$repo/Cargo.toml" "$repo/Cargo.lock" "$core/"
(
    cd "$core"
    find . -type f -print0 | sort -z | xargs -0 sha256sum
) > "$output/_inputs/core-source-sha256.txt"
config_path="$frozen/native/cases/$scenario/$policy.json"
quoted_path=${config_path//\"/\"\"}
printf 'config_json\n"%s"\n' "$quoted_path" > "$output/_inputs/spec.csv"
printf '%s\n' "$scenario" > "$output/_inputs/scenario.txt"
printf '%s\n' "$policy" > "$output/_inputs/policy.txt"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1
exec "$output/_inputs/tensoreval" --dataframe --input "inputs=$frozen/native/cases/$scenario/inputs.csv" --input "spec=$output/_inputs/spec.csv" --result-dir "$output" "$frozen/native/main.rss"
