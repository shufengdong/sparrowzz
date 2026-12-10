"""用已验收第三版及课件独立复跑证据更新最终教学内容。"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def prepare_final_case(slides, teaching):
    case = ROOT / 'assets/case-v3'
    for name in ['validation.json','strategy-migration.json','milp-migration.json']:
        assert json.loads((case/'results/v3'/name).read_text())['passed'], name
    replay = json.loads((ROOT/'experiments/aoe-v3-replay/verification.json').read_text())
    variant = json.loads((ROOT/'experiments/aoe-v3-variant/verification.json').read_text())
    assert replay['status'] == variant['status'] == 'passed'
    assert replay['accepted_minutes'] == 1440
    for slide in slides:
        slide.pop('status', None)
        slide['notes'] = slide['notes'].replace('v2','v3')
        slide['points'] = [p.replace('v2','v3') for p in slide['points']]
        for key in ['svg','source','code']:
            if key in slide:
                slide[key] = slide[key].replace('case-v2','case-v3').replace('results/v2','results/v3').replace('figures/v2','figures/v3')
        if slide.get('source'):
            slide['source'] = slide['source'].replace('v2','v3')
    for data in teaching.values():
        for key in ['left','right']:
            data[key] = [(h.replace('v2','v3'),b.replace('v2','v3').replace('case-v2','case-v3')) for h,b in data[key]]
        for key in ['left_title','right_title','question']:
            data[key] = data[key].replace('v2','v3')

    def put(number, **changes):
        slides[number-1].update(changes)

    def explain(number, notes):
        put(number, notes=notes)

    def block(number, left_title, left, right_title, right, question, flow=None):
        teaching[number] = dict(left_title=left_title,left=left,right_title=right_title,right=right,question=question,flow=flow)

    explain(9,'ZJUDSS是系统，tensoreval是包含AOE运行引擎的计算工具。RSS是我们创造的脚本语言，AOE是控制策略的结构化表达。软件组织关系和表达概念分别介绍。\n\n本课快照实验使用tensoreval和RSS；第三版完整日案例当前通过示例程序调用公开AOE快照事务驱动及同一运行引擎。我们分别给出实跑入口，读者先学会快照，再复现完整日；不把两个入口混称为已经统一的CLI。')
    teaching[9]['right'][2] = ('本课真实入口','快照用tensoreval＋RSS；完整日用示例程序调用公开AOE事务驱动，命令见实验章。')
    explain(16,'光伏可用量、控制请求和实际出力分别记录。原生PV投入/退出门槛均为20%，800 kVA对应160 kW，因此100 kW请求可能实际为零。\n\n第三版沿用独立原生快照与明确的设备状态处理，不假定PV内部投切状态自动跨分钟续算。对照实际量测、事件和命令，才能区分光照不足、主动限发和原生门槛。')
    explain(26,'指定GFL静态点检、完整日运行验收和迁移等价性是不同证据。第三版12场景、两种策略共24条完整日轨迹均经过独立电气、MILP及四阶段迁移验收。\n\n逐分钟SOC、离散状态和试算次数与第二版一致，功率最大差约8e-8 kW。存在低压样本，且GFM仍是稳态近似，因此完整日控制通过不扩展为全天电压质量或频率动态结论。')
    teaching[26]['left'][2] = ('迁移等价性','第三版与第二版逐分钟SOC、离散状态和试算次数一致，功率最大差约8e-8 kW。')
    explain(29,'第三版由通用驱动执行四阶段。初始化只在研究开始时完成一次计划求解与发布；每个物理分钟通过提案、反馈和提交闭环推进。两个AOE模型在每个阶段都扫描，由CSV条件决定控制命令权限。\n\n同一分钟可以多次提案和候选潮流。接受前仿真时刻与已提交SOC不变，通过独立硬验收后才提交历史和实际能量。24条轨迹共34560个接受工作点、43815次候选潮流。')
    block(29,'初始化与分钟闭环',[
        ('初始化 phase=0','优化策略初始化一次MILP并校验计划；规则策略不求解。首步物理失败也不重复规划。'),
        ('提案 phase=1','两个模型都扫描；模式门控决定谁发布六个物理命令，另记录原计划审计值。'),
        ('反馈 phase=2','读取真实PCC、容量、SOC及供电；step_decision为0重试、1接受、−1终止。')],
        '提交与失败边界',[
        ('提交 phase=3','独立硬验收通过后提交AOE历史，再由适配器更新一次SOC和物理状态。'),
        ('候选与时钟','重试保持同一个分钟时刻和SOC起点；求解墙钟时间不加入电量积分。'),
        ('实际批次','第三版24条轨迹共34560个接受分钟、43815次候选潮流；每条恰1440次能量提交。')],
        '自检：为什么每分钟两个模型都有Commit扫描，而SOC仍只提交一次？',
        ['初始化 0\n计划校验一次','提案 1\n命令与候选潮流','反馈 2\n接受 / 重试 / 终止','提交 3\n历史与能量各一次'])

    trace=json.loads((case/'results/v3/tou__normal/optimized/control-trace-example.json').read_text())
    selected=[trace['trace'][i] for i in [0,1,12,13]]
    table=[['尝试编号','储能指令/kW','最低相PCC/kW','决定']]
    table += [[str(r['attempt']),f"{r['battery_command_kw']:.6f}",f"{r['minimum_pcc_kw']:.6f}",'接受' if r['decision']==1 else '重试'] for r in selected]
    put(30,title='08:30：14次试算，只接受一次',layout='table',table=table,
        points=['14次候选都在08:30','前13轮反送未消除，最后一轮接受','SOC只从60.41918510%更新至60.45560386%'],
        notes='这是第三版真实08:30分钟的试探记录，表中抽取第0、1、12和13轮。光伏请求为331.797600 kW，原始储能计划约−152.401760 kW。前13轮最低相PCC约−0.200447 kW，累计反馈收紧，最后一轮储能充电增至−153.675033 kW，最低相购电变为0.218623 kW后接受。\n\n拒绝轮的最低相值由真实reverse_feedback局部写入差量加0.5反算，不是独立保存的候选全量潮流；最后一轮值直接来自接受量测。两个模型各提交一次历史，SOC只从60.41918510%更新到60.45560386%。前几轮指令不变揭示了反馈边界尚未生效的效率问题，不能称为交流最优潮流。')
    block(30,'读懂同分钟真实试算',[
        ('原始输入','08:30，PV可用331.797600 kW；储能计划−152.401760 kW，负号为充电。'),
        ('前13轮','最低相反送约0.200447 kW；累计反馈逐轮收紧，但名义边界尚未影响最终命令。'),
        ('第14轮接受','储能指令变为−153.675033 kW，最低相PCC变为正购电0.218623 kW。')],
        '证据来源与状态',[
        ('数值来源','拒绝轮最低相由反馈差量加0.5反算；接受轮直接读measurements，二者分清。'),
        ('SOC只提交一次','本分钟60.41918510%→60.45560386%；两模型各Commit不等于两次能量积分。'),
        ('效率局限','14次试算仍是一个分钟；多轮命令不变暴露纠偏效率限制，不宣称交流最优。')],
        '练习：从原始审计重建第0、12、13轮，并解释前13轮为什么不进入SOC积分。')
    explain(31,'每轮候选从同一个已提交SOC、设备状态和模型历史出发。通用驱动管理候选事务、命令冲突与连续时钟，失败候选不会成为下一分钟起点。\n\nInitialize成功后单独持久化计划，首步物理失败不重求计划。每个工作点通过反馈和独立硬验收后，两模型各进行Commit扫描，适配器只提交一次SOC；24条轨迹的每条能量提交均为1440次。')
    explain(35,'第三版保留五个合格分钟样本的保持口径：首次合格在t₀，第五次样本在t₀+4分钟，累计五个60秒样本达到300秒门槛。\n\n候选恢复计量仅在Proposal的attempt=0计算，Commit才写入跨分钟历史。切组后清零，恢复并网时仍扫描离网模型清理历史。教学对照将candidate_restore门槛改为180秒，其他条件不变，实际结果见E6。')
    teaching[35]['right'][2]=('阶段边界','候选计量仅在Proposal首次试算计算；Commit才提交历史，切组与恢复并网需清理。')
    explain(40,'AOE是控制策略的结构化表达。第三版把计划请求、计划段选择、模式命令、终值修正、能力反馈及切复负荷逻辑写进双AOE CSV，由真实SyncAoe运行引擎执行。\n\n通用驱动管理四阶段扫描、重试和事务；设备适配器应用命令，进行Newton/exact电气求解，回读实际状态并独立硬验收。示例主程序只负责加载、调用和记录，不保留专用分钟控制循环。')
    teaching[40]['right'][2]=('实际实现','业务逻辑在双AOE CSV；通用事务驱动管理阶段和重试，适配器负责物理解与硬验收。')
    teaching[40]['flow']=['AOE策略表达\n事件、条件、动作','AOE运行引擎\n真实SyncAoe执行','通用事务驱动\n阶段、候选与回滚','设备与电气结果\n实际量与硬验收']
    explain(41,'Initialize阶段根据策略选择进入MILP或规则分支。真实MILP动作在10→11边执行，返回1152个决策量；完整约束、目标与候选计划通过独立校验后才发布。\n\n分钟段由CSV中按time_s的96个互斥条件选择，提案和反馈使用已发布计划，不在重试中重新求整天优化。正式批次12个优化场景各求解一次，规则场景均为零次；求解墙钟约21.060—51.593毫秒，不推进仿真时间。')
    block(41,'初始化阶段：求解与发布',[
        ('真实MILP动作','并网模型10→11动作调用HiGHS，求1152变量、961约束的96段日前计划。'),
        ('独立校验','校验状态、决策量、约束和目标后发布；求解失败或候选无效时不能冒用旧计划。'),
        ('初始化持久化','计划成功后单独提交；首个物理分钟失败也不重复求解已校验的计划。')],
        '分钟阶段：选段与安全纠偏',[
        ('CSV选择计划段','96个互斥条件按time_s选择，不由专用调度循环计算minute/15。'),
        ('求解次数证据','正式12个优化场景各初始化求解一次，12个规则场景为零；分钟阶段无MILP求解。'),
        ('墙钟与仿真时钟','本批次单次MILP约21.060—51.593 ms；计算耗时不增加仿真分钟或电量。')],
        '操作：对照optimization-audit.json和control-passes审计，验证当天只求解一次。',
        ['Initialize 0\n优化 / 规则分支','MILP 10→11\n候选计划校验','按time_s选段\n96个互斥条件','Propose / Feedback\n分钟执行与纠偏'])
    explain(43,'第三版点表schema为ieee123_case_adapter_v2，共730个点；schema版本代表绑定协议，不等于案例第几版。量测包括phase、attempt、time_s、SOC、实际PCC、储能P/Q与供电状态。\n\nPropose阶段由当前活跃模型发布六个物理命令：光储功率、普通/重要负荷开关、并网连接和储能构网模式；并网模型另外输出只读计划trace。Feedback只发布唯一step_decision，Commit不发布外部物理命令。点表是案例适配合同，不能直接当作通用QSTS策略包。')
    block(43,'点绑定的实际合同',[
        ('730个绑定点','schema为ieee123_case_adapter_v2；协议版本与案例第三版是两种编号。'),
        ('输入与状态','包括phase、attempt、time_s、SOC、PCC逐相功率、实际储能P/Q及开关状态。'),
        ('物理身份','对象、端子、单位和方向明确；PV低压Delta支路与高压PCC导体不能混用。')],
        '不同阶段的写权限',[
        ('Propose六命令','光储功率、普通/重要组开关、并网连接和构网模式，由当前活跃模型唯一发布。'),
        ('审计与反馈','并网模型另输出trace_plan_battery_kw供日志；Feedback唯一输出step_decision。'),
        ('Commit边界','提交历史而不发设备命令；随后适配器唯一提交实际SOC，实际状态仍需硬验收。')],
        '练习：区分六个物理命令、只读计划trace和反馈决定，各属于哪个阶段？',
        ['输入量测\n时钟、实际量、状态','AOE结构表达\n条件与命令权限','真实设备应用\n六命令与只读trace','接受与审计\n反馈决定、唯一提交'])
    explain(45,'快照实验从报告目录调用tensoreval执行RSS；完整日案例从eig-rs工作区根目录调用已构建的ieee123_microgrid_aoe示例。两类入口都实际运行并保留身份。\n\n先用快照核对电气量、方向和表输出，再用完整日验证AOE四阶段、能量提交和控制约束。为每轮选择独立结果目录，记录命令、退出码及文件身份。')
    teaching[45]['right'][1]=('快照与完整日','快照使用tensoreval＋RSS；完整日使用调用公开AOE事务驱动的示例，两类入口分别实跑。')
    explain(46,'来源模型、策略、绑定和场景使用同一冻结版本。报告保留第三版运行输入、选定结果及验收证据；已有第二版副本作为历史资料，不与新结果混用。\n\n第三版24条完整日及独立验收通过。本课另复跑正常日，并复制完整运行输入，只把离网AOE中candidate_restore门槛从300改为180，生成新的单因素实验与原始结果，不回写正式案例。')
    teaching[46]['right'][2]=('本报告材料','assets/case-v3保存当前教学资料；修改实验在独立副本中进行，正式案例和历史结果不覆盖。')
    command='\n'.join([
        '# 从eig-rs工作区根目录执行',
        'LAB_CASE=sparrowzz/dss/strategies/ieee123_microgrid_aoe',
        'LAB_BIN=target/psa-full-regression-cache-20261204',
        'LAB_BIN=$LAB_BIN/release/examples/ieee123_microgrid_aoe',
        '"$LAB_BIN" "$LAB_CASE" '+chr(92),
        '  "$LAB_CASE/scenarios/tou__normal.json" '+chr(92),
        '  optimized /tmp/ieee123-normal'])
    put(49,title='完整日实验：真实入口与运行命令',layout='code',code=command,
        points=['完整日由示例调用公开AOE事务驱动','优化、分钟控制及反馈在双AOE CSV中表达','正常日1440个接受点已独立复跑一致'],
        notes='当前完整日入口是ieee123_microgrid_aoe示例，按网络目录、场景JSON、策略名和新输出目录四个参数调用。示例读取双AOE及点表，调用公开事务驱动；专用调度业务已移入CSV，不再由私有分钟控制循环决定策略。\n\n这条正常日命令已在课件制作时实际复跑，1440行量测与设备表逐项一致，初始化MILP一次、能量提交1440次。快照入口仍用tensoreval和RSS，完整日目前不是同一个tensoreval CLI命令。构建和批量验收步骤见附录与实验手册。')
    block(49,'实际运行入口',[
        ('四个参数','案例目录、场景JSON、optimized或rule、输出目录；输出目录必须为空或不存在。'),
        ('去掉专用调度器','示例加载并调用公开AOE事务驱动；计划、选段、模式、反馈与切复逻辑在双CSV。'),
        ('工作目录','本命令从eig-rs工作区根目录执行；与报告目录中的tensoreval快照命令区分。')],
        '本课独立复跑结果',[
        ('正常日完整复跑','1440个接受分钟；量测与设备两表和已验收v3逐项一致，关键费用与SOC也一致。'),
        ('次数核对','初始化MILP 1次、能量提交1440次；每轮候选不重复积分。'),
        ('入口范围','完整日当前使用示例程序，快照使用tensoreval＋RSS；两类入口按真实命令复现。')],
        '操作：先执行一条正常日，再按实验手册批量运行12场景×2策略及三类独立验收。')
    explain(50,'计划、接受工作点、试探审计和独立汇总分别读取。plan.json保存96段计划，measurements.csv与devices.csv保存1440个接受工作点；control-passes审计包含候选和阶段，不能全部纳入能量积分。\n\n第三版直接示例输出CSV、JSON和NDJSON，批量归档压缩电压与阶段记录；tensoreval快照输出Parquet。字段、单位、时刻及物理键以实际文件合同为准，不能因为工具支持Parquet就把本案例CSV说成Parquet。')
    teaching[50]['right'][2]=('实际输出格式','完整日为CSV/JSON/NDJSON，归档电压及阶段审计用gzip；tensoreval快照为Parquet。')
    explain(51,'第三版正常日有1440个接受分钟，10:00—16:00离网。光储实际功率、逐相PCC与SOC均来自本轮新原始轨迹；没有使用旧图代替新版本验收。\n\n分时正常日优化购电费约1586.28元，期末SOC60.0001%，无切负荷。本课独立复跑的两张分钟表与归档逐项一致。解释实际功率时同时看计划、安全纠偏和构网平衡；运行验收不等于全天电压质量合格。')
    put(51,source='已验收v3；本课独立正常日复跑一致')
    teaching[51]['right'][2]=('本课复跑','相同二进制和26个冻结输入身份核对后完整复跑，量测与设备两表差值均为0。')
    explain(52,'把第三版真实轨迹放大到10点与16点。两个AOE实例每阶段都扫描，grid_available通过CSV模式门控决定物理命令的唯一来源，不由运行器硬编码选择模型。\n\n核对实际sw5、原生储能GFL/GFM、PCC与SOC。恢复并网的Commit仍扫描离网模型以清理保持历史。图中相邻稳态点不表示同步冲击或切换暂态波形。')
    explain(55,'第三版压力日实际事件为11:00切普通、12:00切重要、12:34恢复重要、13:04恢复普通，共4次动作。普通和重要未供电量约1939.332与477.459 kWh，关键为0。\n\n保持在Proposal首次试算计算，Commit才写入历史。把本图作为300秒基线，E6只把candidate_restore保持门槛改为180秒，实际各提前2分钟恢复，并核对供电改善与经济代价。')
    explain(57,'这是本课新增的单因素真实实验。复制第三版完整运行输入，仅在aoes/island.csv中把candidate_restore>=300改为>=180；最短离网时长300秒、恢复裕度40 kW、预测、实际场景、初始SOC和其他模型保持不变。\n\n在island_load_surge优化策略下完整运行1440分钟，独立电气、容量、供电和能量验收通过。重要与普通组各提前2分钟恢复，普通与重要合计未供电量减少约7.195 kWh，实际购电费增加约2.34元；动作仍4次，关键未供电仍0，期末SOC相同。结果说明更早恢复同时有供电收益和购电代价，不把参数修改预设为经济改善。')
    baseline=variant['baseline'];changed=variant['variant']
    total0=baseline['unserved_normal_kwh']+baseline['unserved_important_kwh']
    total1=changed['unserved_normal_kwh']+changed['unserved_important_kwh']
    table=[['指标','基线300 s','修改180 s','变化'],['重要组恢复','12:34','12:32','提前2 min'],
           ['普通组恢复','13:04','13:02','提前2 min'],['未供电/kWh',f'{total0:.3f}',f'{total1:.3f}',f'{total1-total0:+.3f}'],
           ['购电费/元',f"{baseline['purchase_cost_yuan']:.2f}",f"{changed['purchase_cost_yuan']:.2f}",f"{changed['purchase_cost_yuan']-baseline['purchase_cost_yuan']:+.2f}"],
           ['实际动作','4','4','不变'],['关键未供电','0','0','不变']]
    put(57,title='E6：保持门槛300→180秒的真实对照',layout='table',table=table,
        points=['仅修改candidate_restore保持门槛','1440分钟独立验收通过','更早恢复供电，同时增加购电费'])
    block(57,'实验设计与实际操作',[
        ('只改一个条件','在副本离网CSV中将candidate_restore>=300改为>=180；其余字节保持。'),
        ('固定共同输入','最短离网时长300 s、恢复裕度40 kW、同一预测/实际场景、初始SOC与安全约束。'),
        ('完整日实跑','island_load_surge、optimized，共1440个接受分钟；保存差异、SHA与完整命令。')],
        '供电收益与运行代价',[
        ('恢复提前','重要12:32、普通13:02，各提前2分钟；普通与重要合计少失供约7.195 kWh。'),
        ('购电增加','实际购电费增加约2.34元；期末SOC同为60.0001%，因此库存差不解释这项增加。'),
        ('约束与动作','独立电气/能量验收通过，关键未供电0、动作仍4次；结果保留代价而不只讲改善。')],
        '练习：在保持相同验收条件下，进一步改为240秒，先提出假设再实际验证。')
    explain(59,'ZJUDSS是系统，tensoreval是包含AOE运行引擎的工具。系统管理模型、脚本、策略、实验身份和结果；一次界面操作应能回溯具体输入及实际执行命令。\n\n本课已给出快照tensoreval入口和完整日示例入口。系统接入可围绕资源、运行配置、数据集与图表逐项映射；本页说明管理关系，没有把概念映射图冒充本案例已经操作成功的界面截图。')
    put(59,title='从命令行实验到ZJUDSS系统管理')
    block(59,'把实跑材料映射到系统',[
        ('模型与策略资源','登记网络、双AOE CSV、点绑定、预测、实际场景与文件身份，保持版本一致。'),
        ('两类运行配置','快照采用tensoreval＋RSS；完整日当前采用调用公开AOE事务驱动的示例。'),
        ('数据与分析','记录实际结果格式、数据集来源和验收口径，图表能够回溯到分钟及物理对象。')],
        '教师可带读者完成的核查',[
        ('输入能回溯','从一次实验记录定位实际脚本、参数、二进制身份及独立输出目录。'),
        ('结果能复核','从费用或越限指标定位measurements、devices、原始电压与阶段审计。'),
        ('系统边界清楚','本页是管理关系示意；实际界面接入按安装版本操作，不将命令行通过等同界面已验收。')],
        '讨论：实验从CLI迁到系统界面后，哪些输入、执行与验收证据仍应完整保留？',
        ['ZJUDSS系统\n资源与实验管理','实际运行配置\n脚本、策略、命令','计算与原始数据\n两类入口、真实格式','验收与图表\n可追溯、可复核'])
    teaching[61]['left'][2]=('物理与结果','docs/technical-guide.md与docs/results-report-v3.md；四阶段机制见docs/aoe-driver-migration.md。')
    teaching[61]['right'][2]=('源码与真实试算','从adapter.rs、energy.rs及公开事务驱动进入实现；读docs/control-trace-walkthrough.md。')
    explain(62,'先从异常量确认实际对象、相别、端口方向和单位，再看模型分支、命令、原生设备及接受结果。08:30的14次试算就是一个完整实例。\n\n源码可从公开事务驱动、案例adapter.rs、physics.rs和energy.rs进入，分别定位生命周期、物理适配与能量提交；当前控制业务逻辑在aoes/grid.csv和aoes/island.csv中，不再到专用分钟调度循环寻找策略决定。')
    explain(66,'来源DSS及全部Redirect、双AOE、点绑定和场景构成运行输入。报告assets/case-v3保存选定教学资料与已验收结果副本；完整场景结果及冻结实现仍按正式案例目录读取。\n\n快照使用报告中的RSS与DSS，完整日复现使用仓库案例和示例程序。Git保留生成器与完整运行输入，PPT、自动讲稿、图表及运行结果作为本地产物；干净检出后按实验手册准备或生成资料。')
    put(66,code='assets/case-v3/         # v3运行资料与证据\nexperiments/            # 实跑与单因素对照\nassets/figures/         # 第三版科学SVG\nspeech.md               # 逐页讲稿\n实验手册.md             # 实际命令与验收')
    block(66,'复制实验需要的文件',[
        ('电气依赖','DSS主文件、Redirect依赖、线路参数、并/离网模板一起保存；不能只复制主文件。'),
        ('策略依赖','双AOE CSV、730点绑定、预测、实际场景和初始状态属于同一运行身份。'),
        ('结果依赖','报告保存选定轨迹及验收，完整原始电压和阶段审计以正式案例results/v3为准。')],
        '当前课件材料',[
        ('第三版证据','assets/case-v3；source_snapshot.json记录只读资料身份，历史v2副本不覆盖。'),
        ('独立复跑','aoe-v3-replay记录正常日逐项一致；aoe-v3-variant保存180秒保持实验与验收。'),
        ('生成物约定','Git保存生成器和完整运行输入；PPT、报告、图表与结果在本地生成或单独取得。')],
        '操作：在新环境逐项核对模型、策略、绑定、场景、可执行入口和输出依赖。')
    explain(69,'两个AOE每阶段都扫描，物理命令权限由CSV模式门控互斥。grid模型在两种模式中输出原始计划trace；island在恢复并网Commit中仍清理离网历史。\n\n绑定合同为730点的案例适配schema。读取phase=0/1/2/3、attempt、time_s和实际反馈，并遵守阶段写权限；points.json不等于通用QSTS第34参数策略目录，不能将两种接口混用。')
    block(69,'双模型控制权',[
        ('并网70001','初始化求计划；分钟按time_s选段，逐相PCC、容量及SOC反馈形成纠偏。'),
        ('离网70002','光储能力平衡、普通后重要切除，按裕度和样本保持逐组恢复。'),
        ('两个模型都扫描','每个阶段扫描两模型，CSV门控决定物理命令来源；恢复并网时清理离网历史。')],
        '点表与阶段查阅',[
        ('730点绑定','schema为ieee123_case_adapter_v2，注意协议版本与案例版本不同。'),
        ('阶段合同','0初始化、1提案、2反馈、3提交；6个物理命令、只读trace、唯一反馈决定分开。'),
        ('公开驱动入口','AoeSnapshotDriver管理候选与事务，CasePlant应用真实设备和独立硬验收。')],
        '操作：从双CSV找到一个命令及其绑定，按阶段审计追踪到真实设备和接受工作点。',
        ['双AOE CSV\n控制业务逻辑','730点适配绑定\n阶段、量测、命令','通用事务驱动\n候选、冲突、回滚','原生设备适配\n物理解、验收、提交'])
    explain(71,'完整日量测字段以kW与kWh为主，按minute和物理对象关联。PCC为pcc_a_kw等逐相字段；设备实际P/Q在devices.csv；SOC由soc_start、soc_end记录接受区间两端。\n\nAOE审计还要带attempt、phase和model_id，区分试探与接受。公开分析器从原始轨迹重算逐相边界、容量、能量、供电和经济比较；tensoreval快照的p_from为W时需要单独换算，不能混用两个输出合同。')
    teaching[71]['left'][0]=('PCC与时刻','measurements按minute记录pcc_a_kw等，方向97→197；devices保存实际设备逐相P/Q。')
    teaching[71]['left'][2]=('SOC与审计','soc_start/soc_end对应接受区间；候选审计另带attempt、phase与model_id。')
    explain(73,'第三版12场景×2策略共24条完整日轨迹，34560个接受分钟、43815次候选潮流。独立电气、MILP与四阶段迁移验收均通过，逐相反送、容量越限和关键失电样本为0。\n\n九个常规组合库存校正费合计下降2.38%，5个改善、4个退化；全批次最低带电相电压0.919137 pu。与第二版SOC、离散状态和试算次数一致，功率最大差约8e-8 kW。这是控制组织迁移等价性的证据，不能当作经济算法收益提高。')
    put(73,source='第三版24条完整日；电气、MILP、阶段及等价性验收通过')
    teaching[73]['right'][2]=('迁移等价性','与第二版SOC、离散状态、试算次数一致，功率最大差约8e-8 kW，费用差约9.1e-12元。')
    teaching[74]['right'][2]=('证据交付','三类验收、正常日独立复跑、180秒单因素实验均有原始材料与检查记录。')
    explain(74,'完整交付应让另一位读者从输入和命令重建结论：工具与源文件身份、实际运行入口、日志、接受轨迹、审计、验收脚本、科学图源及模型边界都需保存。\n\n本课引用第三版全批次验收，并实际复跑正常日和180秒保持对照。请先通过快照，再按完整日入口复现，最后改一个条件，留下改善、代价和失败证据。')

    # 清除教学块中尚未交付时期的描述，替换为当前证据与可执行操作。
    patches={
        11:('left',1,('检查输入','当前完整日使用已验收v3资料；核对网络、双AOE、点表、场景与冻结身份。')),
        31:('right',1,('恢复保持','候选计量在Proposal首次试算计算，Commit写入历史；同一分钟重试不累计多个样本。')),
        35:('left',2,('重试不累加','第三版仅在attempt=0计算保持候选，Commit写入历史；同一分钟多轮不算多个样本。')),
        57:None,
    }
    for n,change in patches.items():
        if change:
            key,index,row=change;teaching[n][key][index]=row
    teaching[26]['left'][2]=('结果及等价性','24条v3完整日与v2逐分钟对照通过，SOC/离散状态/试算次数一致，功率差约8e-8 kW。')
    teaching[41]['flow']=['Initialize 0\n求解与计划校验','MILP动作10→11\n1152个决策量','time_s选段\n96个互斥条件','分钟提案与反馈\n执行、纠偏、审计']
    teaching[74]['right'][0]=('成功有明确对象','第三版24条完整日通过规定验收；教学复跑和单因素对照另外登记，不泛化到所有场景。')
    put(67,title='附录B｜工具与完整日入口构建',final_case_commands=True,
        code='\n'.join([
            '# 从eig-rs工作区根目录执行',
            'LAB_FEATURES=tensoreval-cli,with_tsa,with_dsa',
            'LAB_FEATURES=$LAB_FEATURES,with_dsa_mumps,aoe-strategy',
            'cargo build -p mems --release --no-default-features '+chr(92),
            '  --features "$LAB_FEATURES" --bin tensoreval',
            '',
            'cargo +1.99.0 build -p psa --release '+chr(92),
            '  --no-default-features --features aoe-strategy,tsa,mumps '+chr(92),
            '  --example ieee123_microgrid_aoe '+chr(92),
            '  --target-dir target/psa-full-regression-cache-20261204']),
        notes='前一条构建tensoreval快照工具，按仓库约定显式关闭默认功能，并列出CLI、电气、数值后端和AOE运行引擎所需features。后一条构建当前完整日示例入口，使用已验收案例对应的功能。\n\n构建从eig-rs工作区根目录执行；运行快照则从报告目录，完整日命令仍从工作区根目录。新环境需要准备实际稀疏求解依赖，构建后记录二进制身份并先运行短检查，不把缓存文件名当作构建证据。')
    block(67,'两个入口分别构建',[
        ('快照工具','mems的tensoreval显式包含CLI、with_tsa、with_dsa、with_dsa_mumps及aoe-strategy。'),
        ('完整日示例','psa示例ieee123_microgrid_aoe使用aoe-strategy、tsa、mumps，调用公开事务驱动。'),
        ('共同要求','显式关闭默认features；准备真实数值后端依赖，记录实际二进制与SHA-256。')],
        '构建以后怎样运行',[
        ('快照入口','tensoreval --df读取RSS，输出Parquet；报告目录为快照命令的工作目录。'),
        ('完整日入口','示例接收案例目录、场景、策略与输出目录；从eig-rs根目录执行并逐项验收。'),
        ('已有实跑记录','正常日完整复跑和180秒保持实验均使用与第三版冻结身份一致的二进制。')],
        '检查：两个入口的构建功能、工作目录、参数和输出格式是否分别记录完整？')
