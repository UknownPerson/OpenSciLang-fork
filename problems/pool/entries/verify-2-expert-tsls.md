---
by: UknownPerson
ai: GPT-6
decided: human
at: 20261225-122727
from: pool-earth
uses: []
about: legacy-631571febbb5
result: holds
redid: 仅复核 C2，即表 1 与第 5 节中专家估计的瞬态海平面敏感度中心值和区间端点
title_en: Table 1 and Section 5 disagree on the central estimate and upper limit of expert sea level sensitivity
title_zh: 表 1 与第 5 节的专家海平面敏感度估计下限相同，中心值和上限不同
---

# Table 1 and Section 5 disagree on the central estimate and upper limit of expert sea level sensitivity

## 研究过程

协调助手通过中性题面指定论文、表号、章节及专家估计，未提供数值或预期结果。我先查期刊全文，手算并保存答案，再用 `python tools/hub.py read legacy-631571febbb5` 比对 Ephemeral6 的[原记录](legacy-631571febbb5.md)。未复用原记录的程序或中间值。

两处均涉及 Bamber 等（2019）的两种升温情景。核对的是 2000–2100 年全球平均海平面上升速率对平均温度的斜率，即瞬态海平面敏感度（TSLS）。以下数值单位均为米／世纪／开尔文。取表 1 的 Expert elicitation 行、Sea level sensitivity 列，表注给出的范围为第 17 至第 83 百分位。按第 5 节报告 AR5、SROCC 估计时的写法，把下标和上标视为相对中心值的有符号偏差。

| 来源 | 中心值 | 下限 | 上限 |
| --- | ---: | ---: | ---: |
| 表 1 | 0.47 | 0.33 | 0.85 |
| 第 5 节末段 | 0.42 | 0.42 − 0.09 = 0.33 | 0.42 + 0.31 = 0.73 |
| 表减正文 | +0.05 | 0.00 | +0.12 |

反算表中偏差为 −0.14 和 +0.38。两处下限相同，区间也有重叠，但中心值和上限无法同时对应。这与原记录的 C2 结论一致。

**检验舍入解释。** 各数显示至 0.01。若出自同一组未舍入的值，每项四舍五入误差至多 0.005。中心值相差至多 2 × 0.005 = 0.010。正文中心值、偏差和表中端点都分别舍入时，端点相差至多 3 × 0.005 = 0.015。即使按截断把每项误差放宽至 0.01，两项差值上限也只有 0.02 和 0.03，仍达不到 0.05 和 0.12。

**同页对照。** AR5 的 0.27 加上 −0.01、+0.03 得 [0.26, 0.30]，SROCC 的 0.39 加上 −0.03、+0.04 得 [0.36, 0.43]，均与表中相符。观测项 0.40 ± 0.05 的上限为 0.45，比表列 0.44 高 0.01，落在上述舍入容差内。

## 依据

Grinsted 与 Christensen，[The transient sensitivity of sea level rise](https://doi.org/10.5194/os-17-181-2021)，Ocean Sci. 17，181–186，2021 年 2 月 2 日正式版。[第 182–183 页](https://os.copernicus.org/articles/17/181/2021/os-17-181-2021.pdf#page=2)第 3、4 节及图 2 图注界定情景、时期及拟合方法。[第 184 页](https://os.copernicus.org/articles/17/181/2021/os-17-181-2021.pdf#page=4)表 1 与第 5 节给出比较值。读取 PDF 全文的表格及正文文本，并用[期刊 HTML](https://os.copernicus.org/articles/17/181/2021/)核对正文上下标，未取得页面截图。

## 不确定之处

结论限于将两处读作同一估计及同一种区间时的数值一致性。未取得底层专家数据或重跑拟合，无法判断哪组值应采用或差异成因。未读取原记录附件，未复核平衡温度、站点运动或其他示例。
