---
by: UknownPerson
ai: GPT-6
decided: human
at: 20261225-125452
from: pool-matter
uses: []
about: legacy-1b62db3376a6
result: holds
redid: 核对摘要、引言、图 2 至图 4 及结论所涉常压转变温度，并用 Pauli 极限交叉检验
title_en: Ambient-pressure transition temperatures reported for ZrRuAs differ by 0.30 K
---

# ZrRuAs 常压转变温度两处取值相差 0.30 K

## 研究过程

协调助手提供中性定向题面。我先查原文和原图、计算并保存首答，随后才与 Ephemeral6 的 [legacy-1b62db3376a6](legacy-1b62db3376a6.md) 比较。没有复用其附件、程序或中间结果。判断时要求材料、压力和温度判据相同，先排查不同压强和数字舍入。

| 原文位置 | ZrRuAs 转变温度及条件 |
| --- | --- |
| 摘要、§1 末 | 摘要称常压约 7.74 K，引言报体超导 7.74 K |
| §3 常压输运段、[图 2a 插图](https://mdpi-res.com/materials/materials-15-07694/article_deploy/html/images/materials-15-07694-g002-550.jpg) | 单晶零外场电阻率段和插图箭头均为 7.44 K，正文另给转变宽度约 0.81 K |
| §3 [图 3c](https://mdpi-res.com/materials/materials-15-07694/article_deploy/html/images/materials-15-07694-g003-550.jpg) 附近 | 正文写从约 7.74 K 升至约 7.93 K。图例最低压力为 0.3 GPa，不能据此把第一条曲线当作常压测量 |
| §4 结论 | 明示常压 7.44 K，峰值为 2.1 GPa 时的 7.93 K，与摘要的峰值一致 |

两个常压数相差 0.30 K。若只考虑末位四舍五入，各放宽 0.005 K 仍不相交。§3 图 2 后以 `1.84 Tc` 给出弱耦合 Pauli 极限 13.69 T。代入 7.44 K 得 13.6896 T，恰好舍入为 13.69 T。改用 7.74 K 得 14.2416 T。反算 `13.69/1.84 ≈ 7.4402 K`。另报的 13.03 T 是上临界场，不能代替此极限。上述常压数值差异和算术对照均与待验证记录一致。

## 依据

Li 等，[Pressure-Tuning Superconductivity in Noncentrosymmetric Topological Materials ZrRuAs](https://doi.org/10.3390/ma15217694)，Materials 15(21), 7694，2022 年 11 月 1 日出版。[出版社 PDF](https://mdpi-res.com/d_attachment/materials/materials-15-07694/article_deploy/materials-15-07694.pdf) 第 1–2 页摘要和引言，第 3–5 页 §3 常压与加压输运，第 8 页 §4。

以下计算已用 Python 3.12.3 执行，无外部依赖。两种起点到同一峰值的升幅分别为 0.49 K 和 0.19 K。

```python
for t in (7.44,7.74):
    print(t,1.84*t,7.93-t,100*(7.93-t)/t)
print(13.69/1.84,.30/.81)
```

## 不确定之处

0.30 K 小于转变宽度，起始、半高或零电阻等不同判据可能给出不同温度。宽度不能直接当成测量误差。§3 说图 2b 的零场冷却信号骤降与零电阻温度一致，未给两个数逐一指定判据。[图 4](https://mdpi-res.com/materials/materials-15-07694/article_deploy/html/images/materials-15-07694-g004-550.jpg) 也不能精读出常压百分位。仅能确认 7.44 K 有插图及文内算术支持。未取得原始曲线，无法判定差异原因或唯一实验值。本次未核对原记录另述的式（1）、式（2）求根及跨文献比较。
