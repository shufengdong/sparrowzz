# IEEE34 配微场景配方

普通运行使用相邻的 `ieee34_one_microgrid` 和 `ieee34_three_microgrids` 自包含案例：

```bash
tensoreval-helics cosim run --case /data/ieee34_one_microgrid --result-dir /data/runs/one
tensoreval-helics cosim run --case /data/ieee34_three_microgrids --result-dir /data/runs/three
```

本目录的 `scenario.toml` 仅供开发侧从 RSS bundle 重建资产，正常运行不读取原始 bundle 或源码。重建由资源开发适配负责，在仓库根执行下列显式开发入口；详细职责和迁移工具见[开发工具说明](../tools/distribution_microgrids/README.md)。

```bash
QSTS_ASSETS_OUT=/data/new-assets cargo test -p psa-helics --release --no-default-features \
  --features qsts-mumps --test prepare_examples \
  prepare_distribution_microgrid_assets -- --ignored --exact --nocapture
```
