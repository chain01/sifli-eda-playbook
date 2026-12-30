# 思澈硬件设计手册与立创 EDA 技能

从产品需求、原理图、PCB 到贴片询价的中文工作手册。适合把一块已做过的板用作下一款产品的参考，也可以直接交给 Codex 审查立创 EDA 专业版的本地工程副本。

**[113 条工程经验](skills/sifli-eda-playbook/references/lessons.md)　·　[66 条硬件检查规则](skills/sifli-eda-playbook/references/rules.md)　·　[手表改版复盘](skills/sifli-eda-playbook/references/watch.md)　·　[打样前评审表](skills/sifli-eda-playbook/assets/review.md)**

## 今天要做什么

|目标|从这里开始|希望得到的结果|
|---|---|---|
|有产品想法，准备选主控|[设计输入](skills/sifli-eda-playbook/assets/brief.md) 和 [完整料号](skills/sifli-eda-playbook/references/rules.md#订购料号)|可比较的候选、成本与待确认条件|
|把原理图画得容易读|[设计流程](skills/sifli-eda-playbook/references/design.md)、[引脚表](skills/sifli-eda-playbook/assets/pins.csv)、[电源表](skills/sifli-eda-playbook/assets/power.csv)|按功能分页，标准库器件和关联封装，能从源端一路读到负载|
|改 PCB，尽量只贴一面|[手表复盘](skills/sifli-eda-playbook/references/watch.md) 和 [装配清单样例](skills/sifli-eda-playbook/assets/assembly.csv)|板框、贴片面、钢网和关键走线的改版对比|
|手头已有工程，想让 AI 检查|[技能入口](skills/sifli-eda-playbook/SKILL.md) 和 [离线工具](skills/sifli-eda-playbook/references/tools.md)|位号和脚号级的证据、风险清单及验证办法|
|准备交付或询价|[评审表](skills/sifli-eda-playbook/assets/review.md)|已验证的范围、尚缺条件和下一步负责人|

## 可以直接复制给 AI

> 用 $sifli-eda-playbook 为方屏、蓝牙通知和电池供电的手表评估主控，不需要通话。按具体料号核电源、存储和屏接口，列出引脚分配和备选方案。标明哪些是建议，哪些必须等屏幕或电池资料确认。

> 原理图已经认可，保留连接和版式。请在副本优化 PCB，优先同面贴片。先用结构图和原生制版输出核板框，再比较两个摆位的电源回路、射频、存储和屏线。给我顶底实装数量、关键走线代价和未决项。

> 帮我检查这份工程和同版导出文件。逐脚比较原理图和 PCB，核对顶底贴片和锡膏。分开回答能否询价、能否打样，还差哪些证据。请把原始工程与检查结果留在本机。

## 安装和使用

把 [skills/sifli-eda-playbook](skills/sifli-eda-playbook) **整个文件夹**复制到 Codex 技能目录。默认位置为 `~/.codex/skills/`，自定义环境使用 `$CODEX_HOME/skills/`。保留已有的 `sifli-eda`，两者可并存。也可以直接让 Codex 阅读下载目录中的 `SKILL.md`，或单独运行脚本。

在 Windows PowerShell 中进入仓库根目录，可以用以下命令复制到新目录。若同名目录已经存在，先比较版本。

```powershell
$homeDir = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$dest = Join-Path $homeDir 'skills/sifli-eda-playbook'
if (Test-Path -LiteralPath $dest) { throw '同名技能已存在，未覆盖' }
New-Item -ItemType Directory -Force -Path (Split-Path -Parent $dest) | Out-Null
Copy-Item -LiteralPath './skills/sifli-eda-playbook' -Destination $dest -Recurse
```

**不需要原工程也能试用**　安装 Python 3.10+ 后，在仓库根目录运行以下命令。查规则、单工程解析和文件核验仅使用标准库。可选 Excel 导出依赖 XlsxWriter。

```sh
python skills/sifli-eda-playbook/scripts/eda.py rules --model SF32LB527UD6 --contains 晶体
python skills/sifli-eda-playbook/scripts/check.py --help
python -m unittest discover -s tests -v
```

## 怎样判断证据够不够

- **资料规则**　按 40 个完整料号筛查，保留 23 项资料的版本与原厂链接。适用条件与例外同看。收录内容为先前整理的资料快照，生产前需核对最新适用版本。
- **工程经验**　从 113 个参考工程、600 张原理图页和 134 份 PCB 提炼问题与检查动作。未布通的板、派生副本和仅有焊盘的资料各有参考边界。
- **手表案例**　A3 的贴片导出共 89 行，其中 55 件顶面实装、17 个预留位和 17 个裸焊盘。底面仍有触点和走线。正确分类后才能核价。
- **工具边界**　离线读取和核验指定格式。编辑、原生电气和设计规则检查仍用立创专业版。工厂能力、实物配合及电池、射频、温升等性能另行验证。

## 维护和保密

只提交脱敏的方法、规则、模板、代码和虚构测试数据。源工程、团队快照、原始库、网表、采购或装配清单、生产文件、账号及本机路径留在各自授权环境。已有本机知识库可用 `--root` 选用，仓库不含团队查询凭据。

新增经验时写清问题、适用条件、反例、验证动作及结果。规则修改以 [rules.json](skills/sifli-eda-playbook/references/rules.json) 为准，执行 `python tools/render_rules.py` 重建手册，再运行测试。提交前检查 `git diff --cached` 和文件列表，尤其是模板目录。
