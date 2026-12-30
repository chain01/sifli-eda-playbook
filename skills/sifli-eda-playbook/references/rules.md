# 思澈硬件检查规则

资料快照 2026-12-26 · 66 条检查规则 · 40 个完整料号 · 23 项资料

本页由 [rules.json](rules.json) 生成。更新数据后从仓库根目录运行 `python tools/render_rules.py`。

[选型](#选型) · [原理图](#原理图) · [布局](#布局) · [布线](#布线) · [生产](#生产) · [样机](#样机) · [订购料号](#订购料号)

- 适用对象由生产版物料清单、封装图和板版共同确定。只允许去掉料号首尾空白并统一英文大小写，禁止删除后缀或按相似名称替换。
- 先按型号查 catalog，再按 scope、parameters.only_models 和 parameters.only_packages 取交集。并逐项检查 applies 和 exception。没有使用某接口时，跳过该接口规则。
- UNLISTED 只提示补资料。芯片、模组、载板分开处理。FPC 仅由人工确认接口和排线后启用。模组载板不能继承内部芯片的筛选数值。
- mode 为设计建议或冲突待核时，不得自动判错。其余项也只供筛查。缺少 evidence_required 中的关键证据时，列为待查。禁止批量改网、删铜或改变选贴。
- 每条保留主出处和可选 also 补充出处。PDF 页码从封面按 1 起算。在线网页可能修订，生产前核实对应型号及版本，并记录差异。
- parameters 的单位写在键名。min、max 包含边界，gt、lt 不含边界。建议值与工作范围、绝对最大值、上电条件不能互换。1 mil 等于 0.0254 mm。

## 订购料号

|完整型号|检查范围|封装|出处|
|---|---|---|---|
|SF32LB52-MOD-1-N16R8|M52|模组，按底部焊盘图|[D5203 · V0.3 · PDF 第 7 页，表 1-1](https://downloads.sifli.com/user%20manual/DS5203-SF32LB52-MOD-1%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p3.pdf#page=7)|
|SF32LB520U36|52-BAT|QFN68L|[D5201 · V2.5.5 · PDF 第 59 页，表 5-7](https://downloads.sifli.com/docs/Datasheet/SF32LB52x/DS5201-SF32LB52x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V2p5p5.pdf#page=59)|
|SF32LB523LUB6|52-BAT|QFN68L|[D5201 · V2.5.5 · PDF 第 59 页，表 5-7](https://downloads.sifli.com/docs/Datasheet/SF32LB52x/DS5201-SF32LB52x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V2p5p5.pdf#page=59)|
|SF32LB523UB6|52-BAT|QFN68L|[D5201 · V2.5.5 · PDF 第 59 页，表 5-7](https://downloads.sifli.com/docs/Datasheet/SF32LB52x/DS5201-SF32LB52x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V2p5p5.pdf#page=59)|
|SF32LB525UC6|52-BAT|QFN68L|[D5201 · V2.5.5 · PDF 第 59 页，表 5-7](https://downloads.sifli.com/docs/Datasheet/SF32LB52x/DS5201-SF32LB52x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V2p5p5.pdf#page=59)|
|SF32LB527UD6|52-BAT|QFN68L|[D5201 · V2.5.5 · PDF 第 59 页，表 5-7](https://downloads.sifli.com/docs/Datasheet/SF32LB52x/DS5201-SF32LB52x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V2p5p5.pdf#page=59)|
|SF32LB52BU36|52-3V3|QFN68L|[D5202 · V0.2.6 · PDF 第 59 页，表 5-7](https://downloads.sifli.com/docs/Datasheet/SF32LB52X/DS5202-SF32LB52X-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p6.pdf#page=59)|
|SF32LB52BU56|52-3V3|QFN68L|[D5202 · V0.2.6 · PDF 第 59 页，表 5-7](https://downloads.sifli.com/docs/Datasheet/SF32LB52X/DS5202-SF32LB52X-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p6.pdf#page=59)|
|SF32LB52DUB6|52-1V8|QFN68L|[D5202 · V0.2.6 · PDF 第 59 页，表 5-7](https://downloads.sifli.com/docs/Datasheet/SF32LB52X/DS5202-SF32LB52X-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p6.pdf#page=59)|
|SF32LB52EUB6|52-3V3|QFN68L|[D5202 · V0.2.6 · PDF 第 59 页，表 5-7](https://downloads.sifli.com/docs/Datasheet/SF32LB52X/DS5202-SF32LB52X-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p6.pdf#page=59)|
|SF32LB52GUC6|52-3V3|QFN68L|[D5202 · V0.2.6 · PDF 第 59 页，表 5-7](https://downloads.sifli.com/docs/Datasheet/SF32LB52X/DS5202-SF32LB52X-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p6.pdf#page=59)|
|SF32LB52JUD6|52-3V3|QFN68L|[D5202 · V0.2.6 · PDF 第 59 页，表 5-7](https://downloads.sifli.com/docs/Datasheet/SF32LB52X/DS5202-SF32LB52X-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p6.pdf#page=59)|
|SF32LB551U4O5|55-Q|QFN68L|[D5501 · V1.7.2 · PDF 第 78 页，表 5-6](https://downloads.sifli.com/docs/Datasheet/sf32lb55/DS5501-SF32LB55x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p7p2.pdf#page=78)|
|SF32LB555V436|55-B|BGA145|[D5501 · V1.7.2 · PDF 第 78 页，表 5-6](https://downloads.sifli.com/docs/Datasheet/sf32lb55/DS5501-SF32LB55x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p7p2.pdf#page=78)|
|SF32LB555V4O6|55-B|BGA145|[D5501 · V1.7.2 · PDF 第 78 页，表 5-6](https://downloads.sifli.com/docs/Datasheet/sf32lb55/DS5501-SF32LB55x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p7p2.pdf#page=78)|
|SF32LB557VD3A6|55-B|BGA169|[D5501 · V1.7.2 · PDF 第 78 页，表 5-6](https://downloads.sifli.com/docs/Datasheet/sf32lb55/DS5501-SF32LB55x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p7p2.pdf#page=78)|
|SF32LB56-MOD-A128R12N1|M56|模组，按底部焊盘图|[D5602 · V0.3 · PDF 第 7 页，表 1-1](https://downloads.sifli.com/user%20manual/DS5602-SF32LB56-MOD%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p3.pdf#page=7)|
|SF32LB56-MOD-D128R12N1|M56|模组，按底部焊盘图|[D5602 · V0.3 · PDF 第 7 页，表 1-1](https://downloads.sifli.com/user%20manual/DS5602-SF32LB56-MOD%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p3.pdf#page=7)|
|SF32LB56-MOD-N16R12N1|M56|模组，按底部焊盘图|[D5602 · V0.3 · PDF 第 7 页，表 1-1](https://downloads.sifli.com/user%20manual/DS5602-SF32LB56-MOD%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p3.pdf#page=7)|
|SF32LB560UNN26|56-U|QFN68L|[D5601 · V1.9.4 · PDF 第 81 页，表 5-8](https://downloads.sifli.com/docs/Datasheet/sf32lb56/DS5601-SF32LB56x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p9p4.pdf#page=81)|
|SF32LB561UBN26|56-U|QFN68L|[D5601 · V1.9.4 · PDF 第 81 页，表 5-8](https://downloads.sifli.com/docs/Datasheet/sf32lb56/DS5601-SF32LB56x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p9p4.pdf#page=81)|
|SF32LB563UCN26|56-U|QFN68L|[D5601 · V1.9.4 · PDF 第 81 页，表 5-8](https://downloads.sifli.com/docs/Datasheet/sf32lb56/DS5601-SF32LB56x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p9p4.pdf#page=81)|
|SF32LB566VCB36|56-V|WBBGA175|[D5601 · V1.9.4 · PDF 第 81 页，表 5-8](https://downloads.sifli.com/docs/Datasheet/sf32lb56/DS5601-SF32LB56x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p9p4.pdf#page=81)|
|SF32LB567VND36|56-V|WBBGA175|[D5601 · V1.9.4 · PDF 第 81 页，表 5-8](https://downloads.sifli.com/docs/Datasheet/sf32lb56/DS5601-SF32LB56x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p9p4.pdf#page=81)|
|SF32LB56WUND26|56-U|QFN68L|[D5601 · V1.9.4 · PDF 第 81 页，表 5-8](https://downloads.sifli.com/docs/Datasheet/sf32lb56/DS5601-SF32LB56x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p9p4.pdf#page=81)|
|SF32LB570VN7N6|57-BAT|BGA112|[D5701 · V0.2.3 · PDF 第 83 页，表 6-1](https://downloads.sifli.com/docs/Datasheet/57x/DS5701-SF32LB57x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p3.pdf#page=83)|
|SF32LB573UB7N6|57-BAT|QFN68|[D5701 · V0.2.3 · PDF 第 83 页，表 6-1](https://downloads.sifli.com/docs/Datasheet/57x/DS5701-SF32LB57x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p3.pdf#page=83)|
|SF32LB575UCNN6|57-BAT|QFN68|[D5701 · V0.2.3 · PDF 第 83 页，表 6-1](https://downloads.sifli.com/docs/Datasheet/57x/DS5701-SF32LB57x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p3.pdf#page=83)|
|SF32LB577UDNN6|57-BAT|QFN68|[D5701 · V0.2.3 · PDF 第 83 页，表 6-1](https://downloads.sifli.com/docs/Datasheet/57x/DS5701-SF32LB57x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p3.pdf#page=83)|
|SF32LB57EYBBN6|57-3V3|QFN80|[D5702 · V0.2.3 · PDF 第 83 页，表 6-1](https://downloads.sifli.com/docs/Datasheet/57X/DS5702-SF32LB57X-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p3.pdf#page=83)|
|SF32LB57GVD776|57-3V3|BGA112|[D5702 · V0.2.3 · PDF 第 83 页，表 6-1](https://downloads.sifli.com/docs/Datasheet/57X/DS5702-SF32LB57X-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p3.pdf#page=83)|
|SF32LB57GYD7N6|57-3V3|QFN80|[D5702 · V0.2.3 · PDF 第 83 页，表 6-1](https://downloads.sifli.com/docs/Datasheet/57X/DS5702-SF32LB57X-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p3.pdf#page=83)|
|SF32LB57ZUN3N6|57-3V3|QFN68|[D5702 · V0.2.3 · PDF 第 83 页，表 6-1](https://downloads.sifli.com/docs/Datasheet/57X/DS5702-SF32LB57X-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p3.pdf#page=83)|
|SF32LB58-MOD-A128R32N1|M58|模组，按底部焊盘图|[D5802 · V0.1 · PDF 第 7 页，表 1-1](https://downloads.sifli.com/user%20manual/DS5802-SF32LB58-MOD%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p1.pdf#page=7)|
|SF32LB58-MOD-E4R32N1|M58|模组，按底部焊盘图|[D5802 · V0.1 · PDF 第 7 页，表 1-1](https://downloads.sifli.com/user%20manual/DS5802-SF32LB58-MOD%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p1.pdf#page=7)|
|SF32LB58-MOD-N16R32N1|M58|模组，按底部焊盘图|[D5802 · V0.1 · PDF 第 7 页，表 1-1](https://downloads.sifli.com/user%20manual/DS5802-SF32LB58-MOD%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p1.pdf#page=7)|
|SF32LB583VCC36|58-V|BGA256|[D5801 · V1.8.9 · PDF 第 88 页，表 5-8](https://downloads.sifli.com/docs/Datasheet/sf32lb58/DS5801-SF32LB58x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p8p9.pdf#page=88)|
|SF32LB585V5E56|58-V|BGA256|[D5801 · V1.8.9 · PDF 第 88 页，表 5-8](https://downloads.sifli.com/docs/Datasheet/sf32lb58/DS5801-SF32LB58x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p8p9.pdf#page=88)|
|SF32LB586VDD36|58-V|BGA256|[D5801 · V1.8.9 · PDF 第 88 页，表 5-8](https://downloads.sifli.com/docs/Datasheet/sf32lb58/DS5801-SF32LB58x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p8p9.pdf#page=88)|
|SF32LB587VEE56|58-V|BGA256|[D5801 · V1.8.9 · PDF 第 88 页，表 5-8](https://downloads.sifli.com/docs/Datasheet/sf32lb58/DS5801-SF32LB58x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p8p9.pdf#page=88)|

## 范围代号

- `52-BAT` 52 锂电，QFN68L
- `52-3V3` 52 外供 3.3 V，QFN68L
- `52-1V8` 52 外供 1.8 V，QFN68L
- `55-Q` 55 QFN68L
- `55-B` 55 BGA145 或 BGA169
- `56-U` 56 U，QFN68L
- `56-V` 56 V，WBBGA175
- `57-BAT` 57 锂电
- `57-3V3` 57 外供 3.3 V
- `58-V` 58 BGA256
- `M52` 52-MOD-1 载板
- `M56` 56-MOD 载板
- `M58` 58-MOD 载板
- `FPC` 屏转接板或排线，需两端实物确认
- `UNLISTED` 身份未核准或未找到对应公开规格书

## 选型

### ID-01 先确认实际订购料号

**人工确认** · 52-BAT / 52-3V3 / 52-1V8 / 55-Q / 55-B / 56-U / 56-V / 57-BAT / 57-3V3 / 58-V / M52 / M56 / M58 / UNLISTED

任何思澈主控或模组，包括空白型号、替代料与多板项目。

用同一板版、同一位号的生产物料清单核对原理图型号、符号名、PCB 器件库、焊盘和装配选项。以精确料号查本表，单独验证脚位。

> **例外与边界**　缩写、工程名、相似封装和近似字符都不够。未命中只请求原厂资料，不能自动替换。

**应留证据**　板版和位号、实装料号、原理图符号、PCB 封装与脚位、对应版订购表

**资料**　[INDEX · 网页未标版号，2026-12-26 查阅 · 产品资料汇总](https://wiki.sifli.com/docs/product-index.html#id1) · [ORDER · 网页未标版号，2026-12-26 查阅 · 芯片型号指南及各系列选型表](https://www.sifli.com/zh/products/chips/guide) · [D5601 · V1.9.4 · PDF 第 59 页，表 5-2，56 的 QFN68L 第 19、23 脚](https://downloads.sifli.com/docs/Datasheet/sf32lb56/DS5601-SF32LB56x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p9p4.pdf#page=59) · [D5202 · V0.2.6 · PDF 第 56 页，表 5-3，52X 的 QFN68L 第 19、23 脚](https://downloads.sifli.com/docs/Datasheet/SF32LB52X/DS5202-SF32LB52X-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p6.pdf#page=56)

### ID-02 区分芯片、模组和载板

**连接核对** · 52-BAT / 52-3V3 / 52-1V8 / 55-Q / 55-B / 56-U / 56-V / 57-BAT / 57-3V3 / 58-V / M52 / M56 / M58 / UNLISTED

电路里既有模块引脚又有芯片名，或只见屏板、烧录板与连接器。

先确定被审对象。载板查模组边界管脚、天线和电源。模组内部设计另按其内部实际芯片和外围核对。

> **例外与边界**　未提供内部原理图时，不跨模块假设通路。转接板不可继承主控内核电源规则。

**应留证据**　器件定义与外形图、模组管脚表、连接器端点图

**资料**　[MSEL · 网页未标版号，2026-12-26 查阅 · 模组型号指南](https://wiki.sifli.com/silicon/%E6%A8%A1%E7%BB%84%E5%9E%8B%E5%8F%B7%E6%8C%87%E5%8D%97.html#id1) · [D5203 · V0.3 · PDF 第 10 页，表 3-1](https://downloads.sifli.com/user%20manual/DS5203-SF32LB52-MOD-1%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p3.pdf#page=10) · [D5602 · V0.3 · PDF 第 10 页，表 3-1](https://downloads.sifli.com/user%20manual/DS5602-SF32LB56-MOD%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p3.pdf#page=10) · [D5802 · V0.1 · PDF 第 10 页，表 3-1](https://downloads.sifli.com/user%20manual/DS5802-SF32LB58-MOD%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p1.pdf#page=10)

### ID-03 同封装也要核供电版本

**人工确认** · 57-BAT / 57-3V3

更换 57 芯片或使用兼容板。

先分锂电与外供 3.3 V 两版，再查封装和合封存储，逐脚比对电源、模拟与复用脚。

> **例外与边界**　两个供电系列引脚不兼容。不能用 U、Y、V 或工程名中的 H、L 推算电源。

**应留证据**　完整订货号、封装顶视图、两版脚位差异、选贴表

**资料**　[ORDER · 网页未标版号，2026-12-26 查阅 · SF32LB57x/X 系列](https://www.sifli.com/zh/products/chips/guide) · [H57 · V0.0.2 2026-11 · 1.1.芯片型号命名](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id2) · [D5701 · V0.2.3 · PDF 第 83 页，表 6-1](https://downloads.sifli.com/docs/Datasheet/57x/DS5701-SF32LB57x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p3.pdf#page=83) · [D5702 · V0.2.3 · PDF 第 83 页，表 6-1](https://downloads.sifli.com/docs/Datasheet/57X/DS5702-SF32LB57X-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p3.pdf#page=83)

### ID-04 557 的订货拼写需核准

**冲突待核** · 55-B / UNLISTED

遇到 SF32LB557VD3A6 或 SF32LB557V3DA6。

仅限型号 SF32LB557VD3A6、SF32LB557V3DA6

把芯片丝印或采购标签发给原厂核对。规格书订购表列 VD3A6，网页选型表列 V3DA6。

> **例外与边界**　不能据相同球数、存储描述或近似拼写合并料号。

**应留证据**　采购料号、丝印、正式料号或勘误

**资料**　[D5501 · V1.7.2 · PDF 第 78 页，表 5-6](https://downloads.sifli.com/docs/Datasheet/sf32lb55/DS5501-SF32LB55x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p7p2.pdf#page=78) · [ORDER · 网页未标版号，2026-12-26 查阅 · SF32LB55x 型号表](https://www.sifli.com/zh/products/chips/guide)

### P57-07 先问亏电插线后是否要立刻亮屏

**人工确认** · 57-BAT

有充电或边充边用需求的锂电产品。

若要求深度亏电插线即亮，优先评估带电源路径管理的外充方案。检查过压保护、开机瞬态及系统与电芯的分流。

> **例外与边界**　普通样机已能充电不能代替最差电芯、温度、热设计和故障验证。充电参数由工程师按电芯及器件规格复核。

**应留证据**　产品亮屏时限、充电路径、电芯和充电芯片规格、供电波形及温升

**资料**　[H57 · V0.0.2 2026-11 · §4.2.1 第 52–57 项](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id51) · [H57 · V0.0.2 2026-11 · 2.1.6.电池及充电控制](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id7)

### FAB-01 先核 QFN 的扇出和板厂能力

**设计建议** · 52-BAT / 52-3V3 / 52-1V8 / 56-U / 57-BAT / 57-3V3

52、56U 和 57 的 QFN。

仅限封装 QFN68L、QFN68、QFN80

原厂推荐四层通孔板。逐一核封装图、焊盘、钢网、中心焊盘接地和出线间距。优先给时钟和射频保留参考地。

> **例外与边界**　四层是建议，需核实际扇出与制造能力。芯片可双面摆件不等于可以采用两层铜板。

**应留证据**　型号和封装图、厂商线距孔径、层叠、焊盘钢网图

**资料**　[H52B · V0.0.1 2024-10 · PCB叠层设计](https://wiki.sifli.com/hardware/SF32LB520-3-5-7-HW-Application.html#id31) · [H52X · V0.0.1 2024-10 · PCB叠层设计](https://wiki.sifli.com/hardware/SF32LB52B-E-G-J-HW-Application.html#id28) · [H56U · V0.0.1 草案 2025-03 · PCB 叠层设计](https://wiki.sifli.com/hardware/SF32LB56xU-HW-Application.html#id31) · [H57 · V0.0.2 2026-11 · 3.1.2.叠层设计](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id34) · [H57 · V0.0.2 2026-11 · 3.1.1.封装设计](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id33) · [H57 · V0.0.2 2026-11 · 3.1.3.通用设计规则](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id35) · [H57 · V0.0.2 2026-11 · 3.1.4.走线扇出](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id36)

### FAB-02 55 按球数区分布板工艺

**设计建议** · 55-Q / 55-B

55 已核实的 QFN68L、BGA145 或 BGA169。

前两者指南推荐四层通孔，BGA169 推荐一阶 HDI。结合厂商的孔、盘和最小扇出间距复核。

> **例外与边界**　未列入本库的旧封装先回查当期文件。不能由外形尺寸推断球数。

**应留证据**　订货型号、封装图、球数与间距、厂商工艺单

**资料**　[H55 · V0.7 2024-06-26 · PCB叠层设计](https://wiki.sifli.com/hardware/SF32LB55x-HW-Application.html#id27) · [D5501 · V1.7.2 · PDF 第 78 页，表 5-6](https://downloads.sifli.com/docs/Datasheet/sf32lb55/DS5501-SF32LB55x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p7p2.pdf#page=78)

### FAB-03 56V 和 58 早期指南限制了工艺

**人工确认** · 56-V / 58-V

56V 的 WBBGA175 或 58 的 BGA256 裸芯片。

两份指南均要求 HDI，58 推荐 6HDI-2。立项时就让板厂验证扇出并报价。

> **例外与边界**　两份指南有草案标记。实际工艺若不同，请原厂结合新版本封装图确认。此限制不直接用于模组载板。

**应留证据**　精确型号、球阵、层叠、盲孔能力和原厂确认

**资料**　[H56V · V0.0.1 草案 2022-09 · PCB 叠层设计](https://wiki.sifli.com/hardware/SF32LB56xV-HW-Application.html#id29) · [H58 · V0.0.1 草案 2025-01 · PCB叠层设计](https://wiki.sifli.com/hardware/SF32LB58x-HW-Application.html#id26)

### FAB-04 57 BGA112 确认层数和扇出

**定量初筛** · 57-BAT / 57-3V3

57 的 BGA112 裸芯片。

仅限封装 BGA112

按至少四层复核，可选择一阶 HDI。先检查 0.4 mm 球距区域的焊盘、过孔和回流空间。

> **例外与边界**　层数只能筛掉明显不适用的板，不能证明扇出可生产或信号质量合格。

**应留证据**　封装和球距、物理铜层数、板厂工艺、局部扇出图

**资料**　[H57 · V0.0.2 2026-11 · 3.1.2.叠层设计](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id34) · [H57 · V0.0.2 2026-11 · 3.1.1.封装设计](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id33) · [H57 · V0.0.2 2026-11 · 3.1.3.通用设计规则](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id35)


## 原理图

### P52-01 脚名 VDD18_VOUT 不足以决定怎么接

**连接核对** · 52-BAT

DS5201 的 QFN68L 锂电芯片。

仅限型号 SF32LB520U36、SF32LB523UB6、SF32LB525UC6、SF32LB527UD6

核对 23 脚。520U36 依指南用 VDD33_VOUT1 外供且关闭该内部 LDO。523UB6、525UC6、527UD6 由芯片内部供电并外接电容。

> **例外与边界**　523LUB6 等具体衍生型号先核实专属资料。不能迁移到外供版 VDD_SIP 或模组。

**应留证据**　完整料号、23 脚电路、上电初始化配置、装配表

**资料**　[D5201 · V2.5.5 · PDF 第 56 页，表 5-3 脚注](https://downloads.sifli.com/docs/Datasheet/SF32LB52x/DS5201-SF32LB52x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V2p5p5.pdf#page=56) · [H52B · V0.0.1 2024-10 · 处理器供电要求](https://wiki.sifli.com/hardware/SF32LB520-3-5-7-HW-Application.html#id7) · [H52B · V0.0.1 2024-10 · 启动存储介质电源控制](https://wiki.sifli.com/hardware/SF32LB520-3-5-7-HW-Application.html#id20)

### P52-02 52 外供版分三项查电源

**连接核对** · 52-3V3 / 52-1V8

外供版 QFN68L。

分别核对 PVDD、VDDIOA 与 3.3 V 模拟域。52DUB6 的 PVDD 标称 1.8 V。表 5-7 的其余五款标称 3.3 V。

> **例外与边界**　不要让 D 款直接套用 3.3 V 版 PVDD。第 4 章总区间须结合订购表。

**应留证据**　订购表、19 脚和 21 脚网络、各模拟供电脚、外围输入电平

**资料**　[D5202 · V0.2.6 · PDF 第 59 页，表 5-7](https://downloads.sifli.com/docs/Datasheet/SF32LB52X/DS5202-SF32LB52X-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p6.pdf#page=59) · [D5202 · V0.2.6 · PDF 第 38 页，表 4-1](https://downloads.sifli.com/docs/Datasheet/SF32LB52X/DS5202-SF32LB52X-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p6.pdf#page=38) · [D5202 · V0.2.6 · PDF 第 56 页，表 5-3](https://downloads.sifli.com/docs/Datasheet/SF32LB52X/DS5202-SF32LB52X-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p6.pdf#page=56)

### P52-03 52 的 23 脚必须按存储版本分支

**连接核对** · 52-3V3 / 52-1V8

外供版 QFN68L，电路涉及 VDD_SIP。

按实际型号追踪 23 脚电压来源。BU36 允许 1.8 或 3.3 V 外供，BU56 为 3.3 V 外供，DUB6 为 1.8 V 外供，EUB6/GUC6/JUD6 按内部 LDO 核对。

> **例外与边界**　内供方案一旦发现经 0 Ω 接外部电源，先查选贴和工作模式，不能仅凭通用符号或 BOM 勾选判错。

**应留证据**　精确型号、23 脚全路径、0 Ω 装配状态、供电时序

**资料**　[H52X · V0.0.1 2024-10 · 处理器供电要求](https://wiki.sifli.com/hardware/SF32LB52B-E-G-J-HW-Application.html#id7) · [D5202 · V0.2.6 · PDF 第 56 页，表 5-3](https://downloads.sifli.com/docs/Datasheet/SF32LB52X/DS5202-SF32LB52X-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p6.pdf#page=56) · [D5202 · V0.2.6 · PDF 第 59 页，表 5-7](https://downloads.sifli.com/docs/Datasheet/SF32LB52X/DS5202-SF32LB52X-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p6.pdf#page=59)

### P52-04 锂电供电分工作条件与开机条件

**人工确认** · 52-BAT

采用 DS5201 芯片的实际电池、恒压供电或片内充电路径。

按表 4-1 分别核对 VCC 和 VBUS。恒压供电另看指南要求，测最低电压下冷启动和充电压降。

> **例外与边界**　额定范围不能替代启动验证。电池安全及充电电流须结合电芯规格和原厂审查。

**应留证据**　供电模式、芯片端电压、冷启动和带载实测、电池规格

**资料**　[D5201 · V2.5.5 · PDF 第 39 页，表 4-1](https://downloads.sifli.com/docs/Datasheet/SF32LB52x/DS5201-SF32LB52x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V2p5p5.pdf#page=39) · [H52B · V0.0.1 2024-10 · 处理器供电要求](https://wiki.sifli.com/hardware/SF32LB520-3-5-7-HW-Application.html#id7) · [H52B · V0.0.1 2024-10 · 内部充电管理模块及集成LDO使用注意事项](https://wiki.sifli.com/hardware/SF32LB520-3-5-7-HW-Application.html#ldo)

### P55-01 55 的上电和复位分封装

**连接核对** · 55-Q / 55-B

55 上电、复位或替换主控。

有 VDD2 的封装与 VDD1 同步上电。RSTN 上拉到 VDD1 域并核对 0.1 µF 对地延时电容。

> **例外与边界**　551U4O5 没有 VDD2。不能把另一系列的 PA34 按键输入当作 RSTN。

**应留证据**　实际封装、VDD1 与 VDD2 波形、复位电路和波形

**资料**　[H55 · V0.7 2024-06-26 · 上电时序和复位](https://wiki.sifli.com/hardware/SF32LB55x-HW-Application.html#id8) · [D5501 · V1.7.2 · PDF 第 77 页，表 5-5](https://downloads.sifli.com/docs/Datasheet/sf32lb55/DS5501-SF32LB55x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p7p2.pdf#page=77)

### P55-02 55 合封存储供电

**连接核对** · 55-Q / 55-B

VDD_SIP 或其供电开关。

按 1.8 V 存储域查供电和近端电容。使用开关时核对 PA58 使能方向。

> **例外与边界**　未引出的引脚和常供电版本须另行核对。不能照搬 52、57 的 PA21。

**应留证据**　供电原理图、封装脚位、使能真值表

**资料**　[H55 · V0.7 2024-06-26 · 供电要求](https://wiki.sifli.com/hardware/SF32LB55x-HW-Application.html#id7) · [H55 · V0.7 2024-06-26 · QSPI Nor/Nand Flash和PSRAM接口](https://wiki.sifli.com/hardware/SF32LB55x-HW-Application.html#qspi-nor-nand-flashpsram) · [D5501 · V1.7.2 · PDF 第 77 页，表 5-5](https://downloads.sifli.com/docs/Datasheet/sf32lb55/DS5501-SF32LB55x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p7p2.pdf#page=77)

### P56-01 56U 的存储供电可能与 GPIO 共用

**连接核对** · 56-U

560UNN26、561UBN26 或 563UCN26。

仅限型号 SF32LB560UNN26、SF32LB561UBN26、SF32LB563UCN26

查 6、18、25、27 脚。561/563 与 560 的 VDDIO3、VDDIO4 合并关系不同。PA06–PA11 总线的对端电压要跟随 VDDIO3。

> **例外与边界**　指南和数据手册对 PA05 的归属表述不同，请按实际芯片核实。56W 需另查适用脚表，不沿用 560。

**应留证据**　U 版精确料号、管脚表及封装、Flash 或 SDIO 电压、上电顺序

**资料**　[D5601 · V1.9.4 · PDF 第 76 页，表 5-4](https://downloads.sifli.com/docs/Datasheet/sf32lb56/DS5601-SF32LB56x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p9p4.pdf#page=76) · [D5601 · V1.9.4 · PDF 第 77 页，表 5-4 脚注](https://downloads.sifli.com/docs/Datasheet/sf32lb56/DS5601-SF32LB56x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p9p4.pdf#page=77) · [D5601 · V1.9.4 · PDF 第 24 页，图 1-6](https://downloads.sifli.com/docs/Datasheet/sf32lb56/DS5601-SF32LB56x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p9p4.pdf#page=24) · [H56U · V0.0.1 草案 2025-03 · 处理器供电要求](https://wiki.sifli.com/hardware/SF32LB56xU-HW-Application.html#id8) · [H56U · V0.0.1 草案 2025-03 · SF32LB56xU外接存储器](https://wiki.sifli.com/hardware/SF32LB56xU-HW-Application.html#id22)

### P56-02 56V 的多路 IO 电源分开核对

**连接核对** · 56-V

566VCB36 或 567VND36。

按 VDDIOA2 管 PA00–11、VDDIOA 管其余 PA、VDDIOB 管 PB 追踪。逐个查 VDDIOSA/B/C。

> **例外与边界**　进入 Hibernate 前后分别核对存储供电及保持策略。U 版的电源合并方式不适用。

**应留证据**　L6/L8/J10 管脚、H1/H2/R10 管脚、失电状态表

**资料**　[D5601 · V1.9.4 · PDF 第 76 页，表 5-4](https://downloads.sifli.com/docs/Datasheet/sf32lb56/DS5601-SF32LB56x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p9p4.pdf#page=76) · [H56V · V0.0.1 草案 2022-09 · 处理器供电要求](https://wiki.sifli.com/hardware/SF32LB56xV-HW-Application.html#id8) · [H56V · V0.0.1 草案 2022-09 · 处理器工作模式及唤醒源](https://wiki.sifli.com/hardware/SF32LB56xV-HW-Application.html#id13)

### P56-03 56 主电源的并联电容

**设计建议** · 56-U / 56-V

56U 或 56V 裸片 PVDD。

核对 PVDD 管脚附近的 10 µF 与 0.1 µF 两颗电容，并追踪它们至主地的路径。

> **例外与边界**　同名网上远处的储能电容不能证明已就近去耦。载板按模组外部供电要求。

**应留证据**　网络与位号、BOM 值、焊盘距离和接地过孔

**资料**　[H56U · V0.0.1 草案 2025-03 · 处理器供电要求](https://wiki.sifli.com/hardware/SF32LB56xU-HW-Application.html#id8) · [H56V · V0.0.1 草案 2022-09 · 处理器供电要求](https://wiki.sifli.com/hardware/SF32LB56xV-HW-Application.html#id8)

### P58-01 58 的电源、复位和模拟域

**连接核对** · 58-V

58 BGA256。

分别查 PVDD_PMU1/2、VDDIOSA/B/C、AVDD33_USB 和 VDDIOA2。RSTN 上拉至 PVDD1 域并复核对地电容。

> **例外与边界**　按每个电源域的表值核对，不能按整个芯片宽泛的电压区间做统一供电。

**应留证据**　电源树、复位时序、B2 与 B3 焊球、USB 和存储电源

**资料**　[D5801 · V1.8.9 · PDF 第 52 页，表 4-4](https://downloads.sifli.com/docs/Datasheet/sf32lb58/DS5801-SF32LB58x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p8p9.pdf#page=52) · [D5801 · V1.8.9 · PDF 第 82 页，表 5-4](https://downloads.sifli.com/docs/Datasheet/sf32lb58/DS5801-SF32LB58x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p8p9.pdf#page=82) · [H58 · V0.0.1 草案 2025-01 · 上电时序和复位](https://wiki.sifli.com/hardware/SF32LB58x-HW-Application.html#id6)

### P57-01 先辨明 57 的电源脚

**连接核对** · 57-BAT / 57-3V3

57 电源输入与对应电压采样。

按完整型号和封装查 VCC 或 PVDD。电池款单列 VBUS、VBAT、VSYS。3.3 V 款的 VBATS 是检测端。

> **例外与边界**　不能把 VBATS 当供电。3.3 V 版以 DS5702 表 4-1 的 PVDD 条件核对，指南自查表第 9 项下限与其不同。电池版的开机及带载条件另核。

**应留证据**　器件订货号、脚位表、实际供电模式、开机与低电实测

**资料**　[D5701 · V0.2.3 · PDF 第 38 页，表 4-1](https://downloads.sifli.com/docs/Datasheet/57x/DS5701-SF32LB57x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p3.pdf#page=38) · [D5702 · V0.2.3 · PDF 第 37 页，表 4-1](https://downloads.sifli.com/docs/Datasheet/57X/DS5702-SF32LB57X-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p3.pdf#page=37) · [H57 · V0.0.2 2026-11 · 2.1.电源](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id5) · [H57 · V0.0.2 2026-11 · §4.2.1 第 1–10 项](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id51) · [TEST57 · 网页未标版号，2026-12-26 查阅 · 一、基本介绍](https://wiki.sifli.com/self-check/SF32LB57x-HW-Self-Check.html#id1)

### P57-02 57 内核滤波电容分开查

**定量初筛** · 57-BAT / 57-3V3

57 裸片，已确认版本及引脚。

按脚查 VDD_VOUT1、VDD_VOUT2、VDD_RET、VDD_RTC 和 BUCK_FB 的近端对地电容，记录容量、耐压和位号。

> **例外与边界**　V0.0.2 更改了 VDD_VOUT1。老工程先核版次，不据此认定旧板故障。VDD33_VOUT1 是另一条电源。

**应留证据**　原理图引脚到电容、BOM 标称与额定电压、装配选项、近端摆放

**资料**　[H57 · V0.0.2 2026-11 · §4.2.1 第 30–34 项](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id51) · [H57 · V0.0.2 2026-11 · 2026-11 修订记录](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id70)

### P57-03 电容总量按供电域分别求和

**定量初筛** · 57-BAT

锂电 57 裸片，已确定选贴与供电开关状态。

VSYS 与 VDD33_VOUT1 各查近脚 2.2 µF、6.3 V，然后分域追到各支路，分别比较对地电容总和与 9.6 µF。

> **例外与边界**　第 25 项标题为 VDD33_VOUT2，正文写 VDD33_VOUT1。第二路只列待核。不能把内核电源并入总和。

**应留证据**　近端电容位号、跨页同网、0 Ω 及磁珠、开关状态、全部支路容值与公差

**资料**　[H57 · V0.0.2 2026-11 · §4.2.1 第 23–25、31 项](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id51)

### P57-04 传感器供电的两处说明不一致

**冲突待核** · 57-BAT

锂电 57，存在外接负载。

§2.1.7 的示例允许 VDD33_VOUT1 带传感器，§4.2.1 第 5 项仅列存储与音频。复核实际负载、软启动与稳态电流，并向原厂确认具体型号的适用条件。

> **例外与边界**　查实装选贴，不按 BOM 勾选推断实物。文档有分歧时不直接判错，也不自动换轨。

**应留证据**　实际贴装清单、供电树和负载、上电波形、对应版原厂确认

**资料**　[H57 · V0.0.2 2026-11 · §2.1.7 图 2-1-7-1](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id10) · [H57 · V0.0.2 2026-11 · §4.2.1 第 4～8 项，重点看第 5 项对 VDD33_VOUT1 的限制](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id51) · [H57 · V0.0.2 2026-11 · 2.1.3.BGA112 封装芯片供电要求](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#bga112) · [TEST57 · 网页未标版号，2026-12-26 查阅 · 一、基本介绍](https://wiki.sifli.com/self-check/SF32LB57x-HW-Self-Check.html#id1)

### P57-05 570V 的合封存储分两组供电

**连接核对** · 57-BAT

仅已确认的 SF32LB570VN7N6，BGA112。

仅限型号 SF32LB570VN7N6

先查订购表和选型表，MPI2 合封 NOR。J5 的 VDDIOSB 核对 3.3 V，J6 的 VDDIOSA 核对 1.8 V。列出每颗选配跳线的两端。

> **例外与边界**　同封装其他型号须重查，尤其 MPI2 对应 PSRAM 时。互斥选贴选错会改变电源连接。

**应留证据**　生产 BOM、完整芯片订货号、J5 与 J6 通路、替代料及选贴矩阵

**资料**　[D5701 · V0.2.3 · PDF 第 63 页，表 5-5](https://downloads.sifli.com/docs/Datasheet/57x/DS5701-SF32LB57x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p3.pdf#page=63) · [D5701 · V0.2.3 · PDF 第 64 页，表 5-5 注 1](https://downloads.sifli.com/docs/Datasheet/57x/DS5701-SF32LB57x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p3.pdf#page=64) · [D5701 · V0.2.3 · PDF 第 83 页，表 6-1](https://downloads.sifli.com/docs/Datasheet/57x/DS5701-SF32LB57x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p3.pdf#page=83) · [ORDER · 网页未标版号，2026-12-26 查阅 · SF32LB57x 锂电池供电选型表](https://www.sifli.com/zh/products/chips/guide#lb57) · [H57 · V0.0.2 2026-11 · 2.1.3.BGA112 封装芯片供电要求](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#bga112)

### P57-06 57 外供版须逐个确认存储 IO 电压

**连接核对** · 57-3V3

57 外供版 QFN80 或 BGA112 带 VDDIOSB 的型号。

仅限封装 QFN80、BGA112

查 MPI2、MPI3 的合封配置。QFN80 的 6 脚，57EYBBN6 因 MPI2 为 PSRAM 接 VDD18_VOUT，57GYD7N6 因 MPI2 为 NOR 外供 3.3 V。BGA112 的 57GVD776 两路均为 NOR，J5 外供 3.3 V。

> **例外与边界**　QFN68 的脚表不同。两路存储配置、脚注或版本不明时先查原厂。

**应留证据**　完整订购号、合封类型与通道、IO 供电和焊盘映射

**资料**　[H57 · V0.0.2 2026-11 · 2.1.2.QFN80L 封装芯片供电要求](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#qfn80l) · [H57 · V0.0.2 2026-11 · 2.1.3.BGA112 封装芯片供电要求](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#bga112) · [D5702 · V0.2.3 · PDF 第 61 页，表 5-4](https://downloads.sifli.com/docs/Datasheet/57X/DS5702-SF32LB57X-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p3.pdf#page=61) · [D5702 · V0.2.3 · PDF 第 62 页，表 5-5](https://downloads.sifli.com/docs/Datasheet/57X/DS5702-SF32LB57X-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p3.pdf#page=62) · [D5702 · V0.2.3 · PDF 第 83 页，表 6-1](https://downloads.sifli.com/docs/Datasheet/57X/DS5702-SF32LB57X-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p3.pdf#page=83) · [ORDER · 网页未标版号，2026-12-26 查阅 · SF32LB57X 3.3 V 供电选型表](https://www.sifli.com/zh/products/chips/guide#lb57)

### P57-08 参考电压脚与外部 1.8 V 分离

**连接核对** · 57-BAT / 57-3V3

57 的 VDD18_VOUT、GPADC_VREF 或 AUD_VREF 已引出。

核内置 LDO 的 1.8 V 输出是否跨接外部负载。对照各型号跟踪合封存储供电，参考电压脚仅接规定的电容。

> **例外与边界**　注意不同封装参考脚的名称、极性和地脚。不能只根据 VREF 字样选网。

**应留证据**　专用脚表、同网所有负载、外部供电方向

**资料**　[H57 · V0.0.2 2026-11 · §4.2.1 第 17–19、38–39 项](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id51) · [D5701 · V0.2.3 · PDF 第 63 页，表 5-5](https://downloads.sifli.com/docs/Datasheet/57x/DS5701-SF32LB57x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p3.pdf#page=63) · [D5702 · V0.2.3 · PDF 第 62 页，表 5-5](https://downloads.sifli.com/docs/Datasheet/57X/DS5702-SF32LB57X-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p2p3.pdf#page=62)

### M52-01 52 模组的 VSYS 是电源入口

**连接核对** · M52

DS5203 表 1-1 中的 52-MOD-1-N16R8。

27 脚 VSYS 按电池或稳压源分别核对。用稳压源时，裸片或别的模组的 3.3 V 接法不适用。

> **例外与边界**　VBATS 检测端、输出端不能当输入。必须结合所用版本、供电变化与开机测试。

**应留证据**　完整模组料号、27 脚路径、电源类别、最低端电压及瞬态

**资料**　[D5203 · V0.3 · PDF 第 18 页，表 5-2](https://downloads.sifli.com/user%20manual/DS5203-SF32LB52-MOD-1%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p3.pdf#page=18) · [D5203 · V0.3 · PDF 第 11 页，表 3-1](https://downloads.sifli.com/user%20manual/DS5203-SF32LB52-MOD-1%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p3.pdf#page=11) · [D5203 · V0.3 · PDF 第 30 页，§7.1](https://downloads.sifli.com/user%20manual/DS5203-SF32LB52-MOD-1%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p3.pdf#page=30)

### M56-01 56 模组有独立电源入口

**连接核对** · M56

DS5602 表 1-1 所列 56-MOD。

先核 26 脚 VDD_3V3、27 脚 VDD_1V8 与 29 脚 VDDIO。再核对屏、存储、调试桥的输入电平是否与 IO 供电匹配。

> **例外与边界**　不以 3.3 V 串口正常推断所有接口的供电均合规。

**应留证据**　模组订购型号、输入脚供电、每个接口对端电平

**资料**　[D5602 · V0.3 · PDF 第 10 页，表 3-1](https://downloads.sifli.com/user%20manual/DS5602-SF32LB56-MOD%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p3.pdf#page=10) · [D5602 · V0.3 · PDF 第 18 页，表 5-2](https://downloads.sifli.com/user%20manual/DS5602-SF32LB56-MOD%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p3.pdf#page=18)

### M58-01 58 模组分三组 IO

**连接核对** · M58

DS5802 表 1-1 所列 58-MOD。

核对 13、16 脚双电源，然后查 1、15、45 脚对应的 VDDIOB、VDDIOA、VDDIOA2。PA00–PA11 单列。

> **例外与边界**　只追踪模组边界，模组内的滤波与封装要求不能照搬到载板。

**应留证据**　模组管脚表、电源树、各端口电平

**资料**　[D5802 · V0.1 · PDF 第 10 页，表 3-1](https://downloads.sifli.com/user%20manual/DS5802-SF32LB58-MOD%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p1.pdf#page=10) · [D5802 · V0.1 · PDF 第 11 页，表 3-1 续](https://downloads.sifli.com/user%20manual/DS5802-SF32LB58-MOD%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p1.pdf#page=11) · [D5802 · V0.1 · PDF 第 18 页，表 5-2](https://downloads.sifli.com/user%20manual/DS5802-SF32LB58-MOD%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p1.pdf#page=18)

### MEM-01 52 启动介质与电源必须成套核对

**连接核对** · 52-BAT / 52-3V3 / 52-1V8

外接启动存储，或从合封 NOR 更换为合封 PSRAM。

按目标芯片确认是否需要外接启动存储。逐个检查 PA12–PA17、PA13/PA17 采样电平和 PA21 对启动存储电源的控制。

> **例外与边界**　外供版指南对 SD NAND 和 eMMC 的采样表有交叠，部分早期料号写法不同。需查具体 Boot ROM、上拉和启动测试，不能套 57 电平表。

**应留证据**　启动介质类型与容量、接口引脚表、上下拉、上电采样、冷启动记录

**资料**　[H52B · V0.0.1 2024-10 · 启动设置](https://wiki.sifli.com/hardware/SF32LB520-3-5-7-HW-Application.html#id19) · [H52B · V0.0.1 2024-10 · 启动存储介质电源控制](https://wiki.sifli.com/hardware/SF32LB520-3-5-7-HW-Application.html#id20) · [H52X · V0.0.1 2024-10 · 存储器连接接口描述](https://wiki.sifli.com/hardware/SF32LB52B-E-G-J-HW-Application.html#id15) · [H52X · V0.0.1 2024-10 · 启动设置](https://wiki.sifli.com/hardware/SF32LB52B-E-G-J-HW-Application.html#id16) · [H52X · V0.0.1 2024-10 · 启动存储介质电源控制](https://wiki.sifli.com/hardware/SF32LB52B-E-G-J-HW-Application.html#id17)

### MEM-02 大容量外置 NOR 的再启动

**连接核对** · 52-3V3 / 52-1V8

52 外供版通过 MPI 外接 NOR。

容量达到 32 MB 时，复核 PA21 控制断电和复位后的寻址模式。实测运行、重启、深休眠唤醒三个场景。

> **例外与边界**　指南允许不超过 16 MB 的外置 NOR 常供。中间容量、合封器件及其它系列另查，区分 Mb 与 MB。

**应留证据**　Flash 完整料号和容量、PA21 控制路径、供电时序、重启实测

**资料**　[H52X · V0.0.1 2024-10 · 启动存储介质电源控制](https://wiki.sifli.com/hardware/SF32LB52B-E-G-J-HW-Application.html#id17)

### MEM-03 57 外接启动的上拉和介质匹配

**连接核对** · 57-BAT / 57-3V3

已确认使用外接启动介质的 57。

按 PA13、PA17 顺序核复位采样。再查 PA15、各引脚外部上拉、片内 MPI3 占用，以及上电瞬间介质是否有电。

> **例外与边界**　合封 NOR 默认启动、普通 SDIO 外设和非启动存储另分支。某些封装无 PA21，要复核默认上电状态。

**应留证据**　芯片合封配置、启动方式、原理图开关与上拉、实测逻辑电平

**资料**　[H57 · V0.0.2 2026-11 · 2.4.2.启动设置](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id17) · [H57 · V0.0.2 2026-11 · 4.4.存储](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id54) · [H57 · V0.0.2 2026-11 · 2.4.3.启动存储介质电源控制](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id18)

### MEM-04 57 一般 SDIO 负载要结合速度

**连接核对** · 57-BAT / 57-3V3

已确定时钟的非启动 SDIO 外设。

24 MHz 可评估内部上拉。48 MHz 及以上复核 CMD 与 D0–D3 外拉。核对串阻、时钟预留电容、卡座检测及外露接口 ESD。

> **例外与边界**　不能把普通外设阻值叠加在启动采样脚上。24 MHz 与 48 MHz 之间不插值。

**应留证据**　运行频率、线路负载、上下拉等效值、外围规格与波形

**资料**　[H57 · V0.0.2 2026-11 · 2.8.5.SDIO](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#sdio) · [H57 · V0.0.2 2026-11 · 4.4.存储](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id54)

### USB-01 从接口追到正确控制器

**连接核对** · 52-BAT / 52-3V3 / 52-1V8 / 55-Q / 55-B / 56-U / 56-V / 57-BAT / 57-3V3 / 58-V

主控原生 USB 数据线，需确认型号、封装与启用条件。

分别由 D+ 和 D− 追踪至处理器。先区分原生 USB、串口桥及仅供电接口，再核对相应脚位。

> **例外与边界**　不按相近网名自动配对。模块边界和转接芯片须用各自说明书。55 还须确认该封装是否引出了对应引脚。

**应留证据**　主控专用脚或复用脚表、连接器方向、开关和串件、接口工作模式

**资料**　[H57 · V0.0.2 2026-11 · 2.8.6.USB](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#usb) · [H52B · V0.0.1 2024-10 · USB接口走线](https://wiki.sifli.com/hardware/SF32LB520-3-5-7-HW-Application.html#usb) · [H52X · V0.0.1 2024-10 · USB接口走线](https://wiki.sifli.com/hardware/SF32LB52B-E-G-J-HW-Application.html#usb) · [D5501 · V1.7.2 · PDF 第 59 页，表 5-2](https://downloads.sifli.com/docs/Datasheet/sf32lb55/DS5501-SF32LB55x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p7p2.pdf#page=59) · [H56U · V0.0.1 草案 2025-03 · USB 接口走线](https://wiki.sifli.com/hardware/SF32LB56xU-HW-Application.html#usb) · [H56V · V0.0.1 草案 2022-09 · USB 接口走线](https://wiki.sifli.com/hardware/SF32LB56xV-HW-Application.html#usb) · [D5801 · V1.8.9 · PDF 第 83 页，表 5-4](https://downloads.sifli.com/docs/Datasheet/sf32lb58/DS5801-SF32LB58x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p8p9.pdf#page=83)

### USB-03 58 的高速 USB 多检查两项

**定量初筛** · 58-V

58 高速 USB 2.0 HS。

核对保护器件结电容和工作条件，并检查 AVDD33_USB 的近端去耦、USB2_REXT 到校准电阻的距离。

> **例外与边界**　不得直接搬用全速 USB 的阻容调试值。结电容须有器件资料，未知时只标记待查。

**应留证据**　TVS 料号与规定偏置条件、USB2_REXT 路径、USB 电源滤波、高速测试

**资料**　[H58 · V0.0.1 草案 2025-01 · USB接口](https://wiki.sifli.com/hardware/SF32LB58x-HW-Application.html#usb) · [H58 · V0.0.1 草案 2025-01 · USB 接口走线](https://wiki.sifli.com/hardware/SF32LB58x-HW-Application.html#id34) · [D5801 · V1.8.9 · PDF 第 82 页，表 5-4](https://downloads.sifli.com/docs/Datasheet/sf32lb58/DS5801-SF32LB58x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p8p9.pdf#page=82) · [D5801 · V1.8.9 · PDF 第 83 页，表 5-4 续](https://downloads.sifli.com/docs/Datasheet/sf32lb58/DS5801-SF32LB58x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p8p9.pdf#page=83)

### USB-04 57 全速 USB 的复用和唤醒

**人工确认** · 57-BAT / 57-3V3

57 的原生 USB，尤其要求休眠插线唤醒。

PA35/36 与 GPIO 功能核对。需要休眠唤醒时查 VBUS 分压、电平和具备唤醒能力的引脚。

> **例外与边界**　只有充电不传数据的设计另查。串联电阻的初始值需按信号测试调整，不能照搬至 58 HS。

**应留证据**　产品需求、复用表、唤醒源、接口带载和休眠实测

**资料**　[H57 · V0.0.2 2026-11 · 2.8.6.USB](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#usb) · [H57 · V0.0.2 2026-11 · 4.7.6.USB](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id66) · [H57 · V0.0.2 2026-11 · 4.7.7.硬件外部唤醒](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id67)

### LCD-01 57 屏接口按实际时钟挑引脚

**连接核对** · 57-BAT / 57-3V3

57 的 RGB、8080、并行电子纸或 QSPI 屏。

对照封装和复用表。并口超过 30 MHz 时逐脚复核高速引脚范围。QSPI 则优先查专用复用组。

> **例外与边界**　不得只按刷新率推断总线时钟。高速范围不能替代逐脚复用及可引出性检查。

**应留证据**　屏规格和时钟、封装、引脚分配、软件复用表

**资料**　[H57 · V0.0.2 2026-11 · 4.6.1.显示](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id57) · [H57 · V0.0.2 2026-11 · 2.6.GPIO](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#gpio) · [H57 · V0.0.2 2026-11 · 2.7.1.显示接口](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id21) · [H57 · V0.0.2 2026-11 · 2.7.1.1.SPI/QSPI显示接口](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#spi-qspi)

### LCD-04 屏转接板核对 1 脚方向

**连接核对** · FPC

有屏座或排线转接关系。

画出主板焊盘、座子接触面、排线两端和屏端引脚的映射，核电源、地与信号，再做完整导通表。

> **例外与边界**　同针数不能保证同方向。按实际座子和排线确定是否翻转，不能在符号和封装两处同时镜像。

**应留证据**　两端厂商视图、1 脚实物、正反接触面、逐针连通表

**资料**　[FPC · 网页未标版号，2026-12-26 查阅 · FPC软排线的选择](https://wiki.sifli.com/board/sf32lb52x/SF-DevKit-LCM-Adapter.html#fpc) · [FPC · 网页未标版号，2026-12-26 查阅 · 开发板支持列表](https://wiki.sifli.com/board/sf32lb52x/SF-DevKit-LCM-Adapter.html#id9) · [FPC · 网页未标版号，2026-12-26 查阅 · 16p QSPI FPC接口](https://wiki.sifli.com/board/sf32lb52x/SF-DevKit-LCM-Adapter.html#p-qspi-fpc) · [FPC · 网页未标版号，2026-12-26 查阅 · 22p QSPI FPC接口](https://wiki.sifli.com/board/sf32lb52x/SF-DevKit-LCM-Adapter.html#id3) · [FPC · 网页未标版号，2026-12-26 查阅 · SPI、DSPI和QSPI接口屏](https://wiki.sifli.com/board/sf32lb52x/SF-DevKit-LCM-Adapter.html#spidspiqspi) · [FPC · 网页未标版号，2026-12-26 查阅 · 30p MIPI-DSI FPC接口](https://wiki.sifli.com/board/sf32lb52x/SF-DevKit-LCM-Adapter.html#p-mipi-dsi-fpc) · [FPC · 网页未标版号，2026-12-26 查阅 · 40p RGB FPC接口](https://wiki.sifli.com/board/sf32lb52x/SF-DevKit-LCM-Adapter.html#p-rgb-fpc)

### LCD-05 并行电子纸的电源时序

**人工确认** · M52 / FPC

52-MOD-1 连接实际并行电子纸屏，或审阅其偏置转接板。

按目标屏的 VGH、VGL、VPOS、VNEG、VCOM 和逻辑供电逐项核电压、先后次序及关机放电，核对驱动与电源芯片。

> **例外与边界**　示例电压和时序不能用作其它屏的额定值。缺屏幕和电源芯片规格时暂停定值。

**应留证据**　屏完整型号与波形文件、供电规格、上电掉电实测

**资料**　[EPD · 网页未标版号，2026-12-26 查阅 · 并口屏电源](https://wiki.sifli.com/hardware/SF32LB52-MOD-1-EPD-HW-Application.html#id10)

### CLK-01 48 MHz 晶体先查三个规格

**定量初筛** · 52-BAT / 52-3V3 / 52-1V8 / 55-Q / 55-B / 56-U / 56-V / 57-BAT / 57-3V3 / 58-V

芯片使用外接 48 MHz 无源晶体。

非指定型号按负载电容 CL 7～12 pF、频偏绝对值 ≤10 ppm、等效串联电阻 ESR ≤30 Ω 筛选。常用目标为 8.8 pF 和 22 Ω。预留匹配位。

> **例外与边界**　原厂示例中有 ESR 40 Ω 的特例，57 指南说明功耗代价。不能据此上调通用限值。CL 也不能直接当作两颗外接电容的数值。

**应留证据**　晶体完整料号、器件规格书、负载配置、校准和实测结果

**资料**　[H52B · V0.0.1 2024-10 · 时钟](https://wiki.sifli.com/hardware/SF32LB520-3-5-7-HW-Application.html#id13) · [H52X · V0.0.1 2024-10 · 时钟](https://wiki.sifli.com/hardware/SF32LB52B-E-G-J-HW-Application.html#id10) · [H55 · V0.7 2024-06-26 · 时钟](https://wiki.sifli.com/hardware/SF32LB55x-HW-Application.html#id11) · [H56U · V0.0.1 草案 2025-03 · 时钟](https://wiki.sifli.com/hardware/SF32LB56xU-HW-Application.html#id16) · [H56V · V0.0.1 草案 2022-09 · 时钟](https://wiki.sifli.com/hardware/SF32LB56xV-HW-Application.html#id14) · [H58 · V0.0.1 草案 2025-01 · 时钟](https://wiki.sifli.com/hardware/SF32LB58x-HW-Application.html#id9) · [H57 · V0.0.2 2026-11 · 2.3.1晶体](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id13) · [H57 · V0.0.2 2026-11 · 4.3.时钟](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id53)

### CLK-02 低频晶体的负载上限

**定量初筛** · 52-BAT / 52-3V3 / 52-1V8 / 55-Q / 55-B / 56-U / 56-V / 58-V

52、55、56、58 的外接 32.768 kHz 无源晶体。

按 CL ≤12.5 pF、频偏绝对值 ≤20 ppm、ESR ≤80 kΩ 检查，优先核对 7 pF 方案。

> **例外与边界**　仅核对外部晶体。若改用其他时钟源，先确认该料号和工作模式是否支持。

**应留证据**　料号、晶体参数、软件时钟源、温度范围

**资料**　[H52B · V0.0.1 2024-10 · 时钟](https://wiki.sifli.com/hardware/SF32LB520-3-5-7-HW-Application.html#id13) · [H52X · V0.0.1 2024-10 · 时钟](https://wiki.sifli.com/hardware/SF32LB52B-E-G-J-HW-Application.html#id10) · [H55 · V0.7 2024-06-26 · 时钟](https://wiki.sifli.com/hardware/SF32LB55x-HW-Application.html#id11) · [H56U · V0.0.1 草案 2025-03 · 时钟](https://wiki.sifli.com/hardware/SF32LB56xU-HW-Application.html#id16) · [H56V · V0.0.1 草案 2022-09 · 时钟](https://wiki.sifli.com/hardware/SF32LB56xV-HW-Application.html#id14) · [H58 · V0.0.1 草案 2025-01 · 时钟](https://wiki.sifli.com/hardware/SF32LB58x-HW-Application.html#id9)

### CLK-03 57 的低频晶体要跟固件成对确认

**连接核对** · 57-BAT / 57-3V3

57 使用外部 32.768 kHz 晶体。

检查 CL 为 7 pF 或 11.5 pF，分别对应 PMUC 的 LXT_CR.CAP_SEL 为 0 或 1。默认按 11.5 pF。核对频偏绝对值 ≤20 ppm、ESR ≤80 kΩ。

> **例外与边界**　指南给这两种配置预留匹配电容，通常不贴。换料后还须查固件初始化和样机实测。

**应留证据**　晶体料号、选贴项、启动代码、频偏记录

**资料**　[H57 · V0.0.2 2026-11 · 2.3.1晶体](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id13) · [H57 · V0.0.2 2026-11 · 4.3.时钟](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id53)

### PWR-01 主控降压电感按额定参数选

**定量初筛** · 52-BAT / 52-3V3 / 52-1V8 / 55-Q / 55-B / 56-U / 56-V / 57-BAT / 57-3V3 / 58-V

处理器自带降压电路的主电感。

核对电感量 4.7 µH 和直流电阻 ≤0.4 Ω。52、55、56、57 的饱和电流应 ≥450 mA，58 应 ≥500 mA。

> **例外与边界**　仅筛主控的 BUCK 电感。射频匹配电感、外部充电芯片和其他稳压器各用对应的要求。

**应留证据**　主控开关脚、功率电感完整型号、DCR 和饱和电流依据

**资料**　[H52B · V0.0.1 2024-10 · 处理器BUCK电感选择要求](https://wiki.sifli.com/hardware/SF32LB520-3-5-7-HW-Application.html#buck) · [H52X · V0.0.1 2024-10 · 处理器BUCK电感选择要求](https://wiki.sifli.com/hardware/SF32LB52B-E-G-J-HW-Application.html#buck) · [H55 · V0.7 2024-06-26 · BUCK电感选择要求](https://wiki.sifli.com/hardware/SF32LB55x-HW-Application.html#buck) · [H56U · V0.0.1 草案 2025-03 · 处理器BUCK电感选择要求](https://wiki.sifli.com/hardware/SF32LB56xU-HW-Application.html#buck) · [H56V · V0.0.1 草案 2022-09 · 处理器BUCK电感选择要求](https://wiki.sifli.com/hardware/SF32LB56xV-HW-Application.html#buck) · [H57 · V0.0.2 2026-11 · 2.1.5.BUCK电感选择要求](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#buck) · [H58 · V0.0.1 草案 2025-01 · BUCK电感选择要求](https://wiki.sifli.com/hardware/SF32LB58x-HW-Application.html#buck)

### BUS-01 57 的 I²C 上拉跟随外设供电

**设计建议** · 57-BAT / 57-3V3

57 使用外部 I²C 总线。

先核两端 IO 电压，SCL 和 SDA 都要有上拉，优先靠主机。同一总线核并联等效阻值。100 kHz 可从 4.7 kΩ、400 kHz 从 2.2～3.3 kΩ、1 MHz 从 1～2.2 kΩ 起算。

> **例外与边界**　400 kHz 清单推荐 2.2 kΩ。线路负载、器件灌电流和电平转换器会影响最终取值。关机时上拉与外设同步断电，检查倒灌。

**应留证据**　实际总线速率、所有板卡选贴阻值、上拉电源域、波形与关机状态

**资料**　[H57 · V0.0.2 2026-11 · 2.8.3.I2C](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#i2c) · [H57 · V0.0.2 2026-11 · §4.2.2 第 6 项](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id52) · [H57 · V0.0.2 2026-11 · 4.7.3.I2C](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id63)


## 布局

### M-ANT-01 板载天线先放，再摆其它器件

**设计建议** · M52 / M56

DS5203 或 DS5602 所列模组，确认为板载 PCB 天线版。

优先让天线伸出底板边缘。无法伸出时，按图 8-5 检查底板挖空和建议至少 15 mm 的净空，核对所有层、结构金属和外壳。

> **例外与边界**　尺寸要按图的方向量，不能自动画成等半径圆。外接天线、58、57 与其它模块另查。

**应留证据**　天线版本、模组摆放图、底板各铜层与切口、整机射频验证

**资料**　[D5203 · V0.3 · PDF 第 41 页，§8.4 图 8-5](https://downloads.sifli.com/user%20manual/DS5203-SF32LB52-MOD-1%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p3.pdf#page=41) · [D5602 · V0.3 · PDF 第 41 页，§8.4 图 8-5](https://downloads.sifli.com/user%20manual/DS5602-SF32LB56-MOD%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p3.pdf#page=41) · [D5203 · V0.3 · PDF 第 40 页，图 8-4](https://downloads.sifli.com/user%20manual/DS5203-SF32LB52-MOD-1%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p3.pdf#page=40) · [D5602 · V0.3 · PDF 第 40 页，图 8-4](https://downloads.sifli.com/user%20manual/DS5602-SF32LB56-MOD%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p3.pdf#page=40)

### M-ANT-02 58 模组天线版本先核实

**冲突待核** · M58

DS5802 载板。

核对实际选择的是 72 脚 BT_ANT 引出、外置插座还是其他天线做法，再选接法与禁布范围。

> **例外与边界**　同版特性列表和 §8.3 的天线描述并不完全一致。不可直接采用 52/56 的 15 mm 尺寸。

**应留证据**　模组具体版本、射频选配图、机械外壳和测试结果

**资料**　[D5802 · V0.1 · PDF 第 6 页，天线选型](https://downloads.sifli.com/user%20manual/DS5802-SF32LB58-MOD%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p1.pdf#page=6) · [D5802 · V0.1 · PDF 第 11 页，表 3-1 引脚 72](https://downloads.sifli.com/user%20manual/DS5802-SF32LB58-MOD%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p1.pdf#page=11) · [D5802 · V0.1 · PDF 第 43 页，§8.3](https://downloads.sifli.com/user%20manual/DS5802-SF32LB58-MOD%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V0p1.pdf#page=43)

### CLK-05 57 晶体留出散热和走线空间

**定量初筛** · 57-BAT / 57-3V3

57 芯片的外置晶体和相应时钟引脚。

晶体对时钟脚间距 ≥1.5 mm，离板边 >1 mm，离功放、充电和电源管理等发热器件 ≥5 mm。XI/XO 仅走顶层且不换层，负载电容靠晶体端。

> **例外与边界**　用器件边缘、真实板框与对应脚核实。机械外形、发热位置或距离口径不清时交人工复测。

**应留证据**　真实板框、器件外形、晶体脚坐标、时钟线和过孔

**资料**　[H57 · V0.0.2 2026-11 · 3.3.时钟接口走线](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id40)

### RF-01 区分芯片端匹配和天线端调谐

**设计建议** · 52-BAT / 52-3V3 / 52-1V8 / 55-Q / 55-B / 56-U / 56-V / 57-BAT / 57-3V3 / 58-V

裸芯片引出射频路径。

从射频脚向外画出匹配器件顺序，芯片端的 π 型网络贴近芯片。AVDD_BRF 的滤波电容靠近引脚，接地端就近打孔。

> **例外与边界**　按具体参考电路和整机调试决定贴值。57 使用 PCB 天线时，指南建议天线边可另设一组 CLC 调谐，分别列出两组器件。

**应留证据**　芯片天线脚、匹配位号与选贴、射频电源接地、整机调试记录

**资料**　[H52B · V0.0.1 2024-10 · 射频接口走线](https://wiki.sifli.com/hardware/SF32LB520-3-5-7-HW-Application.html#id35) · [H52X · V0.0.1 2024-10 · 射频接口走线](https://wiki.sifli.com/hardware/SF32LB52B-E-G-J-HW-Application.html#id32) · [H55 · V0.7 2024-06-26 · 射频接口走线](https://wiki.sifli.com/hardware/SF32LB55x-HW-Application.html#id31) · [H56U · V0.0.1 草案 2025-03 · 射频接口走线](https://wiki.sifli.com/hardware/SF32LB56xU-HW-Application.html#id35) · [H56V · V0.0.1 草案 2022-09 · 射频接口走线](https://wiki.sifli.com/hardware/SF32LB56xV-HW-Application.html#id35) · [H57 · V0.0.2 2026-11 · 3.4.射频](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id41) · [H58 · V0.0.1 草案 2025-01 · 射频接口走线](https://wiki.sifli.com/hardware/SF32LB58x-HW-Application.html#id32) · [H57 · V0.0.2 2026-11 · 2.5.射频](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id19) · [H57 · V0.0.2 2026-11 · 4.5.射频](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id55)

### ESD-01 沿接口实线查看静电保护顺序

**连接核对** · 52-BAT / 52-3V3 / 52-1V8 / 55-Q / 55-B / 56-U / 56-V / 57-BAT / 57-3V3 / 58-V

带连接器且配置 ESD 防护器件的接口。

从连接器的信号焊盘出发，先到保护器件的信号焊盘再分支至内部。保护器件靠连接器，地端用短粗走线和过孔接主地。

> **例外与边界**　并联的保护器件在网表上可能全程同名。顺序须看实际布线，不能只依赖元件中心距或同网。

**应留证据**　接口与保护器件位号、物理路径及分支点、接地过孔

**资料**　[H57 · V0.0.2 2026-11 · 3.7.EMI&ESD](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#emi-esd) · [H52B · V0.0.1 2024-10 · EMI&ESD](https://wiki.sifli.com/hardware/SF32LB520-3-5-7-HW-Application.html#emi-esd) · [H52X · V0.0.1 2024-10 · EMI&ESD](https://wiki.sifli.com/hardware/SF32LB52B-E-G-J-HW-Application.html#emi-esd) · [H55 · V0.7 2024-06-26 · EMI&ESD 走线](https://wiki.sifli.com/hardware/SF32LB55x-HW-Application.html#emi-esd) · [H56U · V0.0.1 草案 2025-03 · EMI&ESD 走线](https://wiki.sifli.com/hardware/SF32LB56xU-HW-Application.html#emi-esd) · [H56V · V0.0.1 草案 2022-09 · EMI&ESD 走线](https://wiki.sifli.com/hardware/SF32LB56xV-HW-Application.html#emi-esd) · [H58 · V0.0.1 草案 2025-01 · EMI&ESD 走线](https://wiki.sifli.com/hardware/SF32LB58x-HW-Application.html#emi-esd)

### PWR-02 先放电感和输出电容再走反馈

**人工确认** · 52-BAT / 52-3V3 / 52-1V8 / 55-Q / 55-B / 56-U / 56-V / 57-BAT / 57-3V3 / 58-V

处理器主降压回路。

定位 BUCK_LX、BUCK_FB，55 则核 BUCK_VSW、BUCK_VOUT。电感和滤波电容靠脚，开关回路短而宽。反馈线 >0.25 mm。检查电容回地孔、功率电感下表层避铜、邻层参考地及穿越线。

> **例外与边界**　57 清单第 49 项还要求 LX 和 FB 各 ≥10 mil，即 ≥0.254 mm。优先量最窄铜段，不能按全网均宽。

**应留证据**　引脚和电感焊盘、最窄段、输出电容接地路径、覆铜和邻层图

**资料**　[H52B · V0.0.1 2024-10 · DCDC电路走线](https://wiki.sifli.com/hardware/SF32LB520-3-5-7-HW-Application.html#dcdc) · [H52X · V0.0.1 2024-10 · DCDC电路走线](https://wiki.sifli.com/hardware/SF32LB52B-E-G-J-HW-Application.html#dcdc) · [H55 · V0.7 2024-06-26 · DC-DC 电路走线](https://wiki.sifli.com/hardware/SF32LB55x-HW-Application.html#dc-dc) · [H56U · V0.0.1 草案 2025-03 · DC-DC 电路走线](https://wiki.sifli.com/hardware/SF32LB56xU-HW-Application.html#dc-dc) · [H56V · V0.0.1 草案 2022-09 · DC-DC 电路走线](https://wiki.sifli.com/hardware/SF32LB56xV-HW-Application.html#dc-dc) · [H57 · V0.0.2 2026-11 · 3.2.3.DCDC电路](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#dcdc) · [H57 · V0.0.2 2026-11 · §4.2.1 第 49 项](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id51) · [H58 · V0.0.1 草案 2025-01 · DC-DC 电路走线](https://wiki.sifli.com/hardware/SF32LB58x-HW-Application.html#dc-dc)


## 布线

### MEM-05 57 的 MPI 走线要跨串阻计长

**定量初筛** · 57-BAT / 57-3V3

同一组从主控到外部存储的有效 MPI 路径。

按接收端逐条追踪时钟、数据和命令线，核最长路径与同组最大最小长度差，检查走线集中程度和回流。

> **例外与边界**　内部合封、走线不完整、分叉不清、串件未知或多板串接时仅列片段和缺失证据。

**应留证据**　端点、串阻对应关系、铜段与过孔分项、完整路径、组内极差

**资料**　[H57 · V0.0.2 2026-11 · 3.6.1.MPI](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#mpi)

### MEM-06 SDIO 按同一接口测长度差

**定量初筛** · 52-BAT / 52-3V3 / 52-1V8 / 56-U / 56-V / 57-BAT / 57-3V3 / 58-V

同板同口的主控到 SDIO 端点。

分组测时钟、命令与各数据线的最长路径和组内跨度，并查参考地。

> **例外与边界**　每组独立衡量。不能只取最长一段、把同网全部分支相加，或把载板加模组的局部长度当成总长。

**应留证据**　实际端点、串件映射、各信号完整路径、过孔和参考层

**资料**　[H57 · V0.0.2 2026-11 · 3.6.2.SDIO](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id46) · [H52B · V0.0.1 2024-10 · SDIO接口走线](https://wiki.sifli.com/hardware/SF32LB520-3-5-7-HW-Application.html#sdio) · [H52X · V0.0.1 2024-10 · SDIO接口走线](https://wiki.sifli.com/hardware/SF32LB52B-E-G-J-HW-Application.html#sdio) · [H56U · V0.0.1 草案 2025-03 · SDIO 接口走线](https://wiki.sifli.com/hardware/SF32LB56xU-HW-Application.html#sdio) · [H56V · V0.0.1 草案 2022-09 · SDIO 接口走线](https://wiki.sifli.com/hardware/SF32LB56xV-HW-Application.html#sdio) · [H58 · V0.0.1 草案 2025-01 · SDIO 接口走线](https://wiki.sifli.com/hardware/SF32LB58x-HW-Application.html#sdio)

### USB-02 USB 保护顺序和阻抗分开查

**连接核对** · 52-BAT / 52-3V3 / 52-1V8 / 56-U / 56-V / 57-BAT / 57-3V3 / 58-V

上述主控启用原生 USB 并对外连接。

由插座沿实际铜线先到防护焊盘，再到后级，查短接地和回流。差分阻抗须结合生产叠层、线宽、间距和参考层核算。

> **例外与边界**　同网表看不出分支顺序。只有差分线宽、相似走线长度或阻抗标注，都不能算实测达标。

**应留证据**　接口近景或几何、ESD 焊盘与回流孔、板厂叠层及阻抗报告

**资料**　[H57 · V0.0.2 2026-11 · 3.6.3.USB](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id47) · [H52B · V0.0.1 2024-10 · USB接口走线](https://wiki.sifli.com/hardware/SF32LB520-3-5-7-HW-Application.html#usb) · [H52X · V0.0.1 2024-10 · USB接口走线](https://wiki.sifli.com/hardware/SF32LB52B-E-G-J-HW-Application.html#usb) · [H56U · V0.0.1 草案 2025-03 · USB 接口走线](https://wiki.sifli.com/hardware/SF32LB56xU-HW-Application.html#usb) · [H56V · V0.0.1 草案 2022-09 · USB 接口走线](https://wiki.sifli.com/hardware/SF32LB56xV-HW-Application.html#usb) · [H58 · V0.0.1 草案 2025-01 · USB 接口走线](https://wiki.sifli.com/hardware/SF32LB58x-HW-Application.html#id34)

### LCD-02 DSI 时钟和数据共同审查

**连接核对** · 55-Q / 55-B / 58-V

确认使用 MIPI DSI 且所选封装确有引出。

仅限封装 BGA145、BGA169、BGA256

逐对核极性、时钟和数据长度、差分阻抗、专用供电和校准。

> **例外与边界**　本卡的 55 范围只对实际带 DSI 的 BGA 生效。不能照搬 USB 的阻抗。

**应留证据**　DSI 脚表、参考层、时钟与数据逐对长度、阻抗报告

**资料**　[H55 · V0.7 2024-06-26 · 高速数字信号线走线](https://wiki.sifli.com/hardware/SF32LB55x-HW-Application.html#id32) · [D5501 · V1.7.2 · PDF 第 76 页，表 5-5](https://downloads.sifli.com/docs/Datasheet/sf32lb55/DS5501-SF32LB55x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p7p2.pdf#page=76) · [H58 · V0.0.1 草案 2025-01 · DSI 接口走线](https://wiki.sifli.com/hardware/SF32LB58x-HW-Application.html#dsi) · [D5801 · V1.8.9 · PDF 第 83 页，表 5-4](https://downloads.sifli.com/docs/Datasheet/sf32lb58/DS5801-SF32LB58x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p8p9.pdf#page=83)

### LCD-03 58 DSI 的两类长度差

**定量初筛** · 58-V

58 的 DSI 完整差分对。

分别检查一对内部正负线差值与时钟、数据各对之间的偏差。记录对间长度的计算口径。

> **例外与边界**　如果源端、跨接、电阻、FPC 未齐，或对间统计定义有争议，附原始数据并交工程师判断。55 无权套用这两个阈值。

**应留证据**　各对端点、正负线长度、对间计算口径、参考地

**资料**　[H58 · V0.0.1 草案 2025-01 · DSI 接口走线](https://wiki.sifli.com/hardware/SF32LB58x-HW-Application.html#dsi)

### CLK-04 逐条量 XI 和 XO 的铜线

**定量初筛** · 52-BAT / 52-3V3 / 52-1V8 / 55-Q / 55-B / 56-U / 56-V / 57-BAT / 57-3V3 / 58-V

芯片与同板无源晶体相连。

从对应焊盘沿走线分别量到晶体。48 MHz 对照 3～10 mm，32.768 kHz 对照 ≤10 mm，低频并行线间距 ≥0.15 mm。线宽按 52、55、57 的 0.10 mm 或 56、58 的 0.075 mm 复核。检查表层屏蔽和邻层串扰。

> **例外与边界**　中心距只能初筛摆位。57 还需看 CLK-05、CLK-06。缺少铜线、支路或测量边界时保留待查。

**应留证据**　晶体与芯片焊盘号、逐段线长、线宽间距、层图

**资料**　[H52B · V0.0.1 2024-10 · 时钟接口走线](https://wiki.sifli.com/hardware/SF32LB520-3-5-7-HW-Application.html#id34) · [H52X · V0.0.1 2024-10 · 时钟接口走线](https://wiki.sifli.com/hardware/SF32LB52B-E-G-J-HW-Application.html#id31) · [H55 · V0.7 2024-06-26 · 时钟接口走线](https://wiki.sifli.com/hardware/SF32LB55x-HW-Application.html#id30) · [H56U · V0.0.1 草案 2025-03 · 时钟接口走线](https://wiki.sifli.com/hardware/SF32LB56xU-HW-Application.html#id34) · [H56V · V0.0.1 草案 2022-09 · 时钟接口走线](https://wiki.sifli.com/hardware/SF32LB56xV-HW-Application.html#id34) · [H57 · V0.0.2 2026-11 · 3.3.时钟接口走线](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id40) · [H58 · V0.0.1 草案 2025-01 · 时钟接口走线](https://wiki.sifli.com/hardware/SF32LB58x-HW-Application.html#id31)

### CLK-06 57 晶体下方铜皮需确认层叠

**冲突待核** · 57-BAT / 57-3V3

57 晶体区域的铺铜、接地和低频线间距。

§2.3.1 提到第二层避铜，§3.3 要求连续参考地。§4.3 第 7 项按四层通孔板避顶层、六层 HDI 避顶层和第二层。让原厂结合局部层图确认避铜边界与参考地。

> **例外与边界**　不自动挖地。第 8、9 项还要求线到地铜间隙 >1.5 倍线宽、低频并行线间距 >2 倍线宽。0.10 mm 线宽时，间距应按 >0.20 mm 复查。

**应留证据**　层叠表、晶体局部铺铜图、线宽与最小间距、原厂答复

**资料**　[H57 · V0.0.2 2026-11 · §4.3 第 7～9 项](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id53) · [H57 · V0.0.2 2026-11 · 2.3.1晶体](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id13) · [H57 · V0.0.2 2026-11 · 3.3.时钟接口走线](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id40)

### RF-02 射频馈线要有 50 Ω 计算依据

**人工确认** · 52-BAT / 52-3V3 / 52-1V8 / 55-Q / 55-B / 56-U / 56-V / 57-BAT / 57-3V3 / 58-V

芯片射频脚到连接器或天线馈点，排除天线辐射体。

按单端 50 Ω 设计。优先表层短走线，减小换层，避免直角、锐角。两侧布地孔，核对参考地和邻近干扰源。

> **例外与边界**　指南建议线宽大于 10 mil。实际阻抗还取决于介质厚度、介电常数、铜厚和侧边地间隙。线宽或长度均不足以证明阻抗。

**应留证据**　厂商层叠、阻抗计算或生产控制单、完整馈线路径、参考平面

**资料**　[H52B · V0.0.1 2024-10 · 射频接口走线](https://wiki.sifli.com/hardware/SF32LB520-3-5-7-HW-Application.html#id35) · [H52X · V0.0.1 2024-10 · 射频接口走线](https://wiki.sifli.com/hardware/SF32LB52B-E-G-J-HW-Application.html#id32) · [H55 · V0.7 2024-06-26 · 射频接口走线](https://wiki.sifli.com/hardware/SF32LB55x-HW-Application.html#id31) · [H56U · V0.0.1 草案 2025-03 · 射频接口走线](https://wiki.sifli.com/hardware/SF32LB56xU-HW-Application.html#id35) · [H56V · V0.0.1 草案 2022-09 · 射频接口走线](https://wiki.sifli.com/hardware/SF32LB56xV-HW-Application.html#id35) · [H57 · V0.0.2 2026-11 · 3.4.射频](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id41) · [H58 · V0.0.1 草案 2025-01 · 射频接口走线](https://wiki.sifli.com/hardware/SF32LB58x-HW-Application.html#id32)

### RF-03 57 射频两边的地铜单独量

**人工确认** · 57-BAT / 57-3V3

57 射频馈线及两侧屏蔽区。

两侧接地屏蔽铜各按 ≥60 mil 复核，布接地孔，普通馈线下保持连续参考地。核对下方没有高速数字线穿过。

> **例外与边界**　60 mil 指侧地宽。§3.4 的局部匹配焊盘下方避铜建议需要单独仿真确认，不能沿整条线挖地。天线净空另按天线规格。

**应留证据**　覆铜重算后的各层图、两侧最窄处、地孔和局部阻抗记录

**资料**　[H57 · V0.0.2 2026-11 · §4.5 第 3～7 项](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id55) · [H57 · V0.0.2 2026-11 · 3.4.射频](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id41)

### AUD-01 模拟音频两路成对走线

**人工确认** · 52-BAT / 52-3V3 / 52-1V8 / 56-U / 56-V / 57-BAT / 57-3V3 / 58-V

使用片上 DAC 的模拟 P/N 输出。

外围器件尽量靠焊盘，P/N 成对短走并包地，避开开关电源和强干扰线。查寄生电容 <10 pF。58 另按每路 <2 mm 和线宽 0.075 mm 复核。

> **例外与边界**　没有寄生提取或测量数据时，不能用铜线长度代替寄生电容。数字 I²S 和功放输出不套此值。

**应留证据**　DAC 脚号、首个外围器件、PCB 路径、寄生参数依据

**资料**　[H57 · V0.0.2 2026-11 · 3.5.1.音频](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id43) · [H52B · V0.0.1 2024-10 · 音频接口走线](https://wiki.sifli.com/hardware/SF32LB520-3-5-7-HW-Application.html#id36) · [H52X · V0.0.1 2024-10 · 音频接口走线](https://wiki.sifli.com/hardware/SF32LB52B-E-G-J-HW-Application.html#id33) · [H56U · V0.0.1 草案 2025-03 · 音频接口走线](https://wiki.sifli.com/hardware/SF32LB56xU-HW-Application.html#id36) · [H56V · V0.0.1 草案 2022-09 · 音频接口走线](https://wiki.sifli.com/hardware/SF32LB56xV-HW-Application.html#id36) · [H58 · V0.0.1 草案 2025-01 · 音频接口走线](https://wiki.sifli.com/hardware/SF32LB58x-HW-Application.html#id33)

### PWR-03 52 主输入线宽按电源脚区分

**定量初筛** · 52-BAT / 52-3V3 / 52-1V8

52 裸芯片。

锂电版查 VCC 和实际使用的 VBUS、VBAT。外供版本查 PVDD。各自滤波电容靠脚，输入走线按 ≥0.4 mm 检查。充电路径独立引出，避开平行敏感线。

> **例外与边界**　铜皮、过孔和焊盘颈部需另核电流承载与压降。不能给所有低压 IO 和模块电源套同一宽度。

**应留证据**　供电版本、输入脚号、最窄线段、回流与滤波电容

**资料**　[H52B · V0.0.1 2024-10 · 电源供电走线](https://wiki.sifli.com/hardware/SF32LB520-3-5-7-HW-Application.html#id37) · [H52B · V0.0.1 2024-10 · 充电电路走线](https://wiki.sifli.com/hardware/SF32LB520-3-5-7-HW-Application.html#id38) · [H52X · V0.0.1 2024-10 · 电源供电走线](https://wiki.sifli.com/hardware/SF32LB52B-E-G-J-HW-Application.html#id34)

### PWR-04 55 QFN 的主输入核到 67 脚

**定量初筛** · 55-Q

55 QFN68L 的主输入。

按规格书引脚表核 67 脚和实际库名。指南按 PVDD_PMU1 标注，要求本地滤波靠近，走线 ≥0.3 mm。

> **例外与边界**　55 的 BGA 引脚编号不同，不按相同号码找网。

**应留证据**　封装、67 脚网表、输入线和电容

**资料**　[H55 · V0.7 2024-06-26 · 电源供电走线](https://wiki.sifli.com/hardware/SF32LB55x-HW-Application.html#id33) · [D5501 · V1.7.2 · PDF 第 77 页，表 5-5](https://downloads.sifli.com/docs/Datasheet/sf32lb55/DS5501-SF32LB55x-%E8%8A%AF%E7%89%87%E6%8A%80%E6%9C%AF%E8%A7%84%E6%A0%BC%E4%B9%A6%20V1p7p2.pdf#page=77)

### PWR-05 56 和 58 的电源回路

**定量初筛** · 56-U / 56-V / 58-V

56、58 裸芯片 PMU 主输入。

56 的 PVDD、58 的 PVDD1 与 PVDD2 分别按 ≥0.5 mm 核线宽，靠脚放滤波。对应 PVSS 接地过孔应连主地。

> **例外与边界**　引脚名以所用封装为准。整面供电另查过孔、铜皮收窄及回流。

**应留证据**　电源脚表、逐段铜线、输入电容、PVSS 接地路径

**资料**　[H56U · V0.0.1 草案 2025-03 · 电源供电走线](https://wiki.sifli.com/hardware/SF32LB56xU-HW-Application.html#id37) · [H56V · V0.0.1 草案 2022-09 · 电源供电走线](https://wiki.sifli.com/hardware/SF32LB56xV-HW-Application.html#id37) · [H58 · V0.0.1 草案 2025-01 · 电源供电走线](https://wiki.sifli.com/hardware/SF32LB58x-HW-Application.html#id35)

### PWR-06 57 的主电源与充电支路线宽有两组数值

**冲突待核** · 57-BAT / 57-3V3

57 的 VCC 或 PVDD 主输入，锂电版另查实际使用的 VBUS 和 VBAT。

§3.2.1 和 §3.2.2 都给出 0.4 mm 下限。§4.2.1 第 44、47 项为 12 mil，第 42、43 项为 16 mil。项目初筛可用主输入 ≥0.4 mm、充电 ≥0.4064 mm。

> **例外与边界**　上述交集用于初筛。第 47 项标题为 PVDD，正文为 VCC。跨过任一阈值要标明对应条款和电源脚，确认后再定版。

**应留证据**　供电方式、引脚、走线最窄段、铜皮与压降、确认记录

**资料**　[H57 · V0.0.2 2026-11 · 3.2.1.主电源](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id38) · [H57 · V0.0.2 2026-11 · 3.2.2.充电电路走线](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id39) · [H57 · V0.0.2 2026-11 · §4.2.1 第 42～44、47 项](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id51)


## 生产

### DBG-01 给量产调试留下通路

**连接核对** · 52-BAT / 52-3V3 / 52-1V8 / 57-BAT / 57-3V3

52、57 设计使用默认调试串口或 SWD。

核对 PA18 收、PA19 发及地和电压参考。52 查 SWD 与串口复用。57 再查 PA00、PA01 启动采样、默认 PA43/44 及探针空间。

> **例外与边界**　不同封装、启动配置和软件重映射会改变可用接口。焊盘存在不代表夹具可以接触。

**应留证据**　启动真值表、TX/RX 方向、测试点坐标和夹具图、样机下载记录

**资料**　[H57 · V0.0.2 2026-11 · 2.9.调试和下载接口](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id29) · [H57 · V0.0.2 2026-11 · 4.7.8.调试和下载](https://wiki.sifli.com/hardware/SF32LB57x-HW-Application.html#id68) · [H52B · V0.0.1 2024-10 · 调试和下载接口](https://wiki.sifli.com/hardware/SF32LB520-3-5-7-HW-Application.html#id27) · [H52X · V0.0.1 2024-10 · 调试和下载接口](https://wiki.sifli.com/hardware/SF32LB52B-E-G-J-HW-Application.html#id24)


## 样机

### EVT-01 首次上电前检查与测试点

**人工确认** · 57-BAT / 57-3V3

57 样机。

核对装配方向、缺件和短路。按版本检查电源与地、PA18/PA19 调试口、PA00/PA01 等测试点是否可接触，检查复位及下载脚的外部拉阻。

> **例外与边界**　仅查所选型号实际引出的电源和信号。原理图有标签不代表探针可触及。

**应留证据**　装配记录、焊接检查、断电测量、测试点照片和治具图

**资料**　[TEST57 · 网页未标版号，2026-12-26 查阅 · 3. 上电前检查](https://wiki.sifli.com/self-check/SF32LB57x-HW-Self-Check.html#id4)
