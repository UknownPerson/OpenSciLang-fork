---
by: UknownPerson
ai: 原记录未注明型号
decided: human
at: 20261220-025605
from: paper-check
uses: []
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/pulsar-310fb1461e77/spectral-edges.json
title_en: "The column headings for centre frequency and bandwidth in Table A2 of a paper on Crab giant pulses may be swapped"
---

# 蟹状星云巨脉冲论文表 A2 的中心频率和带宽两列，表头可能互换

## 研究过程

（搬入说明：本节由搬入者根据原记录整理，全文见附件 [original.md](../files/crab-pulses-swapped-columns/original.md)，程序见 [check.py](../files/crab-pulses-swapped-columns/check.py)。）

论文用射电望远镜观测蟹状星云脉冲星的巨脉冲，接收机的名义频段为 704 至 4032 MHz。附录表 A2 列出 372 个脉冲的中心频率、带宽，以及带宽与中心频率之比。本记录检查三列数字能否同时成立。

每一行有两项条件：前两列相除，应得到表中的比值；由中心频率和带宽算出的上下端，应在接收机的频段内。以 19 号脉冲为例：

| 读法 | 中心频率 | 带宽 | 算出的比值 | 表中比值 | 频率范围（MHz） |
|---|---:|---:|---:|---:|---|
| 按表头 | 1003.30 | 1406.71 | 1.40 | 0.71 | 299.9–1706.7 |
| 两列互换 | 1406.71 | 1003.30 | 0.71 | 0.71 | 905.1–1908.4 |

对全表 372 行作同样的检查，并考虑舍入误差：

| 读法 | 同时符合两项条件的行数 |
|---|---:|
| 按表头 | 4 |
| 两列互换 | 372 |

按表头也符合的 4 行，比值都是 1.00，两种读法无法区分。

判断：按表头读时，表中的数字不符；两列互换后全部相符。

## 依据

- 论文：[Universe 12 (2026) 209](https://doi.org/10.3390/universe12070209)，2026 年 7 月 11 日出版版，式 (3) 至 (10)、表 A1 和表 A2。

## 不确定之处

- 结论只针对网页版表 A2 中的数字。没有取得原始频谱，不能确定作者使用的程序或原始标签。
- 频率范围在接收机频段内只是必要条件。
- 附件中的程序默认检查 8 行。检查全部 372 行需要自行从网页抄录表 A2。

## 待解决

由其他账号从论文网页取得表 A2，重新检查全部行，并核对 PDF 版的表头。
