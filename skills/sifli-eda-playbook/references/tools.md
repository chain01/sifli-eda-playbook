# 离线工具与立创核验

从技能目录运行，使用 Python 3.10 或以上。Windows 的 Python 启动器可用 `py -3`。把下列路径换成**同一份工作副本**的真实文件名。输入工程、导出和结果放在仓库外。中文输出为 UTF-8。

## 先用已有资料

```sh
python scripts/eda.py rules --model SF32LB527UD6 --limit 0
python scripts/eda.py rules --contains 晶体
python scripts/eda.py show "work.epro2"
python scripts/eda.py review "work.epro2"
```

`rules` 不联网，读取 [规则数据](rules.json) 内的目录。`--limit 0` 返回全部。型号匹配只忽略大小写与首尾空格。未命中型号只给通用补资料项。FPC 等专用范围请另外按关键词查。`review` 提供线索，缺少原生信息时会出现空值。

## 查某张板

`show` 先列板卡。多板文件用 `文件.epro2::序号` 明确选择。以下位号、网名和脚号都只是示范。

```sh
python scripts/eda.py pins "work.epro2::1" --ref U1 --limit 0
python scripts/eda.py pins "work.epro2::1" --contains LCD
python scripts/eda.py notes "work.epro2::1" --contains 电源
python scripts/eda.py block "work.epro2::1" --ref U1 --pins 1,2 --depth 2
python scripts/eda.py trace "work.epro2::1" --net BAT_P
python scripts/eda.py pcb "work.epro2::1" --net LCD_CLK
python scripts/eda.py diff "before.epro2::1" "after.epro2::1" --limit 0
```

|动作|解读|
|---|---|
|`pins`、`notes`|图页、器件脚号与焊盘网，另查图注和配置说明。重号、多单元和隐藏脚要人工复核|
|`block`|以指定引脚为中心看邻接的双端器件和摆位。跨器件展示拓扑，不代表两端短接|
|`trace`|按准确网名沿候选实装零欧追网，另列相邻选配。实际状态回查生产物料|
|`pcb`|看走线、过孔、端点、路径与焊盘。关注分支、铺铜和多层例外，静态算法无法判断信号质量|
|`diff`|跨版本按相同位号与脚号查变化，自动网按端点归一。改过编号时先建映射。版面说明、所有线形和装配图还须另查|

使用含 `project2.json` 与单个 `.epru` 的立创专业版导出副本。解析器按记录版本与删除标记合并数据。遇到不支持的记录、同板多份 PCB 或解析冲突时，在独立副本用原生工具核对。限可信本地输入。

**可选工作簿**　只在需要 Excel 时安装 `python -m pip install XlsxWriter`。运行 `python scripts/eda.py workbook "work.epro2::1" --out "review.xlsx"`。使用新文件名，已有文件保留。工作簿包含项目数据，请留在本地。

**已有本机设计知识库时**　通过 `--root` 明确指定含 `数据/索引.json`、`数据/工程` 和功能索引的快照根目录，也可设置 `SIFLI_EDA_HOME`。仓库不包含此快照。`find` 按关键词或完整型号查，`match` 空参先看支持的功能词，再使用返回的类别。按板号查看历史快照时用实际返回的编号。普通文件和规则查询无需知识库。

```sh
python scripts/eda.py --root "设计知识库" find --model SF32LB527UD6
python scripts/eda.py --root "设计知识库" match
```

## 从立创复核本次设计

1. 在现有客户端或已连通的 CLI 核实当前工程、文档与板卡。参考工程从授权的已保存版本导出，保留源文件与副本。编辑指定的新工程或工作副本。库升级、导入和打开旧版后比较文件变化。
2. 在同一版重新铺铜，运行原理图和 PCB 的原生检查，查看飞线和未连接，保存后重开再核，记录客户端版本。导出两份原生 JSON 网表、原始 Gerber 压缩包和全部位号的贴片坐标。分开保存原始与筛选件。
3. 从正式装配清单填写 [贴装分类](../assets/assembly.csv)，每个坐标位号一行，`贴装` 只允许 `装`、`不装`、`裸焊盘`。用实装 BOM 与裸焊盘定义复核。示例行需替换。贴片面从工程与原生坐标独立读取，分类靠人工证据。
4. 按需运行两个独立核验。成功返回 0。输入不全、格式不支持或发现差异返回 2，保留消息重新核查。两个命令都不修改工程。

```sh
python scripts/check.py nets --sch "sch.json" --pcb "pcb.json"
python scripts/check.py single --project "work.epro2" --gerber "gerber.zip" --pnp "all.csv" --plan "assembly.csv"
```

**可选的装配一致性核对**　给 `nets` 命令追加 `--plan "assembly.csv"` 时，将计划逐位号与网表 `Assembly` 和 `Add into BOM` 比较。仅适用于本手表采用的标记约定（装和 yes、不装和 no、裸焊盘和 no）。即使实装总数不变，互换两件装配状态也会提示差异。其他标记约定或多种装配版本应独立确认。省略该选项时只比较图板两份网表。

**不装位检查**　`single` 用顶面双端对称阻容的 `Pad X`、`Pad Y` 和中心对称点，匹配顶面锡膏闪孔或单轮廓区域外接矩形的中心。位号为 R 或 C 加数字，`Pins` 为 2。距离不超过 0.01 mm 计入疑似开窗。这是位置初筛，无法验证形状、面积或实际钢网。其他封装、缺少首焊盘、偏移或分窗时转人工，未匹配也不能当作已取消开窗。存在提示时仍可返回 0，须另看报告。

|核验|覆盖范围|仍需人工确认|
|---|---|---|
|`nets`|两份原生 `components` 的位号、器件、唯一标识、封装、列 BOM、装配、厂商料号、供应商编码、值及 `pinInfoMap` 脚号网名|空网与 NC、隐藏脚功能、图注、重复物理焊盘和实物。精确比对会把网名变化报为差异|
|`single` 板框|专业版 4.1.140 样本。一个有效 PCB，第 11 层唯一专用闭合直线轮廓，检查自交与折返。与 GKO 比较顶点、尺寸和面积，接受起点或绕行方向变化，每轴容差 0.001 mm|结构图和机械装配。圆弧、内槽、多轮廓、拼板及其他格式转人工|
|`single` 坐标|全量表按位号和工程一一比较顶底面与中心点，每轴容差 0.0011 mm。实装项须为顶面 SMD，同时比旋转角，容差 0.01°|吸取中心、厂商角度基准、DNP、通孔与后装项目。底面不装位会单独计数|
|`single` 锡膏|GBP 不应有绘制或闪孔，GTP 应有闪孔或闭合区域。格式白名单以外转人工|钢网实际开窗、漏开、误开、极性、散热焊盘分窗及顶面 DNP 位|

**输入口径**　Gerber ZIP 各含一份 GKO、GTP、GBP，单位 mm，绝对坐标 4.5，逐行显式 XY 与 D 码。坐标表采用 UTF-8 或带 BOM 的 UTF-16，逗号或制表符分隔。使用 `Designator`、`Layer`（T/B）、`Mid X`、`Mid Y`（带 mm）、`Rotation`、`SMD`（Yes）。工程与导出的坐标原点和轴向保持一致。显示预览的 Y 轴翻转不能直接写回贴片表。

参阅 [设计流程](design.md) 和 [手表复盘](watch.md)。工具不会登录云端、重跑原生 ERC 或 DRC，也不会验证板厂工艺和样机性能。
