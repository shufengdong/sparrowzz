"""补充从官网下载开始的首次操作，不附加自定义工具版本包。"""

DOWNLOAD='https://sgool.zju.edu.cn/zh-CN/solutions/calculator/'
CASE_URL='https://github.com/shufengdong/sparrowzz/tree/master/dss/strategies/ieee123_microgrid_aoe'


def apply_onboarding(slides, teaching):
    def put(number,**changes):slides[number-1].update(changes)
    def block(number,a,left,b,right,question):
        teaching[number]=dict(left_title=a,left=left,right_title=b,right=right,question=question,flow=None)

    put(45,title='从哪里获取工具与案例',layout='code',
        code='\n'.join(['tensoreval官网下载入口：',DOWNLOAD,'',
              'IEEE123双AOE案例目录：','github.com/shufengdong/sparrowzz',
              'dss/strategies/ieee123_microgrid_aoe/','',
              '# 下面以Linux / WSL终端命令为例']),
        points=['工具从官网选择对应平台版本','案例需完整保留输入依赖','完整日示例按附录单独构建'],
        notes='第一次做实验，先区分工具与案例。tensoreval从本页官网入口选择对应操作系统和架构的版本，按下载页面说明保存或解压。它是包含AOE运行引擎的工具，完整ZJUDSS系统还包含界面及实验管理。\n\n案例从所示GitHub目录或项目提供的实验资料取得，保留source、templates、aoes、points.json和scenarios的完整结构。本课不附额外工具版本包。下面统一用Linux或WSL终端演示；完整日当前另用公开事务驱动的示例入口，需要按附录从工程构建，不能仅凭下载tensoreval就假定该示例已经存在。')
    block(45,'先准备工具和实际平台',[
        ('官网下载','访问项目CLI参考给出的官网下载入口，选择实际操作系统、CPU架构和所需能力。'),
        ('下载后放哪里','按官网说明保存或解压，例如~/zjudss-tools；保留随下载提供的文件与目录。'),
        ('本课命令环境','后续以Linux/WSL终端演示；Windows原生使用对应程序及PowerShell路径语法。')],
        '再准备案例和运行资料',[
        ('完整案例输入','source、templates、aoes、points.json和scenarios一起取得，不能只下载单个CSV。'),
        ('快照教学脚本','报告中的experiments/tensoreval-snapshot及assets/case-v3共同构成快照输入。'),
        ('完整日运行入口','当前完整日使用工程示例，构建方法见附录B；官网工具与示例入口分别准备。')],
        '准备清单：对应平台的工具、完整案例输入、快照脚本，以及完整日示例所需工程。')
    put(46,title='下载后怎样启动：路径与环境检查',layout='code',
        code='\n'.join(['# Linux / WSL；目录按实际下载位置替换',
             'cd ~/zjudss-tools','chmod +x tensoreval','./tensoreval --help','',
             '# 保存绝对路径，切换目录后仍可调用',
             'export TV_BIN="$PWD/tensoreval"','',
             '# Windows对应版本的PowerShell示例',
             '# .\\tensoreval.exe --help']),
        points=['打开终端，进入工具所在目录','--help启动成功后再运行案例','TV_BIN保存工具绝对路径'],
        notes='下载之后先不急着运行案例。打开终端，进入实际解压目录；Linux下必要时给程序执行权限，然后使用当前目录的./tensoreval --help确认能够启动。Windows对应版本在PowerShell中使用.\\tensoreval.exe --help，命令语法与平台文件必须匹配。\n\n本课用TV_BIN保存工具的绝对路径，后面即使切换到报告目录也能调用它。无需为了第一次实验先配置全局PATH。无法启动时先检查路径、架构、执行权限和官网依赖说明；能够打印帮助只证明启动成功，还要用下一页的快照确认所需计算能力。')
    block(46,'按照可观察结果逐步检查',[
        ('找到实际文件','把目录替换成自己的保存位置；Linux当前目录程序前写./，路径有空格时用引号。'),
        ('先执行帮助','--help应打印用法和参数。找不到文件时先检查目录，不先调整电气参数。'),
        ('保存工具路径','TV_BIN为绝对路径，后续以"$TV_BIN"调用，避免切换工作目录后找错程序。')],
        '启动问题与计算问题分开',[
        ('平台与执行权限','Exec format error检查系统/架构；Permission denied检查执行权限及文件所在位置。'),
        ('原生运行依赖','动态库缺失按官网下载说明准备；Newton需要所选版本实际包含相应稀疏后端。'),
        ('进入首个实验','帮助成功后进入报告目录，先跑快照；缺失功能与求解不收敛分别定位。')],
        '自检：能否不依赖PATH，从任何工作目录使用已保存的工具绝对路径启动？')
    put(47,notes='RSS是我们创造的脚本语言。本页展示教学脚本的计算声明，实际首跑可以直接使用已提供的gfl.rss，不需要逐行手工重写。\n\nresult选择三结果时，左边按顺序解构为voltage、gfm、summary；完整gfl.rss选择六结果。tensoreval解析执行脚本，参数显式配置newton与exact。输入路径相对报告工作目录，运行时必须能找到assets/case-v3/teaching-gfl.dss。')
    put(48,title='首个快照：运行、保存、导出CSV',layout='code',
        code='\n'.join(['# 先进入本报告目录；TV_BIN已为绝对路径',
             '"$TV_BIN" --df '+chr(92),
             '  experiments/tensoreval-snapshot/gfl.rss '+chr(92),
             '  --result-dir results/snapshot-gfl '+chr(92),
             '  --output-format parquet','',
             '# 也可一次运行并网、离网及CSV检查',
             'bash experiments/run_snapshots.sh results/first-snapshots']),
        notes='先进入报告目录，确认能看到assets和experiments，然后执行左边命令。结果目录是相对于当前报告目录的results/snapshot-gfl，里面应有六张Parquet表。\n\n若要一步得到两套快照、标量CSV与独立检查，执行下方run_snapshots脚本；它使用前页导出的TV_BIN。并网和离网电压表各284行，GFM状态分别0行和3行。再次运行请换一个尚不存在的目录，不覆盖已保存结果。')
    block(48,'运行时看三个位置',[
        ('工具位置','使用前页TV_BIN中的绝对路径；它不随当前工作目录改变。'),
        ('输入位置','从报告目录定位experiments中的RSS和assets/case-v3中的DSS及全部依赖。'),
        ('输出位置','results/snapshot-gfl由--result-dir明确指定；每次执行使用新的结果目录。')],
        '完成后怎样核对',[
        ('六张结果表','voltage、branch、pv、storage、gfm、summary均以Parquet保存，文件名可直接核对。'),
        ('可阅读CSV','一键脚本同时生成gfl-readable与gfm-readable，内有pcc、volts、forming、status的CSV。'),
        ('成功判据','先看退出状态和收敛，再核对284行电压及并/离网构网状态，不能只看到文件就算通过。')],
        '操作：在文件管理器打开results，找到Parquet与-readable中的CSV并核对表名和行数。')
    put(49,title='完整日：运行一个场景并找到输出',
        code='\n'.join(['# 从eig-rs工作区根目录；先按附录构建',
             'LAB_CASE=sparrowzz/dss/strategies/ieee123_microgrid_aoe',
             'LAB_BIN=target/psa-full-regression-cache-20261204',
             'LAB_BIN=$LAB_BIN/release/examples/ieee123_microgrid_aoe',
             '"$LAB_BIN" "$LAB_CASE" '+chr(92),
             '  "$LAB_CASE/scenarios/tou__normal.json" '+chr(92),
             '  optimized results/ieee123/tou__normal/optimized']),
        notes='完整日当前使用已构建的ieee123_microgrid_aoe示例。四个位置参数依次是案例目录、场景JSON、策略名和结果目录。这里选择tou__normal和optimized，输出到工程根目录下results/ieee123/tou__normal/optimized。\n\n运行器使用公开AOE事务驱动，控制业务在双AOE CSV中。正常日应有1440个接受分钟，优化初始化求解一次、能量提交1440次。准备工具下载与准备完整日示例是两个步骤，后者的构建命令在附录B。结果的具体文件和查看方法见下一页。')
    block(49,'四个参数对应四件事',[
        ('案例目录','LAB_CASE指向包含电气依赖、双AOE、点表和所有场景的完整目录。'),
        ('场景与策略','场景文件tou__normal.json；策略optimized。改场景路径与改策略名是不同操作。'),
        ('输出目录','最后一个参数是结果位置，相对eig-rs根目录；有旧结果时请换新目录。')],
        '运行完成之后',[
        ('先核对摘要','打开summary.json，检查steps=1440、energy_commits=1440、初始化求解次数1。'),
        ('再看实际轨迹','measurements.csv与devices.csv各1440行；费用、SOC、逐相边界和供电分别检查。'),
        ('最后独立验收','按手册运行check_complete_day.py；程序退出成功与约束验收通过分别判断。')],
        '操作：准确指出本命令使用的工作目录、场景文件、策略及最终结果的绝对位置。')
    put(50,title='结果在哪里：目录、文件与查看方法',layout='filetree',
        code='\n'.join(['# 完整日输出，相对eig-rs根目录',
             'results/ieee123/tou__normal/optimized/',
             '├─ summary.json','├─ measurements.csv','├─ devices.csv',
             '├─ plan.json','├─ aoe-audit.ndjson','├─ control-passes.ndjson',
             '└─ voltages.csv','',
             '# 快照输出，相对报告目录',
             'results/first-snapshots/gfl-readable/*.csv']),
        notes='完整日的结果目录完全由最后一个命令参数决定。本例在工程根目录results/ieee123/tou__normal/optimized下。先打开summary.json查看汇总，再用Excel、文本编辑器或程序读取measurements.csv和devices.csv。\n\n快照的一键结果则在报告目录results/first-snapshots中，gfl-readable和gfm-readable是已经提取的标量CSV。两个工作目录和功率单位需要分别记住。plan是预测计划，分钟CSV是实际接受量，审计还包含未接受试探；不能把它们混成同一条实际轨迹。')
    block(50,'按问题选择实际文件',[
        ('先看摘要','summary.json含费用、期末SOC、动作、供电与提交次数，用文本编辑器即可打开。'),
        ('再看实际运行','measurements.csv给出实际功率、逐相PCC和SOC；devices.csv给出设备逐相P/Q。'),
        ('需要追原因时','plan.json看计划，aoe-audit和control-passes看候选、命令与阶段，电压见voltages。')],
        '新手容易混淆的地方',[
        ('目录由参数决定','完整日由最后一个参数指定，快照由--result-dir指定；相对路径从当前工作目录算。'),
        ('CSV和Parquet','Parquet保存完整类型，标量CSV便于表格软件查看；不承诺每个内部量都自动输出。'),
        ('实际值与单位','完整日PCC以kW为主；快照p_from为W。先分清计划/指令/实际，再核对单位和方向。')],
        '练习：分别找到一个费用、一个逐相PCC、一个SOC和一条控制审计，说明它们来自哪个文件。')
    put(59,title='怎样切换场景、策略和结果目录',layout='code',
        code='\n'.join(['# 沿用第49页LAB_CASE与LAB_BIN；工程根目录',
             'SCENE=island_cloud','POLICY=optimized',
             '"$LAB_BIN" "$LAB_CASE" '+chr(92),
             '  "$LAB_CASE/scenarios/$SCENE.json" "$POLICY" '+chr(92),
             '  "results/ieee123/$SCENE/$POLICY"','',
             '# 换场景：SCENE=island_load_surge',
             '# 换策略：POLICY=rule',
             '# 重跑同一组合：最后一个参数改为新的结果目录']),
        points=['SCENE选择场景JSON','POLICY选择optimized或rule','每个场景和策略使用独立输出目录'],
        notes='在第49页同一个终端继续，LAB_CASE和LAB_BIN仍保存实际目录与程序。把SCENE设为island_cloud即可运行云遮场景，设为island_load_surge是负荷压力，grid_forecast_error是预测误差。POLICY取optimized或rule，二者共用相同安全约束。\n\n命令把场景和策略名同时写入结果目录，所以不同组合分开保存。只有改变输出目录不会改变物理场景；只修改图表标签也不会切换仿真。重跑同一组合时换一个新目录，并按相同验收与库存口径比较。完整12场景ID在附录C和scenarios.json中。')
    block(59,'三个操作分别改变什么',[
        ('换场景','SCENE改变读取的JSON，可选云遮、负荷压力、预测误差及常规电价×负荷组合。'),
        ('换策略','POLICY=optimized或rule；同一场景下比较策略时保持网络、初值与验收口径一致。'),
        ('换结果位置','最后一个参数只决定保存位置；不能用修改文件夹名称代替修改场景输入。')],
        '操作顺序与结果核对',[
        ('先查真实ID','从scenarios.json确认名称；注意tou__normal中电价与负荷之间是两个下划线。'),
        ('运行后确认身份','summary.json的scenario和policy应与本次选择一致，不能误读上一次结果。'),
        ('不覆盖旧结果','不同组合分目录；同一组合重跑另取新目录，比较时保存完整命令与身份。')],
        '练习：运行island_cloud/optimized和tou__normal/rule，并指出各自的输入文件和输出位置。')
    put(66,title='附录A｜下载后应保留的目录',layout='filetree',
        code='\n'.join(['工具目录/','└─ tensoreval        # 按实际平台文件名','',
             '案例目录/','├─ source/          # 电气依赖',
             '├─ templates/       # 并 / 离网模板',
             '├─ aoes/            # 两个AOE模型',
             '├─ points.json','└─ scenarios/','',
             '报告目录/','├─ assets/','└─ experiments/']),
        notes='下载工具、取得案例和准备报告脚本是三个不同位置。工具可放在自己的软件目录，案例要保留电气依赖、模板、双AOE、点表与场景；报告快照还要保留assets和experiments的相对关系。\n\n本课只提供官网与案例地址，不附额外工具版本包。工具可执行路径、报告工作目录、案例工作区及输出目录都写入实验记录。更换位置时修改调用路径，不要删除DSS的Redirect依赖或只复制一张策略表。')
    block(66,'哪些文件一起取得',[
        ('工具','按官网下载与平台说明保存实际可执行文件及所需依赖；示例称为tensoreval。'),
        ('完整案例','source、templates、aoes、points.json和scenarios共同构成运行输入。'),
        ('快照脚本','报告assets和experiments保持相对目录，一键脚本从报告目录定位模型。')],
        '哪些位置要记录清楚',[
        ('工具绝对路径','用TV_BIN记录可执行文件，切换工作目录后仍使用同一程序。'),
        ('工作目录','快照从报告目录运行；完整日示例从eig-rs工程根目录运行。'),
        ('输出目录','快照由--result-dir指定，完整日由最后一个参数指定；保留日志及输入身份。')],
        '检查：换一台机器后，是否能说明工具、案例、脚本和结果四类位置各在哪里？')
    put(67,title='附录B｜源码构建与完整日示例准备')
    teaching[67]['left'][0]=('官网工具优先','tensoreval先按官网下载版本使用；修改内核或缺少所需能力时再按此源码构建。')
    teaching[67]['right'][2]=('完整日入口准备','ieee123_microgrid_aoe是工程示例，官网工具下载不自动产生该文件；需准备工程并构建。')
    put(68,title='附录C｜场景ID、策略和输出对应',layout='table',
        table=[['场景用途','SCENE取值','保存位置示例'],
               ['分时正常','tou__normal','results/ieee123/tou__normal/optimized'],
               ['高负荷','tou__high','同SCENE与POLICY分目录'],
               ['不平衡','tou__shifted_unbalanced','同SCENE与POLICY分目录'],
               ['云遮','island_cloud','results/ieee123/island_cloud/optimized'],
               ['负荷压力','island_load_surge','同SCENE与POLICY分目录'],
               ['预测误差','grid_forecast_error','同SCENE与POLICY分目录']],
        notes='十二个场景由九个常规组合与三个扰动场景组成。常规组合是tou、flat、shifted三种电价，与normal、high、shifted_unbalanced三种负荷，通过两个下划线连接。三个扰动场景名称直接使用表中ID。\n\n将SCENE填进scenarios/$SCENE.json，POLICY另外选择optimized或rule。每次执行后核对summary的scenario和policy，再按相同物理与库存口径比较。场景图上写云遮两个字不构成运行输入，真实输入由JSON路径决定。')
    block(68,'十二个场景怎样命名',[
        ('常规九组合','tou/flat/shifted与normal/high/shifted_unbalanced组合，中间使用两个下划线。'),
        ('离网扰动','island_cloud：云遮；island_load_surge：负荷压力。'),
        ('并网扰动','grid_forecast_error：保留预测，只改变实际输入，观察执行偏差。')],
        '每个场景再选两种策略',[
        ('优化策略','POLICY=optimized，初始化MILP一次；分钟纠偏不重新求全天优化。'),
        ('规则策略','POLICY=rule，不求MILP；共用同一安全逻辑、网络及能量账本。'),
        ('结果定位','按SCENE/POLICY分目录，summary再次核对身份；同一组合重跑要换新输出目录。')],
        '练习：写出flat__high、island_load_surge各自的JSON路径，并为两策略分配不同输出目录。')
    put(72,title='附录G｜首次运行常见问题与定位',layout='table',
        table=[['现象','先检查什么','下一步'],['找不到程序','工具路径与当前目录','先运行--help'],
               ['无执行权限','Linux权限及平台','按官网下载说明检查'],
               ['找不到DSS/RSS','工作目录与依赖结构','核对assets、source等'],
               ['结果没有保存','--result-dir或最后参数','明确指定新输出目录'],
               ['场景未改变','实际JSON路径','核对summary.scenario'],
               ['程序结束但验收失败','真实量与约束报告','按失败层次保留证据']],
        notes='首次操作从路径、平台与工作目录查起。找不到程序或DLL属于环境问题，找不到DSS或RSS属于输入与相对路径问题，不能一概归为电气求解失败。\n\n如果场景没有改变，核对命令读取的JSON与summary里的scenario，而不是只看文件夹名。程序结束后仍应检查真实PCC、容量、SOC及关键供电；独立验收失败时保留日志、最后接受点和输入，不用旧成功摘要覆盖。')
    block(72,'先排除启动与路径问题',[
        ('帮助都无法运行','先查平台、架构、权限、程序路径及官网依赖说明，不先改潮流参数。'),
        ('输入文件找不到','快照从报告目录，完整日从工程根目录；相对路径跟随当前工作目录解析。'),
        ('旧目录被拒绝','保留原结果，给--result-dir或最后一个参数指定新的输出目录。')],
        '再定位仿真与验收问题',[
        ('场景与策略身份','核对实际JSON、POLICY及summary；只改目录名或图例不会改变输入。'),
        ('输出与格式','Parquet和CSV按实际结果选择；打开可阅读标量CSV，不把零行GFM状态直接当失败。'),
        ('物理解与接受','优化不可行、电气不收敛和控制约束未通过分别记录，保留失败再逐项复验。')],
        '自检：根据错误位置，你会先查工具、路径、输入、求解还是接受判据？')
    teaching[74]['left'][0]=('首次复现路径','官网下载工具→启动检查→取得完整输入→运行→定位结果→切换场景，操作与目录均可复核。')
