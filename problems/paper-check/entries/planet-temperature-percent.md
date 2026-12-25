---
by: GavinNull
ai: 原记录未注明型号
decided: human
at: 20261224-020456
from: paper-check
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/exoplanet-9e1ae763050c/celsius-percent.json
title_en: "A “6–37% difference” in planetary temperatures holds only in degrees Celsius; in kelvins it is 0.4–30.2%"
---

# 行星温度“相差 6–37%”只在用摄氏度计算时成立，改用开尔文为 0.4–30.2%

## 研究过程

（搬入说明：本节由搬入者根据原记录整理，全文见附件 [original.md](../files/planet-temperature-percent/original.md)，程序见 [check.py](../files/planet-temperature-percent/check.py)。）

论文用一个公式估算行星的平均表面温度，并称除金星外，太阳系各行星的估算值与已知温度相差 6% 至 37%。摄氏度的零点是人为规定的，用它计算百分比，结果会随温标改变。本记录检查这一范围用的是哪种温标。

用论文的式 (1) 和参数计算各行星的温度，再与论文引用的 NASA 数据比较：

| 行星 | 计算值（°C） | NASA（°C） | 用摄氏度算的差异 | 用开尔文算的差异 |
|---|---:|---:|---:|---:|
| 水星 | 188.2 | 167 | 12.7% | 4.8% |
| 地球 | 13.9 | 15 | 7.2% | 0.4% |
| 火星 | −40.6 | −65 | 37.5% | 11.7% |
| 木星 | −147.3 | −110 | 33.9% | 22.9% |
| 土星 | −180.2 | −140 | 28.7% | 30.2% |
| 天王星 | −207.6 | −195 | 6.5% | 16.1% |
| 海王星 | −220.8 | −200 | 10.4% | 28.4% |

用摄氏度计算，范围为 6.5% 至 37.5%，截去小数后与论文的 6–37% 相同。用开尔文计算为 0.4% 至 30.2%，差异最大的行星也由火星变为土星。同样是地球的 1.1 度偏差，用摄氏度计算是 7.2%，用开尔文计算是 0.4%。

论文中太阳宜居带的宽度 0.51 AU 和中点 0.85 AU 可以用同一方法得到，说明计算方法有效。

判断：数值相符，但这一百分比取决于所选的温标。

## 依据

- 论文：[Galaxies 12 (2024) 86](https://doi.org/10.3390/galaxies12060086)，式 (1)、第 2.6 节和第 3 节。
- 行星温度：[NASA Solar System Temperatures](https://science.nasa.gov/resource/solar-system-temperatures/)，原作者于 2026 年 12 月 23 日读取。
- 行星轨道：[JPL 近似根数表](https://ssd.jpl.nasa.gov/planets/approx_pos.html)，表 1。

## 不确定之处

- 论文没有列出计算所用的输入，“用摄氏度计算”是由数值吻合推断的。
- 太阳温度取 5778 K 时，摄氏度的范围变为 5.3% 至 37.9%。
- 论文按 0 至 100 °C 划分宜居带，不受温标影响。

## 待解决

由其他账号重新计算表中的差异，并验证本记录。
