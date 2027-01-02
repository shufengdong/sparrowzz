#!/usr/bin/env python3
"""只读核查非 bundle 示例入口，按需再生目录；不构建或运行仿真。"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tomllib

DSS = Path(__file__).resolve().parents[1]
REPOSITORY = DSS.parents[1]
CATALOG = DSS / 'docs/example_entrypoints.json'
DOCUMENT = DSS / 'docs/example_entrypoints.md'
CASE_NAMES = ['low_voltage_cap', 'switch_control', 'ieee13_pv_voltage_control',
              'ieee123_microgrid_aoe', 'ieee123_restoration_aoe', 'decc_admm_aoe', 'ieee33_stochastic_aoe']


def relative(path, root=REPOSITORY):
    """输出可移植的仓库相对路径。"""
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


def digest(path):
    value = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            value.update(block)
    return value.hexdigest()


def audit_rss(path, root=REPOSITORY):
    """核查显式文件输入及递归 include；不把静态检查当作执行证明。"""
    dependencies, errors, visited = {}, [], set()

    def visit(source):
        source = source.resolve()
        if source in visited:
            return
        visited.add(source)
        if not source.is_file():
            errors.append('缺少文件：' + relative(source, root))
            return
        text = source.read_text()
        for target in re.findall(r'^\s*#include\s+([^\s]+)', text, re.M):
            dep = root / target
            dependencies[relative(dep, root)] = dep.is_file()
            visit(dep)
        for target in re.findall(r'\b(?:import_dss|import_bmopf|import_df|project_dss_static_model|ds_dss_execution_plan|ds_dss_harmonic_plan)\s*\(\s*"([^"]+)"', text):
            dep = root / target
            dependencies[relative(dep, root)] = dep.is_file()
            if not dep.is_file():
                errors.append('缺少文件：' + relative(dep, root))
        for target in re.findall(r'alias\("([^"]+)",\s*strategy_dir\)', text):
            dep = root / target
            dependencies[relative(dep, root)] = dep.is_dir()
            if not dep.is_dir():
                errors.append('缺少策略目录：' + relative(dep, root))
    visit(path)
    text = path.read_text() if path.is_file() else ''
    return {'path': relative(path, root), 'acceptance': 'runtime',
            'functions': sorted(set(re.findall(r'\b((?:ds_|import_|project_dss)[\w]+)\s*\(', text))),
            'dependencies': [{'path': key, 'exists': value} for key, value in sorted(dependencies.items())],
            'errors': sorted(set(errors))}


def official_inventory():
    """只分类既有转换报告；不重复执行已发布 bundle。"""
    with (DSS / 'rssbundle/conversion_report.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    groups = {key: [row for row in rows if row['status'] == key]
              for key in ['converted', 'unsupported', 'not_standalone_entry']}
    return {'acceptance': 'opendss_fixed_reference',
            'candidate_binary_identity': 'record_only',
            'evidence_level': '此前已检查；本轮仅复用既有报告，不读 bundle manifest、不重复哈希/投影/仿真',
            'source': 'sparrowzz/dss/rssbundle/conversion_report.csv',
            'publication_evidence': 'sparrowzz/dss/rssbundle/docs/README.md',
            'counts': {key: len(value) for key, value in groups.items()},
            'standalone_count': len(groups['converted']) + len(groups['unsupported']),
            'numerical_boundary': '既有审计记录 16 份 gfm_provenance.numerical_parity=false：固定十五例 GFM 集及 Microgrid/ISource/Master；psa_gfm_approx_v1 不代表 OpenDSS 全动态数值等价。本轮不重新核查。',
            'entries': groups}


def external_inventories():
    """独立上游各自保留来源清单及相对路径命名空间。"""
    root = DSS / 'rssbundle'
    inventories = []
    for report in sorted(root.rglob('conversion_report.csv')):
        if report.parent == root or any(part.endswith('.rssbundle') for part in report.relative_to(root).parts):
            continue
        with report.open() as stream:
            rows = list(csv.DictReader(stream))
        groups = {key: [row for row in rows if row['status'] == key]
                  for key in ['converted', 'unsupported', 'not_standalone_entry']}
        inventories.append({'source': relative(report),
                            'namespace': report.parent.relative_to(root).as_posix(),
                            'counts': {key: len(value) for key, value in groups.items()},
                            'acceptance': 'opendss_fixed_reference', 'entries': groups})
    return inventories


def basic_entries():
    rows = []
    for source in sorted((DSS / 'basic').glob('*.rss')):
        item = audit_rss(source)
        name = source.name
        study = ('谐波' if 'harmonic' in name else '短路' if 'short_circuit' in name else
                 '主从分裂' if 'master_slave' in name else 'QSTS' if 'qsts' in name or name == '4bus_dy_run.rss' else '静态潮流')
        features = ['with_tsa', 'with_dsa', 'aoe-strategy']
        if study in ['谐波', '主从分裂'] or name == 'aoe_switch_control_qsts.rss':
            features.append('with_dsa_mumps（或相应数值后端）')
        output_format = 'parquet' if study == '短路' else 'csv'
        item.update(kind=study, cli='tensoreval --df ' + item['path'] + ' --result-dir /tmp/NEW_RESULT_DIR --output-format ' + output_format,
                    runtime_dependencies=['tensoreval', '显式模型/JSON/策略资产与 include 依赖'],
                    build_features=features, python_business_host=False,
                    evidence_level='本轮静态入口/显式依赖检查；已登记运行见 execution_evidence，迁移前记录与旧点检见 historical_execution_evidence',
                    semantic_boundary='显式三轮数据交换，不保证第三轮收敛；不是 HELICS 联邦' if study == '主从分裂' else
                    '原生 QSTS 默认导出末态；全部时步须显式 result_steps="all"，策略累计审计按各表合同' if study == 'QSTS' else '仅脚本声明的研究/输出')
        rows.append(item)
    return rows


def strategy_entries():
    rows = []
    for name in CASE_NAMES:
        directory = DSS / 'strategies' / name
        entry = DSS / 'basic' / ('aoe_' + name + '_qsts.rss') if name in CASE_NAMES[:2] else directory / 'native/main.rss'
        item = audit_rss(entry)
        cli = 'tensoreval --df ' + relative(entry) + ' --result-dir /tmp/NEW_RESULT_DIR'
        if name == 'ieee123_microgrid_aoe':
            cli = 'bash sparrowzz/dss/strategies/ieee123_microgrid_aoe/native/run.sh TENSOREVAL tou__normal optimized /tmp/NEW_RESULT_DIR'
        item.update(name=name, directory=relative(directory), cli=cli, python_business_host=False,
                    runtime_dependencies=['同一 tensoreval 完成 AOE 控制、原生物理、状态推进；按案例需要启用数值后端',
                                          '模型/点表/原始场景及已维护的离线适配；完整输入闭包见各案例 README'],
                    python_role='只用于离线生成、运行前身份记录及独立验收；不参与运行期业务/物理闭环',
                    evidence_level='前次完整数值验收已检查；本轮静态核查当前入口，不把旧结果当新运行',
                    evidence=['sparrowzz/dss/strategies/README.md',
                              'psa/docs/PSA_IMPORT_AND_RELEASE.md'],
                    previous_binary_sha256='3fa8bcd032935e71f8902fd976d0ac2d133f48fb7ba3810e516e63423aa9729e',
                    previous_scope='同一二进制七例；IEEE123双AOE 12场景×2策略完整日、IEEE13 120步、三论文案例独立OpenDSS验收、低电压/开关原RSS',
                    formal_verification='当前验收要求运行成功并产出有效结果；独立参考仅保留历史研究记录')
        rows.append(item)
    return rows


def helics_entries():
    rows = []
    for case in json.loads((DSS / 'helics/catalog.json').read_text())['cases']:
        directory = DSS / 'helics' / case['case_id']
        manifest = directory / 'manifest.json'
        errors = []
        if digest(manifest) != case['manifest_sha256']:
            errors.append('catalog 与案例 manifest 哈希不符')
        data = json.loads(manifest.read_text())
        for item in data['files']:
            target = (directory / item['path']).resolve()
            if not target.is_relative_to(directory.resolve()):
                errors.append('资产路径越界：' + item['path'])
            elif not target.is_file() or digest(target) != item['sha256']:
                errors.append('资产缺失或哈希不符：' + item['path'])
        rows.append({'path': relative(directory), 'acceptance': 'runtime_protocol', 'kind': '真实 HELICS 协同集成实验',
                     'cli': 'tensoreval-helics cosim run --case ' + case['case_id'] + ' --result-dir /tmp/NEW_RESULT_DIR',
                     'tensoreval_monolithic_equivalent': False,
                     'runtime_dependencies': ['tensoreval-helics', 'HELICS 3.7.1 与发行依赖', '本机 broker 与独立 federate 角色进程', 'Parquet 案例资产'],
                     'evidence_level': '本轮资产/catalog哈希闭包；既有发布validate/run/replay记录，本轮未重新运行联邦',
                     'semantic_boundary': '单体 Exact Newton 只作电气 baseline，不能替代联邦时间/迭代、消息重放、角色失联和回收验收',
                     'evidence': ['sparrowzz/dss/helics/README.md', 'psa-helics/src/case/runner.rs', 'psa-helics/src/qsts/runner.rs'],
                     'errors': errors})
    return rows


def psa_examples():
    cargo = tomllib.loads((REPOSITORY / 'psa/Cargo.toml').read_text())
    declared = {entry['name']: entry for entry in cargo.get('example', [])}
    names = set(declared) | {path.stem for path in (REPOSITORY / 'psa/examples').glob('*.rs')}
    kinds = {'dss_to_bmopf': '离线模型转换工具', 'build_rspower_package': '离线软件包生成工具',
             'codex_aoe_voltage_case': '库 API 示例及 IEEE13 独立参考',
             'ieee123_microgrid_aoe': '库 API 示例及双 AOE 独立参考',
             'aoe_strategy_qsts': '库 API 示例；原生 RSS 见 PSA 索引',
             'transmission_timeseries': '库 API/流式回调示例；原生 RSS 边界见 PSA 索引'}
    rows = []
    for name in sorted(names):
        data = declared.get(name, {})
        path = REPOSITORY / 'psa' / data.get('path', 'examples/' + name + '.rs')
        rows.append({'name': name, 'path': relative(path), 'exists': path.is_file(),
                     'kind': kinds.get(name, 'Rust Cargo 示例；需按 PSA 索引确认语义'),
                     'required_features': data.get('required-features', []),
                     'cli_type': 'cargo run -p psa --example ' + name + ' --no-default-features（按需显式 features）',
                     'evidence_level': '动态读取 Cargo 声明和入口存在性；本工具不构建/运行'})
    return rows


def note_inventory():
    tracked = subprocess.check_output(['git', '-C', str(DSS.parents[0]), 'ls-files', '-z', 'dss/notes']).decode().split('\0')
    lecture = 'notes/含构网型逆变器的配微协同仿真实验/'
    names = ['gfl.rss', 'gfm.rss', 'minimal.rss', 'pv100.rss', 'pv300.rss', 'read-results.rss', 'read-pv.rss', 'invalid-result.rss']
    return {'tracked_files': sorted(path for path in tracked if path),
            'availability': 'notes教学副本属于本地历史资料；重复的受控教学快照目录已移除，完整日使用策略案例的原生入口',
            'historical_teaching_evidence': {'source_identity': 'sparrowzz/dss/docs/history/teaching_snapshots/source_identity.json',
                                             'execution': 'sparrowzz/dss/docs/history/teaching_snapshots/execution.json'},
            'local_only_entries': [{'path': lecture + 'experiments/tensoreval-snapshot/' + name,
                                    'kind': '预期拒绝' if name == 'invalid-result.rss' else '结果读取工具' if name.startswith('read-') else '教学电气快照'} for name in names]
                                  + [{'path': lecture + 'assets/case-v2/teaching-gfl.rss', 'kind': '旧 v2 教学资产副本'}],
            'current_full_day_entry': 'sparrowzz/dss/strategies/ieee123_microgrid_aoe/native/main.rss',
            'boundary': '课件既有结果保持历史身份；受控讲稿更新当前入口，PPTX未重新生成'}


def make_catalog(execution_evidence):
    official, basic, strategies, helics, rust = official_inventory(), basic_entries(), strategy_entries(), helics_entries(), psa_examples()
    external = external_inventories()
    bundle_count = official['counts']['converted'] + sum(item['counts']['converted'] for item in external)
    notes = note_inventory()
    historical = {'root_rss_before_basic': 'sparrowzz/dss/docs/history/basic_examples/execution-before-move.json',
                  'basic_migration_runtime': 'sparrowzz/dss/docs/history/basic_examples/migration-runtime.json'}
    errors = [entry['path'] + '：' + error for entry in basic + strategies + helics for error in entry['errors']]
    errors += ['历史教学证据缺失：' + path for path in notes['historical_teaching_evidence'].values()
               if not (REPOSITORY / path).is_file()]
    errors += ['历史基础案例证据缺失：' + path for path in historical.values() if not (REPOSITORY / path).is_file()]
    errors += ['PSA 入口缺失：' + entry['path'] for entry in rust if not entry['exists']]
    for report in execution_evidence.values():
        if not isinstance(report, dict):
            continue
        if report.get('passed') is False or report.get('status') == 'failed':
            errors.append('已登记执行报告未通过：' + report.get('report_path', '未知报告'))
        for record in report.get('records', []):
            path = REPOSITORY / record['path']
            if record.get('source_sha256') and (not path.is_file() or digest(path) != record['source_sha256']):
                errors.append('入口与已登记实际运行身份不符：' + record['path'])
            for item in basic:
                if item['path'] == record['path']:
                    item['execution_status'] = {'exit_code': record['exit_code'], 'passed': record['passed'],
                                                'expected_failure': record.get('expected_failure', False),
                                                'scope': '已登记CLI运行及输出；保留原身份，不代表本次重跑或新增独立OpenDSS数值对标'}
    paper_report = execution_evidence.get('paper_cases_current_tip', {})
    for item in strategies:
        current = paper_report.get('cases', {}).get(item['name'])
        if current:
            item['current_formal_validation'] = {'passed': current.get('passed'),
                                                  'binary_sha256': paper_report.get('binary_sha256'),
                                                  'report_path': paper_report.get('report_path')}
            item['evidence_level'] = '已登记正式原生运行及独立OpenDSS验收；原运行身份见execution_evidence，不代表本次重跑'
    return {'schema': 'dss.example-entrypoints/2',
            'acceptance_policy': {'opendss_parity_scope': 'sparrowzz/dss/rssbundle',
                                  'other_examples': 'runtime', 'helics_examples': 'runtime_protocol',
                                  'reference': '固定输入、OpenDSS参考数据、比较量及容差；不随候选引擎版本更新',
                                  'candidate_binary_identity': 'record_only',
                                  'documentation': 'sparrowzz/dss/docs/example_acceptance.md'},
            'scope': f"目录分类与非 bundle 静态检查；不构建、不运行仿真，不重复已检查的{bundle_count} bundle",
            'evidence_levels': {'static': '本轮检查入口/显式依赖或声明的哈希；不证明数值',
                                'previous_numeric': '已读取的前次实际完整验收；不能冒充本轮当前源码重跑',
                                'execution': 'execution_evidence登记的实际CLI运行；退出成功与独立数值验收分别记录',
                                'integration': '真实broker/federates协议验收，单体潮流不等价'},
            'official_inventory': official, 'external_inventories': external, 'basic_rss': basic, 'strategies': strategies,
            'helics_integration': helics, 'psa_cargo_examples': rust, 'psa_index': 'psa/examples/README.md',
            'notes': notes, 'historical_execution_evidence': historical, 'execution_evidence': execution_evidence, 'errors': errors}


def render(data):
    official = data['official_inventory']
    external = data['external_inventories']
    bundle_count = official['counts']['converted'] + sum(item['counts']['converted'] for item in external)
    basic_runtime = data['execution_evidence'].get('basic_rss', {})
    basic_runtime_text = '基础案例后续成功运行尚未登记。'
    if basic_runtime.get('passed') is True:
        basic_runtime_text = ('基础案例 CLI 运行登记在 `execution_evidence.basic_rss`：' +
                              str(basic_runtime.get('count', len(basic_runtime.get('records', [])))) +
                              ' 个基础 RSS 运行成功并通过输出检查。')
        checks = basic_runtime.get('regression', {})
        if checks.get('passed') is True and checks.get('tests', 0) > 0:
            basic_runtime_text += ('另有 ' + str(checks['tests']) +
                                   ' 项真实 CLI 回归验证末态交付和延时开断、支路电流与重求解。')
        basic_runtime_text += '具体二进制、输入身份及验证范围见 JSON；CLI 成功不扩张为新增 OpenDSS 数值对标。'
    regression = data['execution_evidence'].get('current_tip_regression', {})
    regression_text = ('实际回归尚未登记。' if not regression else
                       '已登记的历史回归：MEMS库' + str(regression['mems_library_passed']) + '项及dss_script ' + str(regression['dss_script_passed']) +
                       '项通过，跳过 `' + regression['filtered_test'] + '`；不代表本次更新重新执行。')
    paper_names = [item['name'] for item in data['strategies'] if item.get('current_formal_validation', {}).get('passed')]
    paper_text = ('历史登记的独立验收：' + '、'.join(paper_names) + '，原运行身份及报告见JSON。') if paper_names else '历史独立验收尚未登记。'
    lines = ['# 示例入口与证据目录', '', '本文件由 `dss/tools/audit_example_entrypoints.py --write` 生成，机器清单见 [example_entrypoints.json](example_entrypoints.json)。从 eig-rs 根目录执行：', '',
             '```bash', 'python3 sparrowzz/dss/tools/audit_example_entrypoints.py --check', '```', '',
             f"工具不构建、不执行仿真。{bundle_count} 个 bundle 仅复用各来源报告与发布记录，不重新读取 manifest、核验哈希或投影。官方清单中的 {official['counts']['unsupported']} 个未支持入口和 {official['counts']['not_standalone_entry']} 个模型或片段仅分类，不自动运行或修复。", '',
             '## 当前验收规则', '',
             '只有 `rssbundle/` 要求固定 OpenDSS 参考数值对标；基础 RSS、策略等现有案例检查运行及有效结果。HELICS 继续检查联邦协议与结果交付。详见[案例验收规则](example_acceptance.md)。候选 tensoreval 的版本和 SHA 只记录，不作为准入条件；历史验收记录不随规则变更改写。', '',
             '[HIL 案例](../hil/README.md)由独立索引维护，按声明检查退出码、动作与通信证据，不计入本 JSON 的基础 RSS 数量。预期保护失败与实际保护通过分别记录；重新生成本目录不会运行 HIL 案例。', '',
             '## 如何判断“独立运行”', '',
             '一个 tensoreval 进程须完成该案例的业务判断、求解、物理反馈和状态推进。Python 离线生成、身份冻结与独立验收分别登记；零 `dssprocess` 不能推导零 Python 业务宿主。真实 HELICS 实验单列协同集成，不能以单体潮流替代。', '',
             '静态依赖检查、历史完整数值验收、已登记 CLI 运行及真实协同协议验收是不同证据。JSON 的 `execution_evidence` 保留原运行身份；重新生成目录不执行这些研究，不据 `/tmp` 是否仍在而伪造新验收。下文“已登记”均不表示本次按最新源码重新运行。', '',
             '## 官方发行清单（此前已检查）', '',
             '| 分类 | 数量 | 证据 |', '|---|---:|---|']
    for key, title in [('converted', '已发布 bundle'), ('unsupported', '未支持入口'), ('not_standalone_entry', '模型或片段')]:
        lines.append('| ' + title + ' | ' + str(official['counts'][key]) + ' | [既有转换报告](../rssbundle/conversion_report.csv) |')
    lines += ['', 'JSON 的兼容字段 `standalone_count` 为 converted 与 unsupported 桶之和（' + str(official['standalone_count']) + '），不证明这些来源都具备独立 Circuit、Solve 或完整依赖。not_standalone_entry 同时包含可显式研究的完整模型和不能独立运行的片段；选择规则见 [研究类型选择](dss_to_rss.md#study-selection)。最新发布依据见 [rssbundle 发布清单](../rssbundle/docs/README.md)。', '', official['numerical_boundary'], '']
    if external:
        lines += ['## 独立来源清单', '', '| 来源 | 已发布 | 未发布 | 模型或片段 |', '|---|---:|---:|---:|']
        for inventory in external:
            counts = inventory['counts']
            namespace = inventory['namespace']
            lines.append(f"| [{namespace}](../rssbundle/{namespace}/conversion_report.csv) | {counts['converted']} | {counts['unsupported']} | {counts['not_standalone_entry']} |")
        lines += ['', '独立来源的身份、参考及发布依据见 [rssbundle 发布清单](../rssbundle/docs/README.md)。', '']
    lines += ['## basic 基础案例', '', '命令均从 eig-rs 根目录运行；运行前准备显式列出的资产和所需数值后端。', '',
              '| 入口 | 类型 | CLI | 证据/边界 |', '|---|---|---|---|']
    for item in data['basic_rss']:
        proof = '已登记CLI成功（原运行身份与独立数值证据另列）' if item.get('execution_status', {}).get('passed') else '本轮静态检查'
        lines.append('| [' + Path(item['path']).name + '](../basic/' + Path(item['path']).name + ') | ' + item['kind'] + ' | `' + item['cli'] + '` | ' + proof + '；' + item['semantic_boundary'] + ' |')
    lines += ['', '原生 QSTS 的常规电气表默认仅导出末态。若要全部时步，在脚本参数表显式设置 `result_steps="all"`；这不是命令行全局开关，也不改变原时间轴或策略门槛。DSS 执行计划门面遵循其独立输出合同。', '',
              '## 七个当前策略案例', '', '| 案例 | 当前入口 | 证据 |', '|---|---|---|']
    for item in data['strategies']:
        target = 'model.csv' if item['name'] in CASE_NAMES[:2] else 'README.md'
        proof = '当前验收仅要求运行与有效输出；历史OpenDSS验收保留原身份' if item.get('current_formal_validation', {}).get('passed') else '当前验收仅要求运行与有效输出；本轮检查入口'
        lines.append('| [' + item['name'] + '](../strategies/' + item['name'] + '/' + target + ') | `' + item['cli'] + '` | ' + proof + ' |')
    lines += ['', '低电压观察与开关分别复用基础 RSS；其余由各自 `native/main.rss` 进入同进程 AOE/原生物理。IEEE123 双 AOE 的薄启动器仅冻结身份并注入 `inputs/spec`，无 Python 业务宿主。当前只要求运行成功并产出有效结果；运行身份继续记录，独立参考为历史研究证据。' + paper_text + 'IEEE13和双AOE完整轨迹保留前次数值证据身份。具体范围与二进制 SHA-256 见 JSON。', '',
              '## HELICS 协同集成', '', '| 案例 | 原目标入口 | 单体替代 |', '|---|---|---|']
    for item in data['helics_integration']:
        lines.append('| [' + Path(item['path']).name + '](../helics/README.md) | `' + item['cli'] + '` | 不等价；保留 broker/federates |')
    lines += ['', '本轮检查案例文件闭包及 catalog 哈希；既有发布 validate/run/replay 是前次协议证据。本轮未重新启动联邦。', '',
              '## PSA Rust Cargo 示例与输入', '', '[PSA 示例索引](../../../psa/examples/README.md)维护原生 RSS、API/流式回调和独立参考的具体边界。下表动态读取 Cargo 与根 `.rs` 入口，不将离线工具或历史对照计入“全部仿真案例通过”。', '',
              '| Cargo 入口 | 类别 | required-features |', '|---|---|---|']
    for item in data['psa_cargo_examples']:
        lines.append('| `' + item['name'] + '` | ' + item['kind'] + ' | `' + ','.join(item['required_features']) + '` |')
    lines += ['', '## 历史课件与已移除教学快照', '', data['notes']['availability'] + '。原 ignored 文件不改写。', '',
              '旧教学快照的[来源身份](history/teaching_snapshots/source_identity.json)和[八项实际运行记录](history/teaching_snapshots/execution.json)已归档；其中的文件路径、哈希、命令和结果属于删除前的历史身份，不作为当前可运行入口或本轮验证。原案例可从删除前的 sparrowzz 提交 `c7d7fcc` 查阅。', '',
              '当前完整日使用[IEEE123 双 AOE 原生入口](../strategies/ieee123_microgrid_aoe/README.md)；它与旧单工作点快照的研究范围不同。课件第三版数值与实验保留原身份，重新生成此索引不重建 PPTX，也不重跑课件实验。', '',
              '## 已登记的实际验证记录', '',
              '基础案例迁移前的十八项[旧运行记录](history/basic_examples/execution-before-move.json)保留原路径、哈希和结果；它们不作为新目录的运行证据。机器清单格式为 `dss.example-entrypoints/2`，基础入口使用 `basic_rss` 字段。', '',
              '目录迁移时的[旧二进制点检](history/basic_examples/migration-runtime.json)共运行十八项：十七项成功，开关控制一项报告 `aoe_strategy_unknown_target`。同一二进制在隔离目录运行迁移前原文件复现相同拒绝；这份历史报告保留失败原貌，与后续修复验收分别登记。', '',
              basic_runtime_text, '',
              'JSON 的 `execution_evidence` 还登记PSA新RSS与重建Rust例程对照、论文案例正式验收及拒绝性测试；已移除教学快照的旧运行记录单独归档。' + regression_text + '入口的CLI成功不扩张为新增OpenDSS逐点对标。', '',
              '## 更新目录', '', '```bash',
              'python3 sparrowzz/dss/tools/audit_example_entrypoints.py --write',
              'python3 sparrowzz/dss/tools/audit_example_entrypoints.py --check', '```', '',
              '仅在已有实际运行报告时用 `--execution-report FILE` 登记其 JSON 元数据，再执行 `--write`。工具不运行该报告中的命令，不将报告登记解释为重新数值验证。']
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--check', action='store_true', help='只读核查并检查受控目录是否同步（默认）')
    action.add_argument('--write', action='store_true', help='再生受控 JSON 和 Markdown 目录')
    parser.add_argument('--execution-report', type=Path, help='登记独立执行的实际运行报告 JSON；不执行命令')
    args = parser.parse_args()
    previous = json.loads(CATALOG.read_text()) if CATALOG.exists() else {}
    evidence = json.loads(args.execution_report.read_text()) if args.execution_report else previous.get('execution_evidence', {})
    data = make_catalog(evidence)
    if data['errors']:
        print('\n'.join(data['errors']), file=sys.stderr)
        return 1
    content = json.dumps(data, ensure_ascii=False, indent=2) + '\n'
    markdown = render(data)
    if args.write:
        CATALOG.write_text(content)
        DOCUMENT.write_text(markdown)
    elif not CATALOG.exists() or not DOCUMENT.exists() or CATALOG.read_text() != content or DOCUMENT.read_text() != markdown:
        print('目录未同步；核查差异后运行 --write。', file=sys.stderr)
        return 1
    counts = data['official_inventory']['counts']
    print(json.dumps({'passed': True, 'basic_rss': len(data['basic_rss']), 'strategy_cases': len(data['strategies']),
                      'helics_cases': len(data['helics_integration']), 'psa_cargo_examples': len(data['psa_cargo_examples']),
                      'official_previous_report': counts, 'bundle_rechecked': False}, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
