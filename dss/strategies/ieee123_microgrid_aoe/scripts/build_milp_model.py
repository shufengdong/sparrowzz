"""构造纯日前 MILP 组件；入口委托完整 AOE 控制模型生成器。"""


def economic_model():
    """返回动作表达式、常量初始化决策变量定义和680个参数别名，不读取旧模型。"""
    variables, bounds, constraints, costs, inputs = [], [], [], [], []
    for t in range(96):
        inputs.extend(f"{name}_{t}" for name in ["duration", "connected", "load_a", "load_b", "load_c", "available", "price"])
        for kind in ["c", "d", "g"]:
            for p in range(3):
                name = f"{kind}_{t}_{p}"
                variables.append(f"{name}:0")
                # 变量边界用斜杠分隔字段，因此边界内部不能再出现除法符号。
                upper = "power_limit*0.3333333333333333" if kind != "g" else f"connected_{t}*(load_{'abc'[p]}_{t}+0.5+power_limit*0.3333333333333333)"
                lower = "0" if kind != "g" else f"connected_{t}"
                bounds.append(f"{name}:[3/{lower}/{upper}]")
                costs.append(f"duration_{t}*{'price_'+str(t) if kind == 'g' else '0.01'}*{name}")
        variables.extend([f"pv_{t}:0", f"soc_{t}:0", f"mode_{t}:0"])
        bounds.extend([f"pv_{t}:[3/0/available_{t}]", f"soc_{t}:[3/soc_min/soc_max]", f"mode_{t}:1"])
        costs.append(f"-0.00001*duration_{t}*pv_{t}")
        charge = "+".join(f"c_{t}_{p}" for p in range(3))
        discharge = "+".join(f"d_{t}_{p}" for p in range(3))
        constraints.extend([f"{charge}-power_limit*mode_{t}<=0", f"{discharge}+power_limit*mode_{t}<=power_limit"])
        for p in range(3):
            constraints.append(f"g_{t}_{p}+pv_{t}/3+d_{t}_{p}-c_{t}_{p}==load_{'abc'[p]}_{t}+0.5")
            if p:
                constraints.extend([f"connected_{t}*c_{t}_{p}-connected_{t}*c_{t}_0==0",
                                    f"connected_{t}*d_{t}_{p}-connected_{t}*d_{t}_0==0"])
        previous = "soc_initial" if t == 0 else f"soc_{t-1}"
        constraints.append(f"soc_{t}-duration_{t}*eta_charge/energy_capacity*({charge})+duration_{t}/eta_discharge/energy_capacity*({discharge})=={previous}")
    constraints.append("soc_95>=terminal_target")
    expression = "min(" + "+".join(costs).replace("+-", "-") + ");\n" + ";\n".join(constraints) + ";\n" + ",".join(bounds)
    inputs.extend(["power_limit", "energy_capacity", "eta_charge", "eta_discharge", "soc_min", "soc_max", "soc_initial", "terminal_target"])
    return expression, variables, inputs


def build():
    from build_aoe_control import build as build_control
    build_control()


if __name__ == "__main__":
    build()
