"""用原始数据生成教学图；不在绘图时修改轨迹或补造失败工作点。"""

import argparse
import csv
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties

ROOT = Path(__file__).resolve().parents[1]


def read_rows(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def column(rows, name):
    return [float(r[name]) for r in rows]


def decorate(axes):
    for ax in axes:
        ax.axvspan(10, 16, color="#e8edf3", alpha=0.8, zorder=-1)
        ax.grid(alpha=0.22)
        ax.set_xlim(0, 24)
        ax.set_xticks(range(0, 25, 2))


def save(fig, directory, name):
    fig.savefig(directory / f"{name}.svg", bbox_inches="tight")
    fig.savefig(directory / f"{name}.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def timeline(results, figures, name):
    rows = read_rows(results / name / "optimized/measurements.csv")
    baseline = read_rows(results / name / "rule/measurements.csv")
    x = column(rows, "hour")
    fig, axes = plt.subplots(5, 1, figsize=(12, 13), sharex=True, constrained_layout=True)
    fig.suptitle(f"{name}：计划、AOE执行与三相物理结果\n灰色区域为离网，曲线全部来自已接受分钟工作点", fontsize=15)
    axes[0].plot(x, column(rows, "tariff"), color="#6d4bc3", label="购电电价")
    axes[0].set_ylabel("元/kWh")
    axes[0].legend(loc="upper right")
    axes[1].plot(x, column(rows, "pv_available_kw"), color="#afbdcb", label="光伏可用量", lw=1)
    axes[1].plot(x, column(rows, "actual_pv_kw"), color="#e09b24", label="光伏实际")
    axes[1].plot(x, column(rows, "actual_battery_kw"), color="#287fb8", label="储能实际：正放电、负充电", lw=1)
    axes[1].plot(x, column(rows, "plan_battery_kw"), color="#287fb8", label="日前储能计划", ls="--", alpha=0.5)
    axes[1].axhline(0, color="#888", lw=0.7)
    axes[1].set_ylabel("有功 / kW")
    axes[1].legend(loc="upper right", ncol=2)
    axes[2].plot(x, [100*v for v in column(rows, "soc_end")], label="优化+AOE实际", color="#287fb8")
    axes[2].plot(x, [100*v for v in column(baseline, "soc_end")], label="规则+同一安全AOE", color="#d57462", alpha=0.8)
    axes[2].axhline(20, color="#b44", ls=":", label="运行下限")
    axes[2].axhline(60, color="#888", ls="--", label="初始/最低期末SOC")
    axes[2].set_ylabel("SOC / %")
    axes[2].legend(loc="best", ncol=2)
    for phase, color in zip("abc", ["#d35c52", "#43965c", "#377eb8"]):
        axes[3].plot(x, column(rows, f"pcc_{phase}_kw"), label=f"PCC {phase.upper()}相", color=color, lw=0.8)
    axes[3].axhline(0, color="#333", ls="--", lw=0.8)
    axes[3].set_ylabel("逐相购电 / kW")
    axes[3].legend(loc="upper right", ncol=3)
    axes[4].plot(x, column(rows, "min_v_pu"), label="微网带电相最低电压", color="#e09b24")
    axes[4].plot(x, column(rows, "max_v_pu"), label="微网带电相最高电压", color="#287fb8")
    axes[4].axhline(0.95, color="#b44", ls=":", label="0.95 pu参考线，非本案例控制保证")
    axes[4].set_ylabel("电压 / pu")
    axes[4].set_xlabel("仿真时间 / h")
    axes[4].legend(loc="best")
    decorate(axes)
    save(fig, figures, name)


def shedding(results, figures):
    rows = read_rows(results / "island_load_surge/optimized/measurements.csv")
    x = column(rows, "hour")
    fig, axes = plt.subplots(4, 1, figsize=(12, 11), sharex=True, constrained_layout=True)
    fig.suptitle("离网压力场景：按供电能力切除，再按优先级逐组恢复", fontsize=15)
    for field, label, color in [("normal_requested_kw", "普通组需求", "#888"),
                                 ("important_requested_kw", "重要组需求", "#c5864b"),
                                 ("critical_requested_kw", "关键组需求", "#438d68")]:
        axes[0].plot(x, column(rows, field), label=label, color=color)
    axes[0].plot(x, column(rows, "served_load_kw"), label="实际供电总功率", color="#287fb8", lw=1.2)
    axes[0].set_ylabel("负荷 / kW")
    axes[0].legend(loc="upper left", ncol=2)
    axes[1].step(x, [int(r["normal_on"]=="true") for r in rows], label="普通组", color="#888", where="post")
    axes[1].step(x, [int(r["important_on"]=="true")+1.2 for r in rows], label="重要组：图示上移1.2", color="#c5864b", where="post")
    axes[1].set_yticks([0,1,1.2,2.2], ["普通切除","普通投入","重要切除","重要投入"])
    axes[1].legend(loc="best")
    axes[2].plot(x, column(rows,"actual_pv_kw"),label="光伏实际",color="#e09b24")
    axes[2].plot(x, column(rows,"actual_battery_kw"),label="构网储能实际",color="#287fb8")
    axes[2].axhline(0,color="#888",lw=0.8)
    axes[2].set_ylabel("有功 / kW")
    axes[2].legend()
    axes[3].plot(x,column(rows,"critical_served_kw"),label="关键组实际供电",color="#438d68")
    axes[3].plot(x,column(rows,"critical_requested_kw"),label="关键组需求",color="#333",ls="--")
    axes[3].set_ylabel("关键负荷 / kW")
    axes[3].set_xlabel("仿真时间 / h")
    axes[3].legend()
    decorate(axes)
    for ax in axes:
        ax.set_xlim(9.5,16.5)
        ax.set_xticks([10,11,12,13,14,15,16])
    save(fig,figures,"load-shedding")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results",type=Path)
    parser.add_argument("--figures",type=Path,default=ROOT/"figures")
    args=parser.parse_args()
    font=Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
    if font.exists():
        from matplotlib import font_manager
        font_manager.fontManager.addfont(font)
        plt.rcParams["font.family"]=FontProperties(fname=str(font)).get_name()
    plt.rcParams.update({"axes.unicode_minus":False,"font.size":10,"svg.fonttype":"none"})
    figures=args.figures
    figures.mkdir(exist_ok=True)
    validation=json.loads((args.results/"validation.json").read_text())
    comparisons=validation["comparisons"]
    names=[r["scenario"] for r in comparisons]
    fig,axes=plt.subplots(2,1,figsize=(12,9),constrained_layout=True)
    positions=list(range(len(names)))
    for offset,key,label,color in [(-0.18,"optimized_inventory_adjusted_cost_yuan","优化+AOE","#287fb8"),
                                    (0.18,"rule_inventory_adjusted_cost_yuan","规则+同一安全AOE","#d57462")]:
        axes[0].bar([i+offset for i in positions],[r[key] for r in comparisons],width=0.34,label=label,color=color)
    axes[0].set_ylabel("库存价值校正费用 / 元")
    axes[0].legend()
    axes[0].set_xticks(positions,names,rotation=35,ha="right")
    axes[0].set_title("同场景对照：按期末库存价值校正购电费")
    savings=[r["inventory_adjusted_saving_pct"] for r in comparisons]
    axes[1].bar(positions,savings,color=["#438d68" if v>=0 else "#b44" for v in savings])
    axes[1].axhline(0,color="#333",lw=0.8)
    axes[1].set_ylabel("库存校正费用下降 / %")
    axes[1].set_xticks(positions,names,rotation=35,ha="right")
    save(fig,figures,"economic-comparison")
    fig,axes=plt.subplots(3,1,figsize=(12,9),sharex=True,constrained_layout=True)
    for name,label in [("tou__normal","分时电价"),("flat__normal","全天0.65元平价"),("shifted__normal","分时电价循环后移3小时")]:
        scenario=json.loads((args.results/f"_inputs/case/scenarios/{name}.json").read_text())["actual"]
        hour=[v["minute"]/60 for v in scenario]
        axes[0].step(hour,[v["tariff"] for v in scenario],where="post",label=label)
    for name,label in [("tou__normal","正常负荷"),("tou__high","整体1.45倍"),("tou__shifted_unbalanced","峰值移位与三相不平衡")]:
        scenario=json.loads((args.results/f"_inputs/case/scenarios/{name}.json").read_text())["actual"]
        demand=[v["load_factor"]*sum(a*b for a,b in zip([140,80,100],v["phase_factor"])) for v in scenario]
        axes[1].plot(hour,demand,label=label)
    scenario=json.loads((args.results/"_inputs/case/scenarios/tou__normal.json").read_text())["actual"]
    axes[2].plot(hour,[v["pv_available_kw"] for v in scenario],label="来源pvshape×800kW",color="#e09b24")
    axes[2].axhline(160,color="#b44",ls=":",label="原生20%投入门槛")
    for ax in axes:ax.legend(loc="best")
    axes[0].set_ylabel("电价 / 元/kWh")
    axes[1].set_ylabel("微网额定需求 / kW")
    axes[2].set_ylabel("光伏可用 / kW")
    axes[2].set_xlabel("仿真时间 / h")
    axes[0].set_title("三类电价、三类负荷与共同光伏输入：构成九个常规组合")
    decorate(axes)
    save(fig,figures,"input-curves")
    for name in ["tou__normal","flat__normal","grid_forecast_error"]:
        if (args.results/name/"optimized/summary.json").exists():timeline(args.results,figures,name)
    if (args.results/"island_load_surge/optimized/summary.json").exists():shedding(args.results,figures)
    probes=json.loads((ROOT/"experiments/physics-probes.json").read_text())
    case=next(c for c in probes["cases"] if c["input"]["grid_connected"] and c["input"]["pv_kw"]==300)
    p=case["result"]["pcc_kw"]
    fig,ax=plt.subplots(figsize=(7,4),constrained_layout=True)
    ax.bar(["A相","B相","C相"],p,color=["#b44" if v<0 else "#287fb8" for v in p])
    ax.axhline(0,color="#333")
    ax.set_ylabel("PCC购电功率 / kW")
    ax.set_title(f"真实三相潮流反例：合计购电 {sum(p):.2f} kW，A相仍反送")
    save(fig,figures,"phase-counterexample")
    print(f"图表已生成到 {figures}")


if __name__=="__main__":main()
