# Embedded-Solver 性能基准开发复现

性能结果、测量口径与数值比较见[PF/OPF 性能记录](PF_PERFORMANCE.md)。本文保留完整开发工作区使用的实际构建命令和源码入口，供维护者复现实验。

以下命令在 `eig-rs` 仓库根目录执行。所选 CPU、数值后端、线程设置与正式测量口径一致。

```sh
export RAYON_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 POLARS_MAX_THREADS=1
taskset -c 0 cargo bench -p eig-expr --locked --features mumps-static --bench rspower_pf_benchmark -- all
taskset -c 0 cargo bench -p eig-aoe --locked --features mumps-static --bench opf_benchmark -- case300 --normal-only
taskset -c 0 matlab -singleCompThread -batch "addpath('sparrowzz/rspower/bench'); benchmark_matpower_pf();"
```

Rust 基准为 [rspower_pf_benchmark](../../../eig-expr/benches/rspower_pf_benchmark.rs) 和 [opf_benchmark](../../../eig-aoe/benches/opf_benchmark.rs)。可替换命令中的数据名；缩短检查使用 `--warmups 1 --samples 1`，正式测量默认 20 次预热和 21 次样本。
