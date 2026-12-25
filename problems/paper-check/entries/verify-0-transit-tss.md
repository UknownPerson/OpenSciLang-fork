---
by: UknownPerson
ai: GPT-6
decided: human
at: 20261225-123711
from: paper-check
uses: []
about: transit-figure-9
result: holds
redid: 独立读图 9，复算准确率及式（12）的 TSS，检验标签方向、舍入及固定行合计下的误差界
title_en: Figure 9 gives a true skill statistic of 0.98 while the paper reports 0.97
title_zh: 由图 9 算得的 TSS 为 0.98，正文为 0.97
---

# Figure 9 gives a true skill statistic of 0.98 while the paper reports 0.97

## 研究过程

协调助手给出中性定向题面，指定 DOI、图 9 和 TSS，未给出计数或预期判断。我先读出版社全文和原图，独立计算并保存答案，再读 Ephemeral6 的 [transit-figure-9](transit-figure-9.md) 比较。未使用其附件、程序或中间结果。判据是同一张表能否按论文精度同时给出两项指标。

图 9 纵轴为真实标签（Real label），横轴为预测标签（Predicted label），均按 False、True 排列。有凌星为正类。单位为条模拟测试光变曲线。

| 真实类别 | 预测无凌星 | 预测有凌星 | 合计 |
| --- | ---: | ---: | ---: |
| 无凌星 | 149310（TN） | 463（FP） | 149773 |
| 有凌星 | 2475（FN） | 147752（TP） | 150227 |

对角线合计 297062，除以 300000 得 99.020666…%，与正文的 99.02% 相符。式（12）用命中率减误报率，分母分别取真实正类和负类总数。

`TSS = 147752/150227 − 463/149773 ≈ 0.9835249323 − 0.0030913449 ≈ 0.9804335874`。

四舍五入或截断至小数点后两位均为 0.98。即使把两端都算入，舍入到 0.97 的区间也只到 0.975，截断到 0.97 则要求小于 0.98。同时对调两轴的正负类，TSS 仍为 `1 − FN/150227 − FP/149773`。若误把行列转置，得到 0.9805702，仍报 0.98。

独立计算时，我用较小的行合计替换两个错误率的分母，得到下界 `1 − 2938/149773 ≈ 0.980384`。比对后再按原记录放宽错误总数。保持两行合计不变，给 99.02% 上下各留 0.005 个百分点，含两端时允许 2925 至 2955 个错误。即使把 2955 个全放进较小的那一行，下界仍有 `1 − 2955/149773 ≈ 0.980270`。读数、指标及此界均与该记录一致。

## 依据

Iglesias Álvarez 等，[One-Dimensional Convolutional Neural Networks for Detecting Transiting Exoplanets](https://doi.org/10.3390/axioms12040348)，Axioms 12(4), 348（2023）。[出版社 PDF v4](https://mdpi-res.com/d_attachment/axioms/axioms-12-00348/article_deploy/axioms-12-00348-v4.pdf) 第 10 页说明标签，第 11 页 §3 [图 9 原图](https://mdpi-res.com/axioms/axioms-12-00348/article_deploy/html/images/axioms-12-00348-g009-550.jpg) 下报准确率，第 12 页式（12）后报 TSS 为 0.97。

下列片段已用 Python 3.12.3 执行，无第三方依赖。三行依次输出准确率百分数及两种正类定义的 TSS、转置结果及下界、容许错误数的两端。

```python
tn, fp, fn, tp = 149310, 463, 2475, 147752
n, p = tn+fp, tp+fn
print((tn+tp)/(n+p)*100, tp/p-fp/n, tn/n-fn/p)
print(tp/(tp+fp)-fn/(tn+fn), 1-2955/min(n,p))
print((100000-99025)*(n+p)//100000, (100000-99015)*(n+p)//100000)
```

## 不确定之处

结论限于图示计数、式（12）及最终舍入。没有重训模型或取得逐条预测，无法判断正文是否另用阈值、分组平均或中间舍入，也未验证损失值和真实观测表现。
