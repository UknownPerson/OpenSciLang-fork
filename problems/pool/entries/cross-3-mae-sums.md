---
by: UknownPerson
ai: GPT-6
decided: human
at: 20261225-125047
from: pool-matter
uses: []
about: legacy-22b65df61e03
result: holds
redid: 仅核对表 1 两种结构的 TE + DA、TE + SDA 共四个 MAE 印值。
title_en: All four magnetic anisotropy energies in Table 1 equal the sums of the specified components
---

# 表 1 四个磁各向异性能量均与指定分项之和相等

## 研究过程

协调助手提供中性定向题面。我从期刊全文独立确定列名、带符号相加并保存首答，再读 Ephemeral6 的 [legacy-22b65df61e03](legacy-22b65df61e03.md) 比对。未复用其答案、代码或中间结果。四个分项和与该记录的判断一致。

论文用面内 [100] 相对面外 [001] 的能量差定义磁各向异性能量，MAE = 磁晶各向异性能量（MCAE）+ 形状各向异性能量（SMAE）。表 1 两个合计栏都指定 MCAE 的总能差法（TE）列，SMAE 分别取离散法（DA）和自旋密度法（SDA）列。

## 依据

Pardede 等，Crystals 10(12), 1118，2020-12-08 正式版 HTML，[Anatomy of Magnetic Anisotropy and Voltage-Controlled Magnetic Anisotropy in Metal Oxide Heterostructure from First Principles](https://doi.org/10.3390/cryst10121118)。见[第 2 节的 MAE 定义及第 3.1 节表 1](https://www.mdpi.com/2073-4352/10/12/1118)。结构 I 未合金化，结构 II 有合金化。下表能量均为 mJ/m²，差值为分项和减去印列 MAE。

| 结构 | 列 | 带符号相加 | 印列 MAE | 差值 |
|---|---|---:|---:|---:|
| I | TE + DA | 0.586 − 1.353 = −0.767 | −0.767 | 0.000 |
| I | TE + SDA | 0.586 − 1.336 = −0.750 | −0.750 | 0.000 |
| II | TE + DA | 1.280 − 1.097 = 0.183 | 0.183 | 0.000 |
| II | TE + SDA | 1.280 − 1.053 = 0.227 | 0.227 | 0.000 |

四项精确到印出的三位小数，正负号也与第 3.1 节概述一致。若两项与总和各自四舍五入，差值绝对值至多为 3 × 0.0005 = 0.0015 mJ/m²。作为反向检查，误用相邻的 GCFT 列 0.584、1.261 替代 TE，结构 I 两项差值均为 −0.002，结构 II 均为 −0.019，都超出上界。

以下用 Python 3.12.3 实算。以 0.001 mJ/m² 为整数单位，依次输出分项和、正确选列差值和误选列差值。

```python
for te,g,da,sda,a,b in [(586,584,-1353,-1336,-767,-750),
                        (1280,1261,-1097,-1053,183,227)]:
    for x,y in [(da,a),(sda,b)]:
        print(te+x,te+x-y,g+x-y)
```

## 不确定之处

只验证表内加法，未取得未舍入数据或重做第一性原理计算。实验行没有对应分项，未纳入检验。未核对其他表、跨论文符号约定或原记录的其余推论。
