"""从实际四阶段审计生成一个分钟控制闭环的教学解读。"""

import argparse
import csv
import gzip
import json
from pathlib import Path
from write_report import rebase_links

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    args = parser.parse_args()
    args.results = args.results.resolve()
    directory = args.results / "tou__normal/optimized"
    with (directory / "measurements.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    selected = max(rows, key=lambda row: int(row["control_iterations"]))
    minute = int(selected["minute"])
    commands, feedback, commits = {}, {}, []
    with (directory / "aoe-audit.ndjson").open() as stream:
        for line in stream:
            record = json.loads(line)
            if record["minute"] == minute:
                commands.setdefault(record["iteration"], {})[record["alias"]] = record["value"]
    with gzip.open(directory / "control-passes.ndjson.gz", "rt") as stream:
        for line in stream:
            record = json.loads(line)
            if record["minute"] != minute:
                continue
            if record["phase"] == "feedback" and record["model_id"] == 70001:
                feedback[record["attempt"]] = record
            if record["phase"] == "commit":
                commits.append(record["model_id"])
    reverse, trace = 0.0, []
    for attempt in range(int(selected["control_iterations"])):
        command = commands[attempt]
        update = next((action[2]["num_result"] for action in feedback[attempt]["actions"]
                       if "reverse_feedback" in action[2]["num_result"]), None)
        if update is not None:
            minimum = update["reverse_feedback"]-reverse+0.5
            reverse = update["reverse_feedback"]
            source = "由反送反馈差量反算"
        elif command["step_decision"] == 1:
            minimum = min(float(selected[f"pcc_{phase}_kw"]) for phase in "abc")
            source = "接受工作点实测记录"
        else:
            raise ValueError("选中分钟含其它纠偏类型，不能冒充反送反馈示例")
        trace.append({"attempt": attempt, "battery_command_kw": command["cmd_battery_kw"],
                      "pv_command_kw": command["cmd_pv_kw"], "minimum_pcc_kw": minimum,
                      "minimum_pcc_source": source, "reverse_feedback_kw": reverse,
                      "decision": command["step_decision"]})
    if commits != [70001, 70002]:
        raise ValueError("提交阶段不是唯一一轮双模型扫描")
    relative = args.results.relative_to(ROOT).as_posix()
    title = f"{minute//60:02d}:{minute%60:02d}"
    lines = ["# 一个物理分钟内的真实 AOE 控制闭环", "",
             f"本例取自 [{relative}/tou__normal/optimized]({relative}/tou__normal/optimized/)，"
             f"选择正常日尝试次数最多的 **{title}**。该分钟执行{len(trace)}次候选潮流，"
             "所有尝试的仿真时钟相同；最后只接受一个工作点并推进一分钟能量。", "",
             "## 1. 先区别计划、指令与物理结果", "",
             f"原始日前储能计划为 **{float(selected['plan_battery_kw']):.6f} kW**，负号表示充电。"
             f"本分钟光伏可用量为 **{float(selected['pv_available_kw']):.6f} kW**。"
             "并网AOE先按原计划提出候选，再根据实际三相PCC反馈决定是否重试；"
             "PCC三相总购电为正，仍不能替代每相不反送的检查。", "",
             "## 2. 每轮怎样收紧", "",
             "| 尝试编号 | 储能指令/kW | 光伏指令/kW | 最低相PCC/kW | 累计反送反馈/kW | 决定 |",
             "|---:|---:|---:|---:|---:|---|"]
    for row in trace:
        lines.append(f"| {row['attempt']} | {row['battery_command_kw']:.6f} | {row['pv_command_kw']:.6f} | "
                     f"{row['minimum_pcc_kw']:.6f} | {row['reverse_feedback_kw']:.6f} | {'接受' if row['decision']==1 else '重试'} |")
    lines += ["", "拒绝轮的最低相功率根据AOE实际局部写入反算：", "",
              "$$", "P_{\\min}=r_{k+1}-r_k+0.5.", "$$", "",
              "这里的 $r$ 是 `reverse_feedback`。反算值不是独立保存的候选全量潮流；"
              "原始试算审计保存命令、事件、反馈动作和局部写入，全部母线电压只对接受工作点落盘。"
              "最后一轮最低相直接读取分钟量测记录。", "",
              "前几轮虽然累计反馈不断收紧，名义共同注入边界仍未成为最终设点的有效约束，"
              "因此命令可能连续不变；累计值足够大后才增加充电并消除实际反送。"
              f"这保留了第二版的反馈算法，也暴露了它的试算效率限制；不能把{len(trace)}次试算写成{len(trace)}分钟，"
              "也不能把这种保守反馈叫作交流最优潮流。", "",
              "## 3. 为什么SOC没有重复积分", "",
              f"本分钟SOC从 **{float(selected['soc_start'])*100:.8f}%** 到 "
              f"**{float(selected['soc_end'])*100:.8f}%**。每轮候选均使用同一个已提交起点，"
              "候选不合格时只保留候选内部的反馈收紧值，不改设备能量。最后通过独立硬验收，"
              "两个模型各进行一次Commit扫描，适配器只提交一次SOC；两次模型扫描不是两次能量积分。", "",
              f"接受后的PCC A/B/C为 **{selected['pcc_a_kw']} / {selected['pcc_b_kw']} / {selected['pcc_c_kw']} kW**。"
              "设备实际状态和功率见 `measurements.csv`、`devices.csv`，每轮动作与阶段见 "
              "`control-passes.ndjson.gz`，外部命令见 `aoe-audit.ndjson`。", "",
              "完整生命周期、两个模型的控制权交接及模型范围见 [迁移技术说明](docs/aoe-driver-migration.md)。"]
    output = ROOT / "docs/control-trace-walkthrough.md"
    output.write_text(rebase_links("\n".join(lines)+"\n", output))
    (directory / "control-trace-example.json").write_text(json.dumps({"minute": minute, "trace": trace,
        "soc_start": float(selected["soc_start"]), "soc_end": float(selected["soc_end"]),
        "commit_model_ids": commits}, ensure_ascii=False, indent=2)+"\n")
    print(f"已生成{title}的{len(trace)}次真实候选审计解读。")


if __name__ == "__main__":
    main()
