# 开发侧重建与独立参考

本目录保留案例的离线准备、独立参考和历史结果审计工具。普通用户直接运行各案例 README 的 `tensoreval-helics` 命令，无需执行本目录。

重建可能需要 eig-rs 源码、Cargo、Python、PYPOWER、OpenDSSDirect.py、SciPy 或 PyArrow；这些均不是案例运行依赖。主配模型来源为锁定的官方 HELICS-Examples 输入和 PYPOWER case118，禁止从 expected 曲线拟合输入。

`td_tsa_dsa` 保留原准备与参考审计；`transmission_distribution_microgrid` 保留原主网准备与可选绘图。固定案例参数不进入生产库。

## 从原始输入重建主配资源

以下命令仅供有完整 eig-rs 开发环境的维护者使用，均从源码根执行。官方文件先由保留的 `psa-helics/examples/td_pypower/prepare_official.py` 按固定提交下载或验证；`/data/official` 是核对过的只读输入目录。新建目录必须尚不存在。

```bash
export EIG_RS_ROOT="$PWD"
python3 sparrowzz/dss/helics/tools/td_tsa_dsa/prepare.py \
  --official /data/official --out /data/td-prepared
cargo run -p psa-helics --release --no-default-features --features qsts-mumps \
  --example build_td_ieee123 -- --prepared /data/td-prepared/feeder-prepared --out /data/td-assets
TD_PREPARED=/data/td-prepared TD_ASSETS=/data/td-assets \
TD_SOURCE="$PWD/sparrowzz/rspower" TD_PACKAGE=/data/td-package TD_EXPORT=/data/td-case \
  cargo test -p psa-helics --release --no-default-features --features qsts-mumps,td-tsa \
  --test prepare_examples export_td_case -- --ignored --nocapture
TDM_TRANSMISSION=/data/td-prepared/transmission.json TDM_EXPORT=/data/tdm-case \
  cargo test -p psa-helics --release --no-default-features --features qsts-mumps,td-tsa \
  --test tdm export_hierarchical_case -- --ignored --nocapture
```

Python 准备依赖见各工具的 `requirements.txt`。开发者可用迁移后的 `test_prepare.py`、`test_audit.py` 验证准备与参考审计逻辑；独立审计还需 PyArrow 等开发依赖。准备得到的完整目录可直接交给工具用户，无需随附开发环境。
