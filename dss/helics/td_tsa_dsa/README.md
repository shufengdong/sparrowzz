# IEEE118／IEEE123 主配协同

本目录包含完整主网、三相馈线、288 点双时间轴和算法包。运行时由 Rust TSA／DSA 求解，不需要 Python、PYPOWER、Cargo 或 eig-rs 源码。

```bash
tensoreval-helics capabilities --json
tensoreval-helics qsts td-run --case /data/td_tsa_dsa --output /data/runs/td --deadline-s 600
```

工具需要 `native-helics,qsts-mumps,td-tsa`；发行包携带所需运行库。整个目录可移动、改名并只读挂载；输出必须在目录外且尚不存在。工具自动创建 broker 和主网／馈线角色。

每 300 秒显式交换一次，共 288 PF、96 OPF；最后样本为 86100 秒，联邦终点为 86400 秒。馈线先使用本拍边界求功率，再由 TSA 覆盖母线 118 的接口负荷并求下一拍电压，不进行同拍固定点。初始电压、15 倍接口缩放及原始曲线均在输入内。`case.json` 锁定设备表、日程、模型与算法摘要。

输出有八张 Parquet 表、逐步记录、`metadata.json` 和 `run-summary.json`。`expected/` 保留迁移前独立参考与审计，属于历史基线，当前执行结果以新输出目录为准。

离线重建与独立 PYPOWER/OpenDSS 审计在 `../tools/td_tsa_dsa/`，只供开发者使用；应显式设置 `EIG_RS_ROOT` 指向源码根。准备工具核对官方固定提交与 SHA-256，禁止从预期曲线反推输入。案例随附 `official-LICENSE`、`official-NOTICE` 及完整来源。

原始输入约束、历史独立参考门槛及八表／失败交付合同详见 [设计与来源](DESIGN.md)。
