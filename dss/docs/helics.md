# PSA HELICS 应用 API

[//]: # (docs-overview)
## 文档总览

本目录由 psa-helics 的类型注册表生成，供 zjudss 等服务端按 section 检索。文档与案例资源分离：`catalog.json` 登记已发布 QSTS 案例，`examples.json` 登记全部原生运行案例，文档不是案例。

HELICS 布局共生成 7 份 Markdown；修改说明时同步本仓库 `psa-helics/src/app_contract/docs.rs` 的模板，再更新生成文档及清单。机器合同描述注册表，案例投影清单描述具体案例的完整输入。

案例位于 `sparrowzz/dss/helics`，共享文档位于 `sparrowzz/dss/docs`。可用状态取决于生成器启用的功能；发布时应与目标程序使用相同的 `native-helics,qsts-mumps,rss-model-input,td-tsa` 功能集合，并核对 `cosim contract --json` 与机器目录中的 `catalog/helics-engine.json` 完全一致。

- 引擎：`psa_helics`
- 结果协议：`psa-helics-parquet-v1`
- 合同版本：1
- HELICS：3.7.1

## 目录

- [helics-api-reference.md](helics-api-reference.md)
- [helics-input-reference.md](helics-input-reference.md)
- [helics-result-reference.md](helics-result-reference.md)
- [helics-workflows.md](helics-workflows.md)
- [helics-examples.md](helics-examples.md)
- [helics-compatibility.md](helics-compatibility.md)
- `catalog/helics-manifest.json`：文件哈希与章节索引

更新文档时先生成暂存副本，再校验并同步以下清单登记的文件；保留同目录其他引擎的文档。

```bash
tensoreval-helics api-docs --layout helics --out STAGING_DOCS
tensoreval-helics api-docs --layout helics --out STAGING_DOCS --verify
```
