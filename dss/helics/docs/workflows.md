# Workflows

[//]: # (select-template)
## Select Template

从已发布案例模板开始，或按研究目标建立新案例；用户研究不直接修改公共案例。

[//]: # (edit-inputs)
## Edit Inputs

按网络编辑模型表、曲线/事件和 Struct 参数；每次编辑产生 revision 与血缘。

[//]: # (confirm)
## Confirm

服务端按 schema 校验、展示输入/输出摘要，用户确认后冻结私有输入。

[//]: # (run)
## Run

adapter 在私有输入树与结果/报告目录上启动发行二进制；result-dir 只发布 Parquet。

[//]: # (cancel)
## Cancel

取消终止整个联邦进程组；失败或取消不发布部分结果。

[//]: # (replay)
## Replay

按冻结输入和实际接受时间线重放，不重新读取用户当前可变输入。

