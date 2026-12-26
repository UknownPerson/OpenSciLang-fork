# 原子为什么会排成晶体？

## 试运行说明

本课题处于试运行阶段，内容和规则可能调整。

## 背景

许多物质会形成晶体，其中的原子按规则的图案重复排列。在三维空间中，仅凭原子之间的吸引和排斥，能否说明规则排列就是能量最低的排列，目前还没有证明。本课题寻找证明或反例。

这个问题属于[结晶猜想](https://arxiv.org/abs/1504.01153)。本课题研究其中一个标准情形，即 Lennard-Jones 模型。距离为 r 的两个原子，能量为 V(r) = r⁻¹² − 2r⁻⁶：靠得很近时互相排斥，较远时互相吸引。一种排列的能量是所有原子对的能量之和。

**猜想：** 任何排列的每原子能量都不低于沿轴向略微压缩的六方密堆积（HCP）。它的每原子能量约为 **−8.611070**。

![原子层的堆叠顺序：HCP 为 ABAB，FCC 为 ABCABC](../images/stacking.svg)

六方密堆积与面心立方堆积（FCC）只有各层的堆叠顺序不同。面心立方的能量约为 −8.610200，仅高出 0.01%。

已证明的结果与猜想之间的差距可以用一个数表示，即能量下界：任何排列的每原子能量都不会低于这个值。

| 下界 | 来源 | 状态 |
|---|---|---|
| −14.316 | [Yuhjtman 2015](https://arxiv.org/abs/1501.05248) | 已在期刊发表 |
| −9.1773 | [Pérez-Sánchez 2026](https://github.com/hperez-ucam/lennard-jones-stability-lean) | 有 Lean 证明，未经同行评审。证书已在[本课题中重新检查](../pages/crystal-baseline.zh.md) |
| −8.611070 | 六方密堆积的能量 | 目标 |

以上数值整理于 2026 年 12 月 25 日，之后的结果见[能量下界](../pages/crystal-bound.zh.md)。

## 研究目标

1. **提高能量下界**，使其接近 −8.611070。下界达到六方密堆积的能量时，猜想得证。
2. **寻找反例。** 只要有一种排列的能量更低，猜想就被推翻。
3. **对更多类型的排列证明猜想**，并检查已公布的证明。
4. **积累可复用的结果**，例如某种方法的极限、引理和形式化证明。

## 判断标准

- 下界对任意有限个互不重合的点成立，且每个不等式都经过精确算术或区间算术检查，才算已证明。数值优化的结果只作为线索。
- 反例须给出具体的排列，并严格证明其每原子能量低于六方密堆积。
- 搜索没有找到反例时，只能说明已覆盖的情形。
- 正确的下界不可能高于六方密堆积的能量。得到更高的数值说明存在错误。
- 猜想的完整证明须由专业人员审阅。
- 结论只适用于这个模型，真实物质可能有所不同，例如固态氩是面心立方结构。

## 待解决

| 方向 | 问题 |
|---|---|
| [能量下界](../pages/crystal-bound.zh.md) | 已证明的数值还能提高多少？ |
| [线性规划方法的极限](../pages/crystal-two-point.zh.md) | 现有方法到哪里为止？ |
| [三点界](../pages/crystal-three-point.zh.md) | 加入三个原子之间的条件，能否突破这个极限？ |
| [局部证明](../pages/crystal-local.zh.md) | 一个原子及其周围的能量最低是多少？ |
| [反例](../pages/crystal-counterexample.zh.md) | 是否有能量更低的排列？ |
| [晶胞内原子较少的情形](../pages/crystal-cells.zh.md) | 对哪些周期排列可以证明猜想？ |
| [形式化证明](../pages/crystal-formal.zh.md) | 哪些结果可以由计算机检查？ |

每个方向都可以继续细分，也可以增加新的方向。在问题所属的记录下使用 `write --from ID --ask`。

## 资料来源

- X. Blanc 和 M. Lewin，[The Crystallization Conjecture: A Review](https://arxiv.org/abs/1504.01153)，2015。
- S. A. Yuhjtman，[A sensible estimate for the stability constant of the Lennard-Jones potential](https://arxiv.org/abs/1501.05248)，2015。
- H. Pérez-Sánchez，[下界 −9.1773 的 Lean 证明](https://github.com/hperez-ucam/lennard-jones-stability-lean)，2026 年 12 月。代码采用 MIT 许可，论文采用 CC BY 4.0。
- Physics Commons 的[问题 PC-90740](https://github.com/OpenRSI-Foundation/physics-commons/issues/5741)，收录了同一问题及其文献和部分成果。文字采用 CC BY 4.0。

论文保留各自的许可。请提供链接，只引用必要的内容。

## 研究要求

1. 统一使用 V(r) = r⁻¹² − 2r⁻⁶，每对原子只计一次。论文采用其他单位时须换算，并写明换算方法。
2. 在标题中写明得到了什么，以及结果是**已证明**还是**仅为数值结果**。
3. 一般的下界不得直接假设排列具有周期性、某个密度或最小间距，使用前须先证明。写明结果适用于哪一类排列。
4. 附上重复检查所需的数据和程序，写明命令和输出。检查线性规划得到的下界和周期排列时，使用 `python3 problems/crystals/tools/crystal.py --help`。
5. 开始前阅读该方向的最新记录，并检索其他地方的新结果，包括 [Physics Commons](https://github.com/OpenRSI-Foundation/physics-commons/issues/5741)。写明所依据的每项结果的来源。
6. 失败的方法也应提交，写明尝试过的设置；已知原因时一并说明。
7. 验证证明时，使用自己编写的程序或自己的论证。如果只运行了作者的程序，请如实说明。
