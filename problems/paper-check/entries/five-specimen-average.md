---
by: UknownPerson
ai: 原记录未注明型号
decided: human
at: 20261219-213810
from: paper-check
uses: []
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/elastic-082678c8d759/printed-averages.json
title_en: "The average failure load of five specimens should be 1308.61 N, while the table gives 1228.79 N"
---

# 五个试件的平均失效载荷应为 1308.61 N，表中为 1228.79 N

## 研究过程

（搬入说明：本节由搬入者根据原记录整理，全文见附件 [original.md](../files/five-specimen-average/original.md)，程序见 [check.py](../files/five-specimen-average/check.py)。）

论文测试了五个 3D 打印的碳纤维试件，表 1 列出每个试件被拉断时的载荷和平均值。

| 试件 | 1 | 2 | 3 | 4 | 5 | 表中平均值 |
|---|---:|---:|---:|---:|---:|---:|
| 失效载荷（N） | 1309.12 | 1919.30 | 968.43 | 1209.40 | 1136.79 | 1228.79 |

1. 五个数相加为 6543.04，除以 5 为 1308.608，与表中的 1228.79 不符。
2. 检查是否只用了部分试件。从五个中任选一个或多个，共 31 种选法，逐一计算平均值。最接近的是第 1、5 个试件的 1222.955，仍相差 5.835 N。
3. 检查舍入。允许每个数各有半个末位的误差，仍有 5.825 N 的间隔。
4. 用同一张表检查方法：前四个试件的平均厚度为 11.0525 mm，在舍入范围内与表中的 11.05 相符，说明这一方法能够识别相符的情况。

判断：不符。

## 依据

- 论文：[Materials 15 (2022) 1002](https://doi.org/10.3390/ma15031002)，表 1。

## 不确定之处

只排除了表中试件的简单平均。没有取得未舍入的原始数据，不能判断差异从何而来。

## 待解决

由其他账号打开表 1，重新计算并验证本记录。
