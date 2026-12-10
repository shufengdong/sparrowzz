# IEEE 4 节点 DY 案例设备模型与潮流计算

> 课程：智能配电网络建模与分析
>
> 教材：董树锋、徐成司、郭创新、朱承治《智能配电网络建模与分析》，浙江大学出版社
>
> 对应章节：第 2 章（配电线路模型）、第 4.3 节（三角形-接地星形降压变压器）、第 5.2.1 节（星形接法负荷）、第 6.1.4 节（梯形迭代法，例 6.2）
>
> 仿真案例：`sparrowzz/dss/rssbundle/IEEETestCases/4Bus-DY-Bal/4Bus-DY-Bal.rssbundle`
>
> 原始 DSS：`.../4Bus-DY-Bal.rssbundle/dss/dss/4Bus-DY-Bal.DSS`

## 0. 选型结论

在 `rssbundle/IEEETestCases` 的 IEEE 4 节点案例中，推荐 **`4Bus-DY-Bal`** 作为本课程的主案例。理由如下。

1. **拓扑和参数与教材例 6.2 对应。** 12.47 kV 电源、2000 ft（609.6 m）线路、12.47/4.16 kV、6 MVA、Δ-Yg 变压器、2500 ft（762.0 m）线路、节点 4 的星形负荷，与教材图 6-7 的系统一致。
2. **覆盖教材的模型主线。** 架空线路的 Carson 方程与中性线消去（第 2 章）、Δ-Yg 变压器广义矩阵（第 4.3 节）、星形恒功率负荷（第 5.2.1 节）、辐射状网络的梯形迭代（第 6.1 节）。
3. **数值可核验。** rssbundle 的 `README.md` 和 `numerical_comparison.csv` 记录了该案例与 OpenDSS 的对照结果，原始复电压最大相对误差约 0.0078%，低于 0.03% 门槛。
4. **难度适中。** 4 个节点、1 台变压器、2 段线路、1 个负荷，适合第一次讲三相配电网潮流；不像 `4Bus-YYD` 那样引入三绕组、单相负荷和短路工况，也不像 `4Bus-OYOD-Bal` 那样引入浮置三角侧和 `ppm_antifloat` 的收敛问题。

其他 4 节点案例的定位见下表。

| 案例 | 主要模型 | 适用场景 | 本课程是否推荐 |
|---|---|---|---|
| `4Bus-DY-Bal` | Δ-Yg 变压器、星形负荷 | 第 4.3 节 + 第 6.1 节主案例 | **推荐** |
| `4Bus-YY-Bal` | Yg-Yg 变压器、星形负荷 | 第 4.5 节对比 | 可作为第二次课 |
| `4Bus-GrdYD-Bal` | 接地 Y-Δ 变压器、三角形负荷 | 三角形负荷 + 接地 Y 对比（教材 4.4 为不接地 Y） | 可作为扩展 |
| `4Bus-OYOD-Bal` | 开放星形-开放三角形、三角形负荷 | 第 4.7 节、浮置三角侧专题 | 进阶 |
| `4Bus-YYD` | 69 kV、三绕组 Y-Y-Δ、单相负荷、SLG 故障 | 三绕组和故障分析 | 不适合入门 |

## 1. 案例文件、拓扑与基准

### 1.1 文件位置

```text
sparrowzz/dss/rssbundle/IEEETestCases/4Bus-DY-Bal/
└── 4Bus-DY-Bal.rssbundle/
    ├── dss/dss/4Bus-DY-Bal.DSS     ← OpenDSS 源文件
    ├── inputs/para.parquet         ← 求解参数
    ├── main.rss                    ← bundle 执行计划
    ├── managed.rss
    └── manifest.json
```

DSS 文件开头的说明是：

```text
! IEEE 4-bus test case   D-Y Stepdown Balanced
! Based on script developed by Alan Dunn and Steve Sparling

new circuit.4busDYBal basekV=12.47 phases=3
~ mvasc3=200000 200000
set earthmodel=carson
```

案例是标准 IEEE 4 节点测试馈线的 **平衡化版本**；原始脚本的注释和参数可以在 DSS 文件里直接看到。rssbundle 只是把这个 DSS 入口转换成可移植的执行计划，设备和数值模型仍以 DSS 文件为准。

### 1.2 单线图与节点

```text
sourcebus（12.47 kV，三相）
    │
    │ line1：4 线架空线，2000 ft（609.6 m）
    ▼
   n2
    │
    │ T1：Δ-Yg，12.47/4.16 kV，6000 kVA
    ▼
   n3
    │
    │ line2：4 线架空线，2500 ft（762.0 m）
    ▼
   n4
    │
    └─ load1：三相星形负荷，4.16 kV，5400 kW，0.9（滞后）

```

| 节点 | 电压等级 | 连接设备 |
|---|---|---|
| `sourcebus` | 12.47 kV（线电压） | 三相电压源 |
| `n2` | 12.47 kV | line1 末端、T1 高压侧 |
| `n3` | 4.16 kV | T1 低压侧、line2 首端 |
| `n4` | 4.16 kV | line2 末端、load1 |

### 1.3 参数总表

| 设备 | DSS 参数 | 数值 |
|---|---|---|
| 电源 | `basekV` / `phases` | 12.47 kV / 3 |
| 电源 | `mvasc3` | 200000 MVA（三相对称短路容量） |
| 系统 | `DefaultBaseFrequency` | 60 Hz |
| 系统 | `earthmodel` | Carson |
| 线路 | `geometry=4wire` | 4 导体、3 相、`reduce=yes` |
| line1 | `length` | 2000 ft = 609.6 m |
| line2 | `length` | 2500 ft = 762.0 m |
| 变压器 | 额定容量 / 电压 | 6000 kVA / 12.47-4.16 kV |
| 变压器 | 接法 | 高压侧 Δ，低压侧 Yg（接地星形） |
| 变压器 | `xhl` / `%r` | 6% / 每绕组 0.5% |
| 负荷 | `kV` / `kW` / `pf` | 4.16 kV / 5400 kW / 0.9（滞后） |
| 负荷 | 接法 / 模型 | `conn=wye` / `model=1`（恒功率） |
| 负荷 | `vminpu` | 0.75 |
| 电压基准 | `voltagebases` | 12.47, 4.16 kV |

### 1.4 与教材例 6.2 的对应和差异

| 项目 | 教材例 6.2（图 6-7） | `4Bus-DY-Bal` | 教学提示 |
|---|---|---|---|
| 电源 | 无穷大母线，12.47 kV | 12.47 kV，`mvasc3=200000` | 案例用很大的短路容量近似无穷大 |
| line1 | 三线三角形线路，609.6 m | 4 线几何（中性线消去），2000 ft | 矩阵不同，见 3.4 节 |
| line2 | 四线星形线路，762.0 m | 4 线几何，2500 ft | 与教材的 `[ZeqLabc]` 对应 |
| 变压器 | 3×2000 kVA，12.47/2.4 kV，Δ-Yg，1.0+j6.0% | 6000 kVA，12.47/4.16 kV，Δ-Yg，xhl=6%，%r=0.5/绕组 | 等值阻抗相同；2.4 kV 是 4.16 kV 的相电压 |
| 负荷 | 750/1000/1250 kVA 不平衡星形，pf 0.85/0.90/0.95 | 5400 kW 平衡星形，pf 0.9 | 案例负荷约为教材的 2 倍，且三相对称 |
| 第 6.2 节图 6-9 | 示意采用 Δ-Δ 接法 | 本案例为 Δ-Yg | 若讲 6.2 节回路电流法，要单独说明接法差异 |

**重要结论：不能把教材例 6.2 的最终电压直接当成案例结果。** 两者拓扑、线路长度和变压器相同，但负荷水平与 line1 的线路模型不同；教材的数值轨迹适合讲算法，案例的数值应通过 DSS 或 rssbundle 实际运行得到。

## 2. 电源模型

DSS 中电源由 `new circuit` 建立：

```text
new circuit.4busDYBal basekV=12.47 phases=3
~ mvasc3=200000 200000
```

### 2.1 理想电压源与短路容量

`circuit` 是正序戴维南等效电源：

- 额定线电压 12.47 kV，三相；
- 短路容量设为 200000 MVA（`mvasc3=200000 200000`），用来近似无穷大母线；
- OpenDSS 的 `Circuit` 可分别给出三相/单相短路容量，本案例把两者都设得很大；具体属性解析以 OpenDSS 版本为准；
- 电源内阻抗由短路容量换算：

$$
Z_s = \frac{V_{\text{base}}^2}{S_{\text{sc}}}
$$

若取 `Sbase = 6 MVA`，则电源的标幺阻抗为：

$$
z_s = \frac{S_{\text{base}}}{S_{\text{sc}}} = \frac{6}{200000} = 3\times 10^{-5}\,\text{pu}
$$

这已经非常接近“无穷大母线”，但仍不是严格的理想电压源。教材例 6.2 直接令电源电压为给定的 12.47 kV；案例通过很大的 `mvasc3` 逼近这一假设。

### 2.2 相电压与初值

线电压 12.47 kV 对应的线对中性点电压为：

$$
V_{\text{LN}} = \frac{12.47}{\sqrt{3}} = 7.1996\,\text{kV}
$$

取 A 相为参考，则三相电压为：

$$
\lbrack V_{\text{LN},s}\rbrack =
\begin{bmatrix}
7199.6\angle 0^\circ\\
7199.6\angle -120^\circ\\
7199.6\angle 120^\circ
\end{bmatrix}\,\text{V}
$$

在平衡潮流中，电源节点是松弛节点（slack bus）：电压幅值和相角给定，注入功率由潮流结果决定。

## 3. 线路模型

### 3.1 导线与几何

DSS 中先定义导线，再定义 4 导体几何：

```text
new wiredata.conductor Runits=mi Rac=0.306 GMRunits=ft GMRac=0.0244
  Radunits=in Diam=0.721 normamps=530
new wiredata.neutral   Runits=mi Rac=0.592 GMRunits=ft GMRac=0.00814
  Radunits=in Diam=0.563 normamps=340

new linegeometry.4wire nconds=4 nphases=3 reduce=yes
~ cond=1 wire=conductor units=ft x=-4   h=28
~ cond=2 wire=conductor units=ft x=-1.5 h=28
~ cond=3 wire=conductor units=ft x=3    h=28
~ cond=4 wire=neutral   units=ft x=0    h=24
```

| 导体 | 类型 | $x$ (ft) | $h$ (ft) | $R$ (Ω/mi) | GMR (ft) | 直径 (in) |
|---|---|---:|---:|---:|---:|---:|
| A 相 | 336,400 26/7 ACSR | -4 | 28 | 0.306 | 0.0244 | 0.721 |
| B 相 | 336,400 26/7 ACSR | -1.5 | 28 | 0.306 | 0.0244 | 0.721 |
| C 相 | 336,400 26/7 ACSR | 3 | 28 | 0.306 | 0.0244 | 0.721 |
| 中性线 | 4/0 6/1 ACSR | 0 | 24 | 0.592 | 0.00814 | 0.563 |

`nconds=4` 表示 4 根导体，`nphases=3` 表示其中 3 根是相导体，`reduce=yes` 表示构造线路模型时消去中性线。几何不对称（A、B、C 的间距不同）是后面三相电压不完全对称的根本原因。

### 3.2 Carson 原始阻抗矩阵

对 4 根导体，先建立 $4\times 4$ 的原始串联阻抗矩阵。60 Hz、英制单位下，改进 Carson 公式可写成：

$$
z_{ii} = r_i + 0.09530 + j0.12134\ln\frac{D_e}{GMR_i}\quad(\Omega/\text{mi})
$$

$$
z_{ij} = 0.09530 + j0.12134\ln\frac{D_e}{D_{ij}}\quad(\Omega/\text{mi})
$$

其中：

- $r_i$ 为导线电阻，Ω/mi；
- $GMR_i$ 为导体的几何平均半径，ft；
- $D_{ij}$ 为导体 $i$ 与 $j$ 之间的几何距离，ft；
- $D_e$ 为大地返回等效深度：

$$
D_e = 2160\sqrt{\frac{\rho}{f}}\quad(\text{ft})
$$

取大地电阻率 $\rho=100\,\Omega\cdot\text{m}$、 $f=60\,\text{Hz}$，得到 $D_e\approx 2790\,\text{ft}$。

原始矩阵形式为：

$$
\lbrack Z_{\text{prim}}\rbrack =
\begin{bmatrix}
z_{aa} & z_{ab} & z_{ac} & z_{an}\\
z_{ba} & z_{bb} & z_{bc} & z_{bn}\\
z_{ca} & z_{cb} & z_{cc} & z_{cn}\\
z_{na} & z_{nb} & z_{nc} & z_{nn}
\end{bmatrix}
$$

教材第 2 章使用 50 Hz、米制公式；本案例是 60 Hz、英制。两者只是单位与频率常数不同，物理意义完全一致。米制、50 Hz 的详细推导见 [`线路模型-从分布参数到集中参数.md`](线路模型-从分布参数到集中参数.md)。

### 3.3 Kron 中性线消去

把导体分成“相导体 p”和“中性导体 n”两组，原始矩阵写成分块形式：

$$
\lbrack Z_{\text{prim}}\rbrack =
\begin{bmatrix}
\lbrack Z_{pp}\rbrack & \lbrack Z_{pn}\rbrack\\
\lbrack Z_{np}\rbrack & \lbrack Z_{nn}\rbrack
\end{bmatrix}
$$

中性线在两端接地（或被消去）时，Kron 还原给出 $3\times 3$ 相阻抗矩阵：

$$
\lbrack Z_{abc}\rbrack = \lbrack Z_{pp}\rbrack - \lbrack Z_{pn}\rbrack\lbrack Z_{nn}\rbrack^{-1}\lbrack Z_{np}\rbrack
$$

这就是教材第 2 章的克朗还原法。对于三线三角形线路，没有中性线，直接使用 $3\times 3$ 原始矩阵，不需要 Kron 还原。

### 3.4 相阻抗矩阵：教材结果与案例对应

教材例 6.2 给出了两段线路的相阻抗矩阵。

**line1：三线三角形线路，609.6 m（2000 ft）**

$$
\lbrack Z_{\text{eqSABC}}\rbrack =
\begin{bmatrix}
0.1414+j0.5353 & 0.0361+j0.3225 & 0.0361+j0.2752\\
0.0361+j0.3225 & 0.1414+j0.5353 & 0.0361+j0.2955\\
0.0361+j0.2752 & 0.0361+j0.2955 & 0.1414+j0.5353
\end{bmatrix}\,\Omega
$$

**line2：四线星形线路，762.0 m（2500 ft）**

$$
\lbrack Z_{\text{eqLabc}}\rbrack =
\begin{bmatrix}
0.1907+j0.5035 & 0.0607+j0.2302 & 0.0598+j0.1751\\
0.0607+j0.2302 & 0.1939+j0.4885 & 0.0614+j0.1931\\
0.0598+j0.1751 & 0.0614+j0.1931 & 0.1921+j0.4970
\end{bmatrix}\,\Omega
$$

**案例中的对应关系：**

- `line2` 使用 `geometry=4wire`，长度 2500 ft，与教材的四线矩阵 $\lbrack Z_{\text{eqLabc}}\rbrack$ 对应；
- `line1` 在 DSS 中也使用同一个 `4wire` 几何，长度 2000 ft，中性线被消去。因此，按同一单位长度矩阵线性缩放，案例 line1 的相阻抗矩阵为：

$$
\lbrack Z_{\text{line1}}^{\text{case}}\rbrack = \frac{2000}{2500}\lbrack Z_{\text{eqLabc}}\rbrack
= 0.8\lbrack Z_{\text{eqLabc}}\rbrack
$$

- 教材例 6.2 的 line1 是三线三角形线路，使用 $\lbrack Z_{\text{eqSABC}}\rbrack$，没有中性线。它和案例的 $0.8\lbrack Z_{\text{eqLabc}}\rbrack$ 不同：中性线的返回路径会改变自阻抗和互阻抗，尤其是自电抗。

这是本案例最重要的教学差异之一：

> 同一段 2000 ft 线路，按“三线三角形”建模和按“四线带中性线、Kron 消去”建模，得到的 $3\times 3$ 相阻抗矩阵不一样。案例的 DSS 写法是四线几何；教材的数值例采用三线矩阵。课堂上应先明确“线路是按几根导体建模的”。

计算 0.8 倍后的案例 line1 矩阵为：

$$
\lbrack Z_{\text{line1}}^{\text{case}}\rbrack =
\begin{bmatrix}
0.1526+j0.4028 & 0.0486+j0.1842 & 0.0478+j0.1401\\
0.0486+j0.1842 & 0.1551+j0.3908 & 0.0491+j0.1545\\
0.0478+j0.1401 & 0.0491+j0.1545 & 0.1537+j0.3976
\end{bmatrix}\,\Omega
$$

### 3.5 并联导纳

完整线路模型还包括并联导纳。先由电位系数矩阵 $\lbrack P\rbrack$ 求电容矩阵：

$$
\lbrack C\rbrack = \lbrack P\rbrack^{-1},\qquad \lbrack Y\rbrack = j\omega\lbrack C\rbrack
$$

再按 Kron 还原消去中性线。教材例 6.2 指出线路较短，并联导纳可以忽略，因此手算时取 $\lbrack c\rbrack=\lbrack0\rbrack$；OpenDSS 的 `linegeometry` 会根据几何自动计算线路电容，所以 DSS 结果中包含很小的充电功率。若要与 DSS 逐位对齐，应保留并联导纳；若只讲清楚串联模型和潮流迭代，按教材忽略即可。

### 3.6 标幺化

取 $S_{\text{base}}=6\,\text{MVA}$（变压器额定容量），两侧电压基准分别为 12.47 kV 和 4.16 kV：

$$
Z_{\text{base,high}} = \frac{12.47^2}{6}=25.917\,\Omega,\qquad
Z_{\text{base,low}} = \frac{4.16^2}{6}=2.884\,\Omega
$$

主要标幺值如下：

| 元件 | 有名值 | 标幺值（6 MVA 基准） |
|---|---|---|
| 电源 | $Z_s\approx 0$ | $z_s=3\times10^{-5}$ |
| 变压器 | $0.0288+j0.1728\,\Omega$（低压侧） | $0.01+j0.06$ |
| line2（自阻抗） | $0.1907+j0.5035\,\Omega$ | $0.0661+j0.1746$ |
| line1（自阻抗，4 线） | $0.1526+j0.4028\,\Omega$ | $0.0059+j0.0155$ |
| 负荷 | $6\,\text{MVA}$ | $1.0$ |

注意：line1 的标幺值看起来比 line2 小很多，是因为它处在 12.47 kV 电压等级， $Z_{\text{base}}$ 更大；这并不表示 line1 的物理阻抗小。比较有名值时更直观。

## 4. 变压器模型：Δ-Yg

### 4.1 铭牌与连接

DSS 中变压器定义为：

```text
new transformer.t1 xhl=6
~ wdg=1 bus=n2 conn=delta kV=12.47 kVA=6000 %r=0.5
~ wdg=2 bus=n3 conn=wye   kV=4.16  kVA=6000 %r=0.5
```

| 项目 | 数值 |
|---|---|
| 额定容量 | 6000 kVA |
| 高压侧 | Δ，12.47 kV |
| 低压侧 | Yg（接地星形），4.16 kV |
| 漏抗 `xhl` | 6% |
| 每绕组电阻 `%r` | 0.5%（两个绕组合计 1%） |
| 空载损耗 / 励磁电流 | 未设置，按 0 处理 |

高压侧三角形没有中性点；低压侧星形中性点接地。这个接法在教材第 4.3 节称为“三角形-接地星形降压接法”。

> 接地说明：OpenDSS 的 `conn=wye` 在只写三相 bus（如 `bus=n3`）时，会把中性点默认接到节点 0（电压参考地），因此 `wdg=2 bus=n3 conn=wye` 就是接地的 Yg。若要让中性点浮空，需要把中性点接到一个未接地的节点（例如 `n3.1.2.3.4`）。`4Bus-GrdYD-Bal` 显式写 `n2.1.2.3.0` 是为了强调接地，和默认效果一致。

### 4.2 漏阻抗

以低压侧（4.16 kV、6 MVA）为基准：

$$
Z_{\text{base,low}} = \frac{2.4^2\times 1000}{2000}=2.88\,\Omega
$$

（这里按教材的单相 2000 kVA、2.4 kV 相电压计算，与三相 6000 kVA 的每相等值一致。）

$$
Z_t = (0.01+j0.06)\times 2.88 = 0.0288+j0.1728\,\Omega
$$

这与教材例 6.2 的 $Z_t$ 一致。OpenDSS 中 `%r=0.5` 是每个绕组的电阻百分数，两个绕组之和为 1%；`xhl=6` 是总漏抗 6%。因此：

$$
\lbrack Z_{tabc}\rbrack =
\begin{bmatrix}
Z_t & 0 & 0\\
0 & Z_t & 0\\
0 & 0 & Z_t
\end{bmatrix}
$$

案例没有设置励磁支路， $\lbrack Z_{tabc}\rbrack$ 就是串联漏阻抗矩阵。

### 4.3 电压广义矩阵

设高压侧线电压为 $\lbrack V_{LLABC}\rbrack$，其等效线对中性点电压为 $\lbrack V_{LNABC}\rbrack$；低压侧线对地电压为 $\lbrack V_{LGabc}\rbrack$，低压侧线电流为 $\lbrack I_{abc}\rbrack$。教材第 4.3 节给出：

$$
\lbrack V_{LNABC}\rbrack = \lbrack a_t\rbrack\lbrack V_{LGabc}\rbrack + \lbrack b_t\rbrack\lbrack I_{abc}\rbrack
$$

$$
\lbrack V_{LGabc}\rbrack = \lbrack A_t\rbrack\lbrack V_{LNABC}\rbrack - \lbrack B_t\rbrack\lbrack I_{abc}\rbrack
$$

其中匝数比：

$$
n_t = \frac{V_{LL,\text{high}}}{V_{LN,\text{low}}}
= \frac{12.47}{2.4}=5.1958
$$

> 说明：OpenDSS 直接按 $4.16/\sqrt{3}=2.4018\,\text{kV}$ 计算时， $n_t=5.1919$；教材把 $4.16/\sqrt{3}$ 取整为 2.4，得到 5.1958。两者相差约 0.07%，只影响数值，不改变矩阵结构。下文沿用教材的 5.1958，以便与例 6.2 的数值矩阵对照。

$$
\lbrack a_t\rbrack = -\frac{n_t}{3}
\begin{bmatrix}
0 & 2 & 1\\
1 & 0 & 2\\
2 & 1 & 0
\end{bmatrix}
$$

$$
\lbrack b_t\rbrack = \lbrack a_t\rbrack\lbrack Z_{tabc}\rbrack
$$

$$
\lbrack A_t\rbrack = \frac{1}{n_t}
\begin{bmatrix}
1 & 0 & -1\\
-1 & 1 & 0\\
0 & -1 & 1
\end{bmatrix}
$$

$$
\lbrack B_t\rbrack = \lbrack Z_{tabc}\rbrack
$$

代入 $n_t=5.1958$、 $Z_t=0.0288+j0.1728\,\Omega$，得到教材例 6.2 使用的数值矩阵：

$$
\lbrack a_t\rbrack =
\begin{bmatrix}
0 & -3.4639 & -1.7319\\
-1.7319 & 0 & -3.4639\\
-3.4639 & -1.7319 & 0
\end{bmatrix}
$$

$$
\lbrack b_t\rbrack =
\begin{bmatrix}
0 & -0.0998-j0.5986 & -0.0499-j0.2993\\
-0.0499-j0.2993 & 0 & -0.0998-j0.5986\\
-0.0998-j0.5986 & -0.0499-j0.2993 & 0
\end{bmatrix}\,\Omega
$$

$$
\lbrack A_t\rbrack =
\begin{bmatrix}
0.1925 & 0 & -0.1925\\
-0.1925 & 0.1925 & 0\\
0 & -0.1925 & 0.1925
\end{bmatrix}
$$

$$
\lbrack B_t\rbrack =
\begin{bmatrix}
0.0288+j0.1728 & 0 & 0\\
0 & 0.0288+j0.1728 & 0\\
0 & 0 & 0.0288+j0.1728
\end{bmatrix}\,\Omega
$$

### 4.4 电流广义矩阵

电流关系为：

$$
\lbrack I_{ABC}\rbrack = \lbrack c_t\rbrack\lbrack V_{LGabc}\rbrack + \lbrack d_t\rbrack\lbrack I_{abc}\rbrack
$$

对于本接法：

$$
\lbrack c_t\rbrack = \lbrack0\rbrack
$$

$$
\lbrack d_t\rbrack = \frac{1}{n_t}
\begin{bmatrix}
1 & -1 & 0\\
0 & 1 & -1\\
-1 & 0 & 1
\end{bmatrix}
=
\begin{bmatrix}
0.1925 & -0.1925 & 0\\
0 & 0.1925 & -0.1925\\
-0.1925 & 0 & 0.1925
\end{bmatrix}
$$

因此：

$$
\lbrack I_{ABC}\rbrack = \lbrack d_t\rbrack\lbrack I_{abc}\rbrack
$$

### 4.5 30° 相移与零序路径

教材第 4.3 节采用“30° 降压接法”：正序电流从 H1 端子进入、从 X1 端子流出时相位滞后 30°。在电压侧，低压侧正序电压相对高压侧滞后 30°。教材例 6.2 把节点 4 的初始电压设为：

$$
\lbrack V_4^{(0)}\rbrack =
\begin{bmatrix}
2400\angle -30^\circ\\
2400\angle -150^\circ\\
2400\angle 90^\circ
\end{bmatrix}\,\text{V}
$$

而不是 $0^\circ/-120^\circ/120^\circ$，正是为了预先计入这 30° 相移。若初值忽略相移，第一次回代会产生很大的相位误差，迭代次数明显增加。

> 相移方向取决于变压器极性。教材采用“进入 H1、离开 X1 的正序电流滞后 30°”的约定；OpenDSS 未在 DSS 中显式设置极性时，应以实际运行得到的电压相角为准。若课堂要求与教材的 $-30^\circ$ 初值严格一致，先核对 DSS 的相角，再决定是否调整初值或接法。

零序方面：

- 高压侧 Δ 绕组没有中性点，零序电流不能在高压侧流通；
- 低压侧 Yg 中性点接地，为零序电流提供通路；
- 平衡工况下零序分量为零，但在不平衡负荷、单相负荷或接地故障分析中，这个接地路径非常重要。

### 4.6 与教材第 6.2 节图 6-9 的 Δ-Δ 差异

教材第 6.2.1 节用 IEEE 4 节点网络画回路电流法的拓扑图，图中变压器示意为 **三角形-三角形** 接法；而例 6.2 和本案例的变压器是 **Δ-Yg**。两者不是同一个连接矩阵：

- Δ-Yg 使用本节第 4.3/4.4 节的 $\lbrack a_t\rbrack$、 $\lbrack b_t\rbrack$、 $\lbrack d_t\rbrack$、 $\lbrack A_t\rbrack$、 $\lbrack B_t\rbrack$；
- Δ-Δ 使用教材第 4.6 节的广义矩阵，相移和零序路径不同。

如果课程要严格按图 6-9 讲回路电流法，需要单独给出 Δ-Δ 的矩阵；rssbundle 中没有 Δ-Δ 的 4 节点案例。建议课堂明确说明“图 6-9 的接法用于拓扑示意，例 6.2 的数值计算采用 Δ-Yg”，避免学生把两张图的矩阵混用。

## 5. 负荷模型

### 5.1 铭牌与复功率

DSS 中负荷为：

```text
new load.load1 phases=3 bus1=n4 conn=wye kV=4.16 kW=5400 pf=0.9 model=1
~ vminpu=0.75
```

| 项目 | 数值 |
|---|---|
| 额定线电压 | 4.16 kV |
| 接法 | 星形（wye） |
| 有功功率 | 5400 kW |
| 功率因数 | 0.9（滞后） |
| 视在功率 | $5400/0.9=6000$ kVA |
| 无功功率 | $5400\tan(\arccos 0.9)=2615.3$ kvar |
| 负荷模型 | `model=1`，恒功率 |
| 低压切换阈值 | `vminpu=0.75` |

每相负荷：

$$
S_\phi = \frac{6000}{3}=2000\,\text{kVA}
= 1800+j871.8\,\text{kVA}
$$

额定相电压为 $4.16/\sqrt{3}=2.4018$ kV，额定相电流为：

$$
|I_\phi| = \frac{2000}{2.4018}=832.7\,\text{A}
$$

功率因数角 $\theta=\arccos 0.9=25.84^\circ$，电流相角相对相电压为 $-25.84^\circ$。

### 5.2 星形恒功率负荷

教材第 5.2.1 节给出星形恒功率负荷的线电流：

$$
I_{La} = \left(\frac{S_a}{V_{an}}\right)^*,\qquad
I_{Lb} = \left(\frac{S_b}{V_{bn}}\right)^*,\qquad
I_{Lc} = \left(\frac{S_c}{V_{cn}}\right)^*
$$

其中 $S_a,S_b,S_c$ 为每相复功率， $V_{an},V_{bn},V_{cn}$ 为线对中性点电压。潮流迭代过程中，电压每次变化，负荷电流都按上式重新计算；这正是梯形迭代需要反复前推、回代的原因。

对于本案例的平衡负荷：

$$
I_4 = \left(\frac{1.8\times10^6+j0.8718\times10^6}{V_4}\right)^*
$$

其中 $V_4$ 为每相线对中性点电压。

### 5.3 vminpu 与模型切换

OpenDSS 的 `model=1` 是恒功率模型。`vminpu=0.75` 表示：

- 当电压不低于 0.75 pu 时，负荷保持恒功率；
- 当电压低于 0.75 pu 时，为避免病态，OpenDSS 将该负荷切换为恒阻抗（线性）模型。

DSS 注释说“P、Q 在约 0.79 pu 以上保持恒定；默认值是 0.95，低于该值就切换到线性模型”。案例把阈值降到 0.75，是为了覆盖标准测试案例中较低的节点 4 电压。

### 5.4 与教材例 6.2 不平衡负荷的差异

教材例 6.2 的负荷是三相不平衡的星形负荷：

$$
\lbrack S_4\rbrack =
\begin{bmatrix}
750\angle 31.79^\circ\\
1000\angle 25.84^\circ\\
1250\angle 18.19^\circ
\end{bmatrix}\,\text{kVA}
$$

对应有功/无功（kW/kvar）约为：

| 相 | kVA | pf | kW | kvar |
|---|---:|---:|---:|---:|
| A | 750 | 0.85 | 637.5 | 395.3 |
| B | 1000 | 0.90 | 900.0 | 435.9 |
| C | 1250 | 0.95 | 1187.5 | 390.3 |
| 合计 | 3000 | — | 2725.0 | 1221.5 |

而案例是 **三相平衡、总容量 6000 kVA** 的负荷。两者相差约一倍，且不平衡程度不同。课堂上可以先用教材的 3000 kVA 不平衡数据讲清楚“每相电流独立计算、三相电压不对称”，再用案例的 6000 kVA 平衡数据运行 DSS，观察：

- 负荷加重后节点 4 电压明显降低；
- 即使负荷平衡，线路几何不对称仍会造成三相电压不完全对称；
- `vminpu=0.75` 是否被触发。

## 6. 潮流计算：梯形迭代法

本节按教材第 6.1 节和例 6.2 的顺序，说明如何把上面的设备模型组装成潮流计算。案例和教材例 6.2 都使用同一套串联元件广义矩阵，只是 line1 的矩阵和负荷数据不同。

### 6.1 串联元件的统一二端口形式

教材把线路、变压器和电压调节器统一写成：

$$
\lbrack V_m\rbrack = \lbrack a\rbrack\lbrack V_n\rbrack + \lbrack b\rbrack\lbrack I_n\rbrack
$$

$$
\lbrack I_m\rbrack = \lbrack c\rbrack\lbrack V_n\rbrack + \lbrack d\rbrack\lbrack I_n\rbrack
$$

其中 $m$ 为上游节点， $n$ 为下游节点。对本案例：

| 元件 | $\lbrack a\rbrack$ | $\lbrack b\rbrack$ | $\lbrack c\rbrack$ | $\lbrack d\rbrack$ |
|---|---|---|---|---|
| 线路 | $\lbrack U\rbrack$ | $\lbrack Z\rbrack$ | $\lbrack0\rbrack$ | $\lbrack U\rbrack$ |
| Δ-Yg 变压器 | $\lbrack a_t\rbrack$ | $\lbrack b_t\rbrack$ | $\lbrack0\rbrack$ | $\lbrack d_t\rbrack$ |

前推时使用逆关系：

$$
\lbrack V_n\rbrack = \lbrack A\rbrack\lbrack V_m\rbrack - \lbrack B\rbrack\lbrack I_n\rbrack
$$

其中线路 $\lbrack A\rbrack=\lbrack U\rbrack$、 $\lbrack B\rbrack=\lbrack Z\rbrack$；变压器 $\lbrack A\rbrack=\lbrack A_t\rbrack$、 $\lbrack B\rbrack=\lbrack B_t\rbrack$。

### 6.2 回代过程

从末端节点 4 开始，先假设节点 4 的三相电压。教材例 6.2 取：

$$
\lbrack V_4^{(0)}\rbrack =
\begin{bmatrix}
2400\angle -30^\circ\\
2400\angle -150^\circ\\
2400\angle 90^\circ
\end{bmatrix}\,\text{V}
$$

（案例的额定相电压为 2.4018 kV，可把 2400 换成 2401.8 V。）

**第 1 步：负荷电流**

$$
\lbrack I_4\rbrack = \left(\frac{\lbrack S_4\rbrack}{\lbrack V_4\rbrack}\right)^*
$$

其中除法为逐相相除， $\lbrack S_4\rbrack$ 为每相复功率。

**第 2 步：line2**

$$
\lbrack V_3\rbrack = \lbrack a_2\rbrack\lbrack V_4\rbrack + \lbrack b_2\rbrack\lbrack I_4\rbrack = \lbrack V_4\rbrack + \lbrack Z_{\text{line2}}\rbrack\lbrack I_4\rbrack
$$

$$
\lbrack I_3\rbrack = \lbrack c_2\rbrack\lbrack V_4\rbrack + \lbrack d_2\rbrack\lbrack I_4\rbrack = \lbrack I_4\rbrack
$$

**第 3 步：变压器**

$$
\lbrack V_2\rbrack = \lbrack a_t\rbrack\lbrack V_3\rbrack + \lbrack b_t\rbrack\lbrack I_3\rbrack
$$

$$
\lbrack I_2\rbrack = \lbrack c_t\rbrack\lbrack V_3\rbrack + \lbrack d_t\rbrack\lbrack I_3\rbrack = \lbrack d_t\rbrack\lbrack I_3\rbrack
$$

**第 4 步：line1**

$$
\lbrack V_1\rbrack = \lbrack a_1\rbrack\lbrack V_2\rbrack + \lbrack b_1\rbrack\lbrack I_2\rbrack = \lbrack V_2\rbrack + \lbrack Z_{\text{line1}}\rbrack\lbrack I_2\rbrack
$$

$$
\lbrack I_1\rbrack = \lbrack I_2\rbrack
$$

此时 $\lbrack V_1\rbrack$ 是回代计算出的电源侧电压。把它与给定电源电压 $\lbrack V_s\rbrack$ 比较，若误差大于允许值，进入前推过程。

### 6.3 前推过程

前推从电源开始，使用给定的 $\lbrack V_s\rbrack$ 和回代得到的电流：

$$
\lbrack V_2\rbrack = \lbrack A_1\rbrack\lbrack V_s\rbrack - \lbrack B_1\rbrack\lbrack I_2\rbrack = \lbrack V_s\rbrack - \lbrack Z_{\text{line1}}\rbrack\lbrack I_2\rbrack
$$

$$
\lbrack V_3\rbrack = \lbrack A_t\rbrack\lbrack V_2\rbrack - \lbrack B_t\rbrack\lbrack I_3\rbrack
$$

$$
\lbrack V_4\rbrack = \lbrack A_2\rbrack\lbrack V_3\rbrack - \lbrack B_2\rbrack\lbrack I_4\rbrack = \lbrack V_3\rbrack - \lbrack Z_{\text{line2}}\rbrack\lbrack I_4\rbrack
$$

前推结束后，得到新的节点 4 电压。用新的 $\lbrack V_4\rbrack$ 重新计算负荷电流，进入下一次回代。

### 6.4 收敛判据与相移处理

教材的收敛判据是电源处计算电压与给定电压的误差：

$$
\text{Error} = \max_i \frac{|V_{1,i} - V_{s,i}|}{V_{\text{base}}}
< 0.001\,\text{pu}
$$

> 教材用线电压比较（除以 12.47 kV）；若用相电压比较，分子和分母同时换成相电压，标幺误差不变。

几个关键点：

1. **初始电压要计入 30° 相移。** Δ-Yg 变压器低压侧正序电压滞后高压侧 30°，所以 $\lbrack V_4^{(0)}\rbrack$ 取 $-30^\circ/-150^\circ/90^\circ$。
2. **变压器矩阵要在回代和前推中成对使用。** 回代用 $\lbrack a_t\rbrack,\lbrack b_t\rbrack,\lbrack d_t\rbrack$；前推用 $\lbrack A_t\rbrack,\lbrack B_t\rbrack$。不要混用。
3. **负荷电流每轮都要重算。** 恒功率负荷的电流依赖当前电压，不能沿用上一轮电流。
4. **线路并联导纳。** 教材例 6.2 忽略；若使用 DSS 的几何线路模型，充电电流很小，但严格对齐时应保留。

### 6.5 教材例 6.2 的数值轨迹

教材例 6.2 用 3000 kVA 不平衡负荷，第一次回代得到：

| 量 | A 相 | B 相 | C 相 |
|---|---:|---:|---:|
| $I_4$ (A) | $312.5\angle -61.8^\circ$ | $416.7\angle -175.8^\circ$ | $520.8\angle 71.8^\circ$ |
| $V_3$ (V) | $2470.9\angle -29.5^\circ$ | $2534.4\angle -148.4^\circ$ | $2509.5\angle 94.1^\circ$ |
| $V_2$ (V) | $7956.4\angle 3.3^\circ$ | $7344.5\angle -113.4^\circ$ | $7643.0\angle 120.5^\circ$ |
| $I_2$ (A) | $118.2\angle -23.5^\circ$ | $150.3\angle -137.8^\circ$ | $148.3\angle 88.9^\circ$ |
| $V_1$ (V) | $7985.9\angle 3.4^\circ$ | $7370.6\angle -113.2^\circ$ | $7673.6\angle 120.7^\circ$ |

第一次回代的电源线电压误差约为：

$$
\lbrack0.0809,\,0.1086,\,0.0876\rbrack\,\text{pu}
$$

明显大于 0.001 pu，因此进入前推。第一次前推后节点 4 电压变为：

$$
\lbrack V_4^{(1)}\rbrack =
\begin{bmatrix}
2283.7\angle -31.7^\circ\\
2221.4\angle -153.6^\circ\\
2261.1\angle 83.2^\circ
\end{bmatrix}\,\text{V}
$$

重复回代/前推，教材给出 4 次迭代后收敛到约 0.0003 pu，最终节点 4 电压为：

$$
\lbrack V_4^{\text{final}}\rbrack =
\begin{bmatrix}
2278.7\angle -31.8^\circ\\
2199.8\angle -153.5^\circ\\
2211.2\angle 83.1^\circ
\end{bmatrix}\,\text{V}
$$

折算到 120 V 基准：

$$
\lbrack V_{4,120}^{\text{final}}\rbrack =
\begin{bmatrix}
113.9\angle -31.8^\circ\\
110.0\angle -153.5^\circ\\
110.6\angle 83.1^\circ
\end{bmatrix}\,\text{V}
$$

教材随后通过变电站调压器把节点 4 电压抬到 120 V 附近；调压器不是本案例的设备，本讲义不展开。

### 6.6 案例平衡化后的计算建议

案例的负荷是 5400 kW、0.9 的平衡负荷，line1 是四线几何。课堂上建议：

1. 先用教材例 6.2 的 3000 kVA 不平衡数据和 $\lbrack Z_{\text{eqSABC}}\rbrack$ 讲清楚回代/前推的每一步；
2. 再把负荷换成案例的 5400 kW、0.9，把 line1 换成 $0.8\lbrack Z_{\text{eqLabc}}\rbrack$，重新运行同一套算法；
3. 用 DSS 或 rssbundle 运行案例，核对节点 4 电压、线路电流和变压器功率；
4. 讨论为什么案例的节点 4 电压通常比教材例 6.2 更低：负荷约为两倍，且恒功率负荷在低电压下仍努力维持功率。

不建议直接把教材的 113.9/110.0/110.6 V 当作案例结果，也不建议用案例的平衡结果去反推教材的不平衡例子。

## 7. 课堂练习与验证

### 7.1 练习

1. **线路矩阵。** 用 Carson 公式和 Kron 还原，按 3.1 节的几何和导体数据计算 4 线线路的单位长度相阻抗矩阵；验证教材的 $\lbrack Z_{\text{eqLabc}}\rbrack$（2500 ft）与你的计算结果一致。
2. **三线 vs 四线。** 去掉中性线，按三线三角形线路重新计算 2000 ft 的相阻抗矩阵；与教材 $\lbrack Z_{\text{eqSABC}}\rbrack$ 和案例的 $0.8\lbrack Z_{\text{eqLabc}}\rbrack$ 对比，解释差异。
3. **变压器矩阵。** 用 $n_t=5.1958$、 $Z_t=0.0288+j0.1728\,\Omega$ 重新计算 $\lbrack a_t\rbrack$、 $\lbrack b_t\rbrack$、 $\lbrack d_t\rbrack$、 $\lbrack A_t\rbrack$、 $\lbrack B_t\rbrack$，与 4.3/4.4 节的数值对照。
4. **一次回代。** 用教材例 6.2 的初始 $\lbrack V_4^{(0)}\rbrack$ 和负荷数据，手算第一次回代的 $\lbrack I_4\rbrack$、 $\lbrack V_3\rbrack$、 $\lbrack V_2\rbrack$、 $\lbrack I_2\rbrack$、 $\lbrack V_1\rbrack$。
5. **一次前推。** 用上一步的电流和给定电源电压，手算第一次前推的 $\lbrack V_2\rbrack$、 $\lbrack V_3\rbrack$、 $\lbrack V_4\rbrack$。
6. **不平衡负荷。** 把案例的平衡负荷改成教材的 750/1000/1250 kVA 三相不平衡负荷，运行 DSS，比较三相电压和中性点偏移（可用三个单相 `Load` 分别接在 `n4.1.0`、`n4.2.0`、`n4.3.0`）。
7. **接法对比。** 把变压器分别改成 Yg-Yg、Yg-Δ、开放星形-开放三角形，观察 30° 相移、零序路径和节点 4 电压的变化。
8. **标幺制。** 用 $S_{\text{base}}=6\,\text{MVA}$ 重新写出各元件标幺值，比较有名值和标幺值下的线路压降。

### 7.2 运行与验证入口

- 原始 DSS：

```text
sparrowzz/dss/rssbundle/IEEETestCases/4Bus-DY-Bal/4Bus-DY-Bal.rssbundle/dss/dss/4Bus-DY-Bal.DSS
```

- 便携 bundle：`tensoreval .../4Bus-DY-Bal.rssbundle`（具体命令见 `sparrowzz/dss/README.md`）。
- rssbundle 的数值对照：`sparrowzz/dss/rssbundle/numerical_comparison.csv` 中 `4Bus-DY-Bal` 一行，原始复电压最大相对误差约 0.0078%，门槛 0.03%。
- 教材的完整数值轨迹：例 6.2（第 6.1.4 节）。

## 8. 小结

1. `4Bus-DY-Bal` 是 IEEE 4 节点标准馈线的平衡化版本，拓扑、线路长度和 Δ-Yg 变压器与教材例 6.2 对应。
2. 设备模型的主线是：Carson 原始阻抗 → Kron 消去中性线 → 线路相阻抗矩阵；Δ-Yg 变压器的 $\lbrack a_t\rbrack/\lbrack b_t\rbrack/\lbrack d_t\rbrack/\lbrack A_t\rbrack/\lbrack B_t\rbrack$；星形恒功率负荷的 $(S/V)^*$ 电流。
3. 潮流计算采用辐射状网络的梯形迭代：回代求电源侧电压，前推求下游电压，反复迭代到电源误差小于 0.001 pu。
4. 教学时必须说明三个差异：案例负荷是 6000 kVA 平衡负荷，教材例 6.2 是 3000 kVA 不平衡负荷；案例 line1 是四线几何，教材 line1 是三线三角形；教材第 6.2 节图 6-9 的示意图采用 Δ-Δ，而例 6.2 和案例使用 Δ-Yg。
5. 先讲清设备模型，再讲迭代算法，最后用 DSS/rssbundle 运行核对，是本案例比较合适的课堂顺序。

## 参考资料

1. 董树锋，徐成司，郭创新，朱承治. 智能配电网络建模与分析[M]. 杭州：浙江大学出版社.
   - 第 2 章：配电线路模型（Carson 方程、Kron 还原）。
   - 第 4.3 节：三角形-接地星形降压变压器。
   - 第 5.2.1 节：星形接法负荷。
   - 第 6.1.4 节：例 6.2，梯形迭代法。
2. `sparrowzz/dss/rssbundle/IEEETestCases/4Bus-DY-Bal/4Bus-DY-Bal.rssbundle/dss/dss/4Bus-DY-Bal.DSS`.
3. `sparrowzz/dss/rssbundle/README.md`、`numerical_comparison.csv`.
4. 本目录：[`线路模型-从分布参数到集中参数.md`](线路模型-从分布参数到集中参数.md)、[`等效线对中线点电压.md`](等效线对中线点电压.md)、[`opendss潮流算法.md`](opendss潮流算法.md).
5. Kersting W H. Distribution System Modeling and Analysis[M]. CRC Press.
6. EPRI OpenDSS Neutral Rules: <https://opendss.epri.com/NeutralRules.html>.
