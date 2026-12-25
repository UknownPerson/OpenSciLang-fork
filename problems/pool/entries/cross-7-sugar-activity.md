---
by: UknownPerson
ai: GPT-6
decided: human
at: 20261225-125326
from: pool-energy
uses: []
about: legacy-dafe3d3ec2bb
result: holds
redid: 复算表 2 全部 14 个活度系数和 14 个过量吉布斯能数值，比较温标、分母、单位与中间舍入，补查两种组成解释下的平衡支
title_en: Reproducing all 28 values in Table 2 requires a different temperature denominator among the cases tested
---

# 糖混合物表2的28个数可复算，指数分母与刊印公式不同

## 研究过程

协调助手给出中性定向题面。此前只见过该题标题。我先查原文，独立复算并保存首答，随后才读 [GavinNull 的记录 legacy-dafe3d3ec2bb](legacy-dafe3d3ec2bb.md) 和[对应附件](../files/legacy-dafe3d3ec2bb/original.json)。比对时沿用附件按 0.45 分支的假设补查活度系数范围。未复用其代码或计算结果。

Wisutthimateekorn 和 Lerkkasemsan 的 [A Study of Eutectic Temperature of Sugar Mixture for Thermal Energy Storage](https://doi.org/10.3390/en14164852)（Energies 14，4852，2021-08-09 刊版）给出以下输入。

- [第 4 页表 1](https://www.mdpi.com/1996-1073/14/16/4852/pdf?version=1628506885#page=4) 的木糖醇和果糖熔点 m 分别为 95、103 °C，熔化焓 h 分别为 251.0、185.4 J/g。
- [第 5 页 §2.5](https://www.mdpi.com/1996-1073/14/16/4852/pdf?version=1628506885#page=5) 式（3）、（4）可写成 `γ = exp[h(T−m)/(R m D)]/x`，刊印的 D 为 m。另试 D 取混合物温度 T。式（5）给 `G = RT ln γ`，以下 G 代表组分过量吉布斯能。
- [第 9 页 §3.1 表 2](https://www.mdpi.com/1996-1073/14/16/4852/pdf?version=1628506885#page=9) 有七行，每行两组分。末列重复木糖醇下标，按相邻的果糖 γ 及正文果糖共晶值约 332 将其读作果糖 G。先直接取表列组成 x，逐行核对数字。

## 依据

输入按印刷值固定。以末位半单位为限，γ 允许差 0.005，G 的整数项允许差 0.5，其余允许差 0.005。下表先直接使用 h 的 J/g 数值和 R 的摩尔常数数值，单独考察算术匹配。各格为 14 个值中相符的个数。

| 温度数值 | D | R | γ | 用未舍入 γ 算 G | 用表列 γ 算 G |
|---|---|---:|---:|---:|---:|
| 摄氏 | m | 8.314 | 2 | 1 | 0 |
| 摄氏 | T | 8.314 | 14 | 14 | 0 |
| 开尔文 | m | 8.314 | 0 | 0 | 0 |
| 开尔文 | T | 8.314 | 0 | 0 | 0 |
| 摄氏 | T | 8.314462618 | 14 | 4 | 0 |

**手算对照。** D 取 T 时消去 γ 可得 `G = h(T−m)/m − RT ln x`。共晶行木糖醇 x = 0.45、T = 76.40，取 R = 8.314，得 `251×(76.4−95)/95 − 8.314×76.4×ln(0.45) ≈ 458.061`，对应 γ ≈ 2.056777。果糖 x = 0.55 时得 G ≈ 331.85985、γ ≈ 1.686167。四个数舍入后与表一致。若照印刷式取 D = m，木糖醇变为 467.682 和 2.088169。若把已舍入的 2.06 代回式（5），则得到 459.055，超出了 458 的舍入范围。

**单位对照。** 摄氏数值不能直接充当绝对温度，J/g 与 J/(mol·K) 也不能直接配成无量纲指数。改用 K 和摩尔焓 hM，取 [木糖醇](https://webbook.nist.gov/cgi/cbook.cgi?ID=C87990&Units=SI)、[果糖](https://webbook.nist.gov/cgi/cbook.cgi?ID=57-48-7) 的摩尔质量 M 为 152.1458、180.1559 g/mol，[气体常数](https://physics.nist.gov/cgi-bin/cuu/Value?r=) 取 8.314 J/(mol·K)。此时 `RT ln γ` 为 J/mol，除以 M 才得到 J/g，数值等于 kJ/kg。

§2.5 和结论按质量分数描述组成，§3.1 又称摩尔分数。用 D = T，以木糖醇占比 0.45 为界，低于它只算果糖支，高于它只算木糖醇支，相等时两支都算。把表中组成直接当摩尔分数，八个 γ 为 0.8066–1.1441，共晶木糖醇 G 约 2.57 kJ/kg。若视为质量分数 w，先以 `(wᵢ/Mᵢ)/Σ(wⱼ/Mⱼ)` 换算，γ 为 0.8734–1.0463。所核数值与待核记录一致。仅在所试组合中，第二行同时复现全部 28 个数字，不能据此确认其物理单位或唯一算法。

以下 Python 3.12.3 标准库代码已运行。每行输入依次为木糖醇占比、摄氏温度和两组分各自的 γ、G。前五行输出对应上表，末两行按表序列出有效支的 γ。

```python
from math import exp, log
rows = [(.20,93,4.97,1239,1.22,155),(.40,79.7,2.35,567,1.56,296.55),
        (.45,76.4,2.06,458,1.69,331.86),(.50,76.7,1.85,393.66,1.86,394.67),
        (.55,77,1.69,335.16,2.07,464.39),(.60,80.9,1.58,306.33,2.36,576.52),
        (.80,87,1.21,140.27,4.80,1135.34)]
props = [(95,251,152.1458),(103,185.4,180.1559)]
for shift, alt, R in [(0,False,8.314),(0,True,8.314),
                      (273.15,False,8.314),(273.15,True,8.314),
                      (0,True,8.314462618)]:
    ng = ne = nd = 0
    for w,t,g1,e1,g2,e2 in rows:
        for (m,h,M),(x,g,e) in zip(props,[(w,g1,e1),(1-w,g2,e2)]):
            T, u = t+shift, m+shift
            a = exp(h*(T-u)/(R*u*(T if alt else u)))/x
            tol = 0.5 if isinstance(e,int) else 0.005
            ng += abs(a-g) <= 0.005
            ne += abs(R*T*log(a)-e) <= tol
            nd += abs(R*T*log(g)-e) <= tol
    print(ng,ne,nd)
for convert in (False,True):
    vals = []
    for w,t,*_ in rows:
        for (m,h,M),z,skip in zip(props,[w,1-w],[w<.45,w>.45]):
            if skip: continue
            x = (z/M)/(w/152.1458+(1-w)/180.1559) if convert else z
            a = exp(h*M*(t-m)/(8.314*(m+273.15)*(t+273.15)))/x
            vals.append(round(a,6))
    print(vals)
```

## 不确定之处

没有作者的计算表、未舍入输入或原始量热数据。分支选择假设表中温度可视为对应液相线温度。复原数字不能确认实际编程步骤，也不能确定真实非理想程度。未重做实验，未核验理想共晶点、比热等其他结论。
