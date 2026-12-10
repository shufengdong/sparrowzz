"""只从通过独立审计的原始结果生成中文实验报告。"""

import csv
import json
import argparse
import os
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
RESULTS=ROOT/"results/v1"


def rebase_links(content, output):
    """生成内容中的路径以案例根目录解释，再转为输出文档的相对链接。"""
    def replace(match):
        target = match.group(2)
        if "://" in target or target.startswith(("#", "mailto:")):
            return match.group(0)
        path, separator, fragment = target.partition("#")
        relative = Path(os.path.relpath(ROOT / path, output.resolve().parent)).as_posix()
        if path.endswith("/"):
            relative += "/"
        return match.group(1) + relative + (separator + fragment if separator else "") + ")"
    return re.sub(r"(!?\[[^\]\n]*\]\()([^\)\n]+)\)", replace, content)


def rows(name,policy="optimized"):
    with (RESULTS/name/policy/"measurements.csv").open() as stream:
        return list(csv.DictReader(stream))


def main():
    global RESULTS
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results",nargs="?",type=Path,default=RESULTS)
    parser.add_argument("--output",type=Path,default=ROOT/"docs/history/results-report.md")
    parser.add_argument("--figures",default="figures")
    args=parser.parse_args()
    RESULTS=args.results
    data=json.loads((RESULTS/"validation.json").read_text())
    if not data["passed"] or len(data["records"])!=24:
        raise ValueError("正式24条轨迹尚未全部通过，禁止生成成功报告")
    comparisons=data["comparisons"]
    summaries={(r["scenario"],r["policy"]):r["summary"] for r in data["records"]}
    standard=[c for c in comparisons if "__" in c["scenario"]]
    total_opt=sum(c["optimized_inventory_adjusted_cost_yuan"] for c in standard)
    total_rule=sum(c["rule_inventory_adjusted_cost_yuan"] for c in standard)
    reduction=(total_rule-total_opt)/total_rule*100
    improved=sum(c["inventory_adjusted_saving_pct"]>0 for c in standard)
    minimum_pcc=min(min(r["summary"]["min_pcc_phase_kw"]) for r in data["records"])
    maximum_kva=max(r["summary"]["max_battery_phase_kva"] for r in data["records"])
    minimum_voltage=min(r["summary"]["min_microgrid_v_pu"] for r in data["records"])
    minimum_soc=min(r["summary"]["min_soc"] for r in data["records"])
    maximum_soc=max(r["summary"]["max_soc"] for r in data["records"])
    normal=summaries[("tou__normal","optimized")]
    surge=summaries[("island_load_surge","optimized")]
    lines=["# IEEE123 光储微网双 AOE：实测结果与技术解读", "",
        "## 1. 本次实际完成了什么", "",
        "正式批次包含12个场景、优化与规则两种策略，共24条完整24小时轨迹，合计34,560个已接受分钟工作点；每条都包含1080个并网点和360个离网点。原始数据、输入冻结身份和独立验收见 [results/v1](results/v1/) 与 [validation.json](results/v1/validation.json)。另用标准Cargo发布构建独立复验正常日、离网压力日，两条各1440分钟的量测与设备数值和正式批次逐列完全一致。", "",
        f"本次控制验收的结果：逐相反送样本0，储能逐相容量越限样本0，关键负荷失电样本0；全批次并网最低相购电功率为 **{minimum_pcc:.6f} kW**，储能最大单相视在功率 **{maximum_kva:.6f} kVA**，小于800/3 kVA额定边界。实际SOC范围 **{minimum_soc*100:.4f}%—{maximum_soc*100:.4f}%**，所有期末SOC均不低于60%。", "",
        f"这些结论不等于全天供电质量合格：全批次最低带电相电压为 **{minimum_voltage:.6f} pu**，存在低于0.95 pu的样本。调压器冻结和优化模型未显式约束交流电压，是本案例明确保留的研究边界；不把潮流收敛当作电压合格。", "",
        "## 2. 经济性：先处理库存差，再看收益", "",
        "两种策略均满足相同最低期末SOC，但逐相禁止反送会限制末段放电，实际期末库存仍可能不同。下面同时列出实际购电费及库存校正费用。超出初始电量的库存按同场景最低购电价除以充电效率折算替代购电价值；它不是售电收入，也不是电池寿命收益。规则基线同样经过真实AOE安全控制，不允许反送或透支SOC。", "",
        "| 场景 | 优化购电费/元 | 规则购电费/元 | 优化库存校正/元 | 规则库存校正/元 | 校正费用下降 | 优化/规则期末SOC |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for c in comparisons:
        a=summaries[(c["scenario"],"optimized")]; b=summaries[(c["scenario"],"rule")]
        lines.append(f"| [{c['scenario']}](results/v1/{c['scenario']}/optimized/summary.json) | {c['optimized_cost_yuan']:.2f} | {c['rule_cost_yuan']:.2f} | {c['optimized_inventory_adjusted_cost_yuan']:.2f} | {c['rule_inventory_adjusted_cost_yuan']:.2f} | {c['inventory_adjusted_saving_pct']:.2f}% | {a['terminal_soc']*100:.3f}% / {b['terminal_soc']*100:.3f}% |")
    lines += ["",f"在9个常规电价×负荷组合中，优化库存校正费用合计 **{total_opt:.2f}元**，规则合计 **{total_rule:.2f}元**，下降 **{reduction:.2f}%**；其中{improved}个改善、{9-improved}个退化。这里是9次独立实验费用之和，不是按实际发生概率加权的年度节约率。", "",
        "平价场景和部分高负荷场景没有经济优势，不能删掉后再宣称普遍有效。日前模型把光伏、并网储能按三相等分，并用固定损耗裕度；真实网络有Delta/Wye变压器相间功率交换、原生PV投入门槛、电压相关负荷和分钟预测偏差，AOE为了满足实际约束会偏离计划。日前最优是所建MILP的最优，不是最终交流运行费用的全局最优。平价时套利空间小，这些模型与执行差异更容易使优化方案落后于简单规则。", "",
        "![经济对比](figures/economic-comparison.svg)", "",
        "## 3. 正常日：同一控制链如何交接", "",
        f"正常分时电价场景优化购电费 **{normal['purchase_cost_yuan']:.2f}元**，SOC从60%运行到 **{normal['terminal_soc']*100:.4f}%**；全日无负荷切除。储能实际功率与日前设定不同的部分来自防倒送、原生限幅和离网构网残差平衡，不能把这两条曲线混称为执行误差。", "",
        "| 快照时刻 | 模式 | 光伏实际/kW | 储能实际/kW | PCC A/B/C / kW | 区间结束SOC |",
        "|---|---|---:|---:|---|---:|"]
    for minute in [0,420,600,720,960,1020,1320,1439]:
        r=rows("tou__normal")[minute]
        p=" / ".join(f"{float(r[f'pcc_{c}_kw']):.2f}" for c in "abc")
        lines.append(f"| {minute//60:02d}:{minute%60:02d} | {r['model']} | {float(r['actual_pv_kw']):.2f} | {float(r['actual_battery_kw']):.2f} | {p} | {float(r['soc_end'])*100:.4f}% |")
    lines += ["", "功率快照按区间左端时刻标记，SOC是该分钟区间接受后的值；23:59行的SOC对应24:00电量。10:00和16:00由协调快照切换联络与设备模式，不把这一稳态序列解释成同步并网瞬态。", "",
        "![正常日](figures/tou__normal.svg)", "",
        "## 4. 离网压力：切除、保持与分级恢复", "",
        "该场景将压力集中到可中断支路，关键组保持原始需求。11:00普通A相需求突增，12:00重要B相再突增，恢复条件逐级检查。它是有意设计的压力试验，不代表典型工业日曲线。日前预测中没有这些突增。", "",
        "| 时刻 | 普通组 | 重要组 | 关键组 | 实际储能/kW | SOC |",
        "|---|---|---|---|---:|---:|"]
    previous=("true","true")
    for r in rows("island_load_surge"):
        current=(r["normal_on"],r["important_on"])
        if current!=previous:
            minute=int(r["minute"])
            lines.append(f"| {minute//60:02d}:{minute%60:02d} | {'投入' if current[0]=='true' else '切除'} | {'投入' if current[1]=='true' else '切除'} | 保持供电 | {float(r['actual_battery_kw']):.2f} | {float(r['soc_end'])*100:.4f}% |")
        previous=current
    lines += ["",f"共 **{surge['load_switch_operations']}次**实际负荷开关动作，普通组未供电需求积分 **{surge['unserved_normal_kwh']:.3f} kWh**、重要组 **{surge['unserved_important_kwh']:.3f} kWh**、关键组 **0 kWh**。未供电量按未投入负荷的额定曲线需求计算，不能把电压相关负荷的功率变化也全部算成切负荷。关键组102、103、104分别验证实际功率与C相电压，并从全量电压轨迹复核，未只看组内总量。", "",
        "恢复门槛在本离散实现中按连续合格分钟样本计数，300 s对应5次扫描。因此首次合格样本与恢复动作时戳相差4分钟；它是采样计量约定，不宣称连续波形意义下精确等待300 s。重要组实际投入后计数清零，再检查普通组；需要严格物理延时的后续实现应使用合格起始时间戳和事件边界。", "",
        "![离网分级切复](figures/load-shedding.svg)", "",
        "## 5. 为什么必须逐相校核", "",
        "独立静态反例设置光伏300 kW、储能Idle、全微网额定负荷。PSA的PCC A/B/C为−20.861424、3.977811、40.254665 kW；合计仍正向购电约23.371 kW，但A相已反送。低压Delta光伏三条功率支路各100 kW，并不意味着108母线高压侧各相等额注入。原生OpenDSS实测光伏变压器高侧三相注入约132.084、98.990、68.481 kW，储能接入变压器也存在相间有功交换。", "",
        "[独立GFL点检](experiments/native_spot_check.json)使用OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5、固定tap、控制Off，原生求解收敛。PCC最大逐相差约0.00202 W，全部284个母线相电压最大差约5.79微伏，确认PCC相序与方向读取正确。这只验证指定GFL静态点，不能扩大成GFM原生数值等价或所有时序点对标通过。", "",
        "![逐相反送反例](figures/phase-counterexample.svg)", "",
        "`devices.csv`的`pv_a_kw/pv_b_kw/pv_c_kw`是原生Delta三条线间功率支路，不能与PCC导体逐相功率逐项相减。解释不同侧面的功率时必须同时说明设备接线、端口和功率定义。", "",
        "## 6. 电压与容量要单独阅读", "",
        "| 优化场景 | 最低/最高带电相电压/pu | 低于0.95 pu的分钟数 | 最大储能单相/kVA | 关键未供电/kWh |",
        "|---|---:|---:|---:|---:|"]
    for record in data["records"]:
        if record["policy"]!="optimized":continue
        s=record["summary"]
        lines.append(f"| {s['scenario']} | {s['min_microgrid_v_pu']:.6f} / {s['max_microgrid_v_pu']:.6f} | {record['undervoltage_minutes']} | {s['max_battery_phase_kva']:.3f} | {s['unserved_critical_kwh']:.3f} |")
    lines += ["", "低压统计是‘微网任一带电相低于参考值’的分钟样本计数，不是连续波形精确越限时长；切除负荷后的0电压没有混入带电相包络，但仍在全量电压文件中保留。", "",
        "## 7. 复现证据与后续研究", "",
        "正式输入逐文件SHA、二进制及运行源码见 [冻结身份](results/v1/_inputs/identity.json)，全部24次运行命令见 [execution.json](results/v1/execution.json)，标准构建后两条独立完整日复验见 [standard-cargo-replay.json](experiments/standard-cargo-replay.json)。初轮失败及场景修订见 [scenario-evolution.md](docs/history/scenario-evolution.md)，不会覆盖成最终成功轨迹。", "",
        "当前结果支持：两种运行模式的AOE控制链确实工作；逐相防倒送和离网分级供电可被物理轨迹审计；经济优化的实际收益依赖预测与模型精度，不能只展示最优目标值。后续应研究含变压器相间分配和电压约束的更准确计划模型、滚动重优化、严格事件延时、电池老化以及频率与同步并网动态。"]
    content="\n".join(lines)+"\n"
    relative_results=Path(os.path.relpath(RESULTS,ROOT)).as_posix()
    if (RESULTS/"milp-migration.json").exists():
        migration=json.loads((RESULTS/"milp-migration.json").read_text())
        if not migration["passed"]:
            raise ValueError("AOE求解迁移尚未通过，不能生成新版成功报告")
        maximum_difference=max(abs(r["objective_difference"]) for r in migration["records"])
        times=[r["solver_wall_time_ms"] for r in migration["records"]]
        proof=(f"本报告采用 `{relative_results}`，由并网 SyncAoe 内的真实 MILP 动作求解。"
               f"12个优化场景各执行1次1152变量、961行约束的求解，均得到并校验最优解；规则基线求解次数为0。"
               f"与首版同一完整预测的目标最大差为 {maximum_difference:.3g} 元，实际求解墙钟耗时范围为 {min(times):.3f}—{max(times):.3f} ms。"
               "不同退化最优计划不要求逐变量相同，全部新版物理轨迹重新运行和独立验收。\n\n"
               f"完整变量、分支动作、预测绑定和计划发布标志可从 [{relative_results}/tou__normal/optimized/optimization-audit.json]"
               f"({relative_results}/tou__normal/optimized/optimization-audit.json) 核查；"
               f"模型等价性及约束残差见 [MILP迁移验收]({relative_results}/milp-migration.json)。\n\n")
        content=content.replace("## 1.",proof+"## 1.",1)
        content=content.replace("另用标准Cargo发布构建独立复验正常日、离网压力日，两条各1440分钟的量测与设备数值和正式批次逐列完全一致。", "本轮使用标准Cargo发布构建，冻结了案例运行器和核心求解源码。")
        content=content.replace("标准构建后两条独立完整日复验见 [standard-cargo-replay.json](experiments/standard-cargo-replay.json)", "本轮日前模型迁移复验见 [milp-migration.json](results/v1/milp-migration.json)")
    if (RESULTS/"strategy-migration.json").exists():
        strategy=json.loads((RESULTS/"strategy-migration.json").read_text())
        if not strategy["passed"] or len(strategy["records"])!=24:
            raise ValueError("通用驱动迁移尚未通过，不能生成第三版成功报告")
        maximum_power=max(value for r in strategy["records"]
                          for table in r["maximum_absolute_differences"].values()
                          for key,value in table.items() if key.endswith("_kw"))
        maximum_soc=max(value for r in strategy["records"]
                        for table in r["maximum_absolute_differences"].values()
                        for key,value in table.items() if key.startswith("soc_"))
        physical_trials=sum(r["summary"]["physical_trials"] for r in data["records"])
        maximum_attempts=max(int(row["control_iterations"]) for record in data["records"]
                             for row in rows(record["scenario"],record["policy"]))
        stage_scans=sum(sum(r["stage_model_scan_counts"].values()) for r in strategy["records"])
        proof=("本轮进一步把规划触发、96段计划选择、规则设点、终值补偿、并离网模式、恢复计时及反馈纠偏全部迁入两个AOE CSV。"
               "运行示例使用PSA公开的 `AoeSnapshotDriver`，按初始化、提案、反馈、提交四阶段执行；电气适配器只负责设备应用、真实量测和独立硬验收。"
               "24条轨迹均核查了初始化求解次数、逐轮双模型扫描、控制来源互斥、恢复状态写入阶段及1440次能量提交。"
               f"与第二版同一曲线相比，逐分钟离散状态及尝试次数一致，功率最大差 {maximum_power:.3g} kW，SOC最大差 {maximum_soc:.3g}。"
               "验收依据见 [通用驱动迁移审计](results/v1/strategy-migration.json)，架构说明见 [AOE与通用驱动的职责](docs/aoe-driver-migration.md)。\n\n")
        proof+=(f"本批次实际执行 **{physical_trials:,}次候选潮流**，得到34,560个接受工作点；"
                f"每个接受分钟平均{physical_trials/34560:.3f}次试算，最多{maximum_attempts}次，"
                f"分钟阶段共{stage_scans:,}次模型扫描，另有48次初始化模型扫描。"
                "扫描、潮流试算和能量提交是不同计数，不能用试算次数推算仿真时长。"
                "[08:30逐轮实例](docs/control-trace-walkthrough.md)展示了反送反馈、设点改变和一次SOC提交。\n\n")
        content=content.replace("## 1.",proof+"## 1.",1)
        content=content.replace("本轮日前模型迁移复验见", "本轮优化及策略迁移分别见 [strategy-migration.json](results/v1/strategy-migration.json) 与")
    content=content.replace("results/v1",relative_results).replace("figures/",args.figures.rstrip("/")+"/")
    args.output.write_text(rebase_links(content, args.output))
    print(f"已从24条通过审计的轨迹生成{args.output}。")


if __name__=="__main__":main()
