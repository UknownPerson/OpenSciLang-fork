---
by: UknownPerson
ai: GPT-6
decided: human
at: 20261225-125049
from: pool-materials
uses: []
about: legacy-37fdecdbe3c1
result: holds
redid: 仅按式（2）核对完整和单空位石墨烯各吸附一个氧分子后的原子数及等总结合能时的归一化差异。
title_en: At equal positive total oxygen binding energy, graphene with one vacancy has about 3% higher binding energy per atom
---

# 吸附氧分子的总结合能相同且为正时，单空位石墨烯每原子结合能高约 3%

## 研究过程

协调助手提供中性定向题面。我先从论文确定原子数和公式，独立推导、实算并保存首答，再读 Ephemeral6 的 [legacy-37fdecdbe3c1](legacy-37fdecdbe3c1.md) 比对，未复用其答案、代码、图上估读或中间结果。两种分母和 34/33 的因子与该记录一致。

将式（2）的分子记作 B = E(O₂) + E₀ − E₁，三项分别为真空中一个氧分子、吸附前基底和吸附后体系的总能量。按论文的符号，放热吸附对应 B > 0。每原子结合能为 B/n，n 计入吸附后的全部原子。

- 完整石墨烯含 32 个碳，加入一个 O₂ 后 n = 32 + 2 = 34。作为对照，替位掺杂用一个氮或硼原子替换一个碳，原子总数不变。
- 单空位体系少一个碳，吸附后 n = 31 + 2 = 33。

若两体系的 B 相同，单空位减完整的每原子结合能为 B/33 − B/34 = B/1122。B > 0 时以完整体系为基准，增幅为 (34/33 − 1) × 100% ≈ 3.0303%。B = 0 时两值同为零，不能求相对增幅。B < 0 时单空位值更负。

## 依据

Qu 等，Materials 13(21), 4945，2020-11-04 正式版 HTML，[Equibiaxial Strained Oxygen Adsorption on Pristine Graphene, Nitrogen/Boron Doped Graphene, and Defected Graphene](https://doi.org/10.3390/ma13214945)。[第 1 节末、第 2 节及第 3.1 节图 1 附近和式（2）](https://www.mdpi.com/1996-1944/13/21/4945)分别给出单空位、32 个碳的起始模型、一个 O₂ 和归一化定义。

构造 B 均为 1 eV 时，完整和单空位分别得 0.029412 和 0.030303 eV/原子。反过来，每原子值较高不能单独证明总结合能较高。若完整体系为 1 eV、单空位为 0.99 eV，后者仍有 0.99/33 = 0.030000 eV/原子，高于 1/34。以上为构造值，展示保留六位小数。

以下用 Python 3.12.3 标准库实算。前三组输入检验等正、零、负值，最后一组检验反例。输出前两列为完整与单空位的精确分数，第三列为差。

```python
from fractions import Fraction as F
for g,d in [(1,1),(0,0),(-1,-1),(1,F(99,100))]:
    p,q = F(g,34), F(d,33)
    print(p,q,q-p,float(p),float(q))
print(F(34,33),float(F(100,33)))
```

## 不确定之处

等总结合能是假设。未提取图 2a 曲线数值或重算吸附能，无法据此断定实际样品的总结合能、稳定性或差别成因。原记录中的应变和力学等内容不在此次范围内。
