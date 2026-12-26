# 完整 RSS 的本地及外部同步控制

本目录包含两个完整研究入口与所需的冻结资源，可整体复制到任意目录运行。
物理求解、AOE、内嵌程序与后处理由 `tensoreval-hil` 执行；外部模式额外使用 `plcc`。
不依赖原策略目录、Rust example 或 Python 生成器。以下命令在本目录执行。

## IEEE13 光伏调压

本地运行只需要一个程序：

```bash
tensoreval-hil --df ieee13.rss --result-dir /tmp/ieee13-rss-local
```

外部同步控制使用两个终端：

```bash
# 终端一。
tensoreval-hil --df --hil-config ieee13.toml ieee13.rss --result-dir /tmp/ieee13-rss-remote

# 终端二。
plcc --sync-peer 127.0.0.1:24040 --bee-id plcc-pv-675
```

原 AOE 81003、120 个 10 秒步、exact 线路模型和 20 秒设备延时保持不变。
入口只将原脚本资源前缀改为本目录 `assets/ieee13`，网络、模型和曲线原始字节保持不变。
输出原生十张具名结果表，不能把命令请求值当作设备实际响应。

## IEEE123 双 AOE 微网

```bash
# 终端一。
tensoreval-hil --df --hil-config ieee123.toml ieee123.rss --result-dir /tmp/ieee123-rss-remote

# 终端二。
plcc --sync-peer 127.0.0.1:25040 --bee-id plcc-ieee123
```

HIL 需要原生稀疏后端（KLU 或 MUMPS），PLCC 需要 HiGHS。同步模式不启动数据库或 MQTT。
若 HIL 自身也含 HiGHS，可省略 `--hil-config ieee123.toml` 在单进程内执行原 AOE。

`ieee123.rss` 绑定本目录原分钟输入及完整声明式配置，再包含原 `native/main.rss`。
原模型 70001/70002、初始化守卫、1440 步候选反馈、重试和唯一能量提交均保留，返回原生六表；
`passes`、`solvers` 与 `initialization` 包含本次真实扫描和优化记录。

## 资源与配置

`assets/` 是原研究资源的冻结分发副本，来源及字节摘要保存在 `assets/sources.json`，运行无需读取该记录。
不在此维护另一套手写物理参数；更新案例时应按原研究资源同步并重新验证。
`ieee13.toml` 和 `ieee123.toml` 只分配控制器、研究、连接及超时，不重复声明网络或时间轴。
结果目录按普通 tensoreval 导出规则写入，同名结果文件会被覆盖。

完整目录索引及二进制能力见 [HIL 案例总览](../README.md)。
