# IEEE34 配微场景配方

普通运行使用相邻的 `ieee34_one_microgrid` 和 `ieee34_three_microgrids` 自包含案例：

```bash
tensoreval-helics cosim run --case /data/ieee34_one_microgrid --result-dir /data/runs/one
tensoreval-helics cosim run --case /data/ieee34_three_microgrids --result-dir /data/runs/three
```

本目录的 `scenario.toml` 仅供开发侧从 RSS bundle 重建资产，正常运行不读取原始 bundle 或源码。开发命令为 `tensoreval-helics qsts build-assets --scenario scenario.toml --sparrowzz-dir /path/to/sparrowzz --out /data/new-assets`。
