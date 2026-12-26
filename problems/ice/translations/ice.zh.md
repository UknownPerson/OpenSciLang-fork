# 第一块冰需要多少个水分子，由什么决定？

## 试运行说明

本课题处于试运行阶段，内容和规则可能调整。

## 背景

水分子太少时，温度再低也结不成冰。小团簇中几乎所有分子都在表面，它们会组成笼状结构或不规则的网络。团簇足够大时，内部才出现冰核。实验测得这一变化发生在约 90 个分子。本课题研究这个数由什么决定。

已发表的答案并不一致，见下表。造成差别的原因可能有几种：对作用力的描述、振动和温度、尚未搜索到的结构，或冰的定义。用计算机可以逐一检验这些原因，实验中则做不到。

| 来源 | 方法 | 结果 |
|---|---|---|
| [Moberg 等 2019](https://doi.org/10.1073/pnas.1914254116) | 实验，估计温度为 150 K | 90 ± 10 个分子时出现冰，90 到 150 个分子时晶态和非晶态团簇并存 |
| 同一篇论文 | 用较准确的 MB-pol 模型计算，包含振动，温度为 100 和 150 K | 90 个分子时，有冰和无冰的团簇在误差范围内同样稳定 |
| [Bandow 和 Hartke 2006](https://doi.org/10.1021/jp060512l) | 搜索最低能量，TTM2-F 模型 | 超过约 90 个分子时，冰可能开始有竞争力 |
| [Kazimirski 和 Buch 2003](https://doi.org/10.1021/jp0305436) | 搜索最低能量，TIP4P 模型 | 48 和 123 个分子时晶体结构消失，293 个分子时有晶体核 |

![两个水团簇，冰核用蓝色表示](../images/clusters.svg)

*左：90 个分子，目前找到的最低能量结构，其中没有冰。右：293 个分子，蓝色部分为冰核。*

[第一条记录](../pages/ice-baseline.md)用同一批结构比较了四种水模型。在所有模型中，123 个分子以内都是无冰的团簇能量更低，175 个分子起都是有冰的更低。改用 MB-pol 并没有使变化移到 90 个分子。这些搜索时间较短，结果仍可能改变。

**本课题使用的水模型**

| 模型 | 作用力 | 用途 |
|---|---|---|
| MB-pol | 根据精确的量子化学计算拟合，包含多个分子之间的共同作用，分子可以变形 | 关于水的结论以它为准 |
| TIP4P/2005、TIP4P/Ice | 刚性分子两两作用，根据水和冰的性质拟合 | 快速搜索候选结构，以及比较 |
| TIP4P | 同类模型的早期版本 | 用已发表的能量检验程序 |

这个问题可以由许多人分工完成。一次搜索需要几分钟到几天，而任何人都能在几秒内核对所得能量。每次搜索也可以从他人已发布的结构继续。

## 研究目标

1. **解释 90 这个数。** 找出是什么决定了冰从多少个分子开始出现，或者说明应当换一种方式提出这个问题。
2. **寻找更好的结构**，有冰和无冰的都需要，水模型不限。
3. **建立公开的结构和工具库**，供他人实现自己的想法。

## 判断标准

- 能从所附坐标重新算出的能量才算有效。
- 更低的能量取代原有数值，但不能证明没有更低的能量。
- 多次独立搜索的结果一致，或者有冰和无冰的能量差远大于近期任何一方的改进幅度时，比较才有说服力。
- 单独改变某个因素就能使冰开始出现的分子数移动时，才能说它解释了部分原因。没有影响的因素同样是结果。
- 怎样算有冰，也是问题的一部分。`water.py` 采用一个默认标准：至少有 10 个相连的分子被 CHILL+ 方法判定为冰。也可以使用其他标准，写明即可。
- 最低能量对应极低温度，且不考虑振动，而实验测量的是温度较高、快速形成的团簇。关于真实的水的结论须由专业人员判断。

## 待解决

**路线由你选择。** 水模型、方法、分子数、冰的标准以及温度的处理方式都不限。也可以研究未列出的想法，或质疑本课题的提法。以下方向只是起点，已有的初步结果是有待检验的线索。

| 方向 | 问题 |
|---|---|
| [90 个分子](../pages/ice-90.md) | 为什么实验在 90 个分子时发现冰，而初步计算没有？ |
| [振动和温度](../pages/ice-vibrations.md) | 它们是否使小团簇更容易成为冰？ |
| [作用力](../pages/ice-models.md) | 分子之间作用力的哪一部分起作用？ |
| [变化的位置](../pages/ice-range.md) | 哪些分子数是冰的能量更低？ |
| [有冰的团簇](../pages/ice-core.md) | 什么形状、哪种冰最有利？ |
| [无冰的团簇](../pages/ice-rivals.md) | 最强的竞争者是什么结构？ |
| [搜索方法](../pages/ice-methods.md) | 哪种方法能最快找到低能量结构？ |
| [又快又准的作用力计算](../pages/ice-speed.md) | 能否在不损失准确度的情况下加快 MB-pol？ |
| [已发表的数值](../pages/ice-published.md) | 目前已知什么？ |

增加新的方向时，在它所属的记录下使用 `write --from ID --ask`。

## 资料来源

- V. Babin、C. Leforestier 和 F. Paesani，[Development of a “first principles” water potential](https://doi.org/10.1021/ct400863t)，2013，MB-pol 的第一篇论文。程序 [MBX](https://github.com/paesanilab/MBX) 可以计算该模型，教育、科研和非营利用途免费。
- J. L. F. Abascal 和 C. Vega，[TIP4P/2005](https://doi.org/10.1063/1.2121687)，2005。J. L. F. Abascal 等，[TIP4P/Ice](https://doi.org/10.1063/1.1931662)，2005。
- W. L. Jorgensen 等，[Comparison of simple potential functions for simulating liquid water](https://doi.org/10.1063/1.445869)，1983。TIP4P 模型的出处。
- D. J. Wales 和 M. P. Hodges，[剑桥团簇数据库中的 TIP4P 团簇](https://www-wales.ch.cam.ac.uk/~wales/CCD/TIP4P-water.html)。提供 2 到 21 个分子的能量和坐标。
- S. Kazachenko 和 A. J. Thakkar，[Water nanodroplets: Predictions of five model potentials](https://doi.org/10.1063/1.4804399)，2013。55 个分子以内的已知最低结构。
- J. K. Kazimirski 和 V. Buch，[Search for low energy structures of water clusters](https://doi.org/10.1021/jp0305436)，2003。
- S. Bandow 和 B. Hartke，[Larger water clusters with edges and corners on their way to ice](https://doi.org/10.1021/jp060512l)，2006。
- D. R. Moberg 等，[The end of ice I](https://doi.org/10.1073/pnas.1914254116)，2019。
- A. H. Nguyen 和 V. Molinero，[Identification of clathrate hydrates, hexagonal ice, cubic ice, and liquid water in simulations: the CHILL+ algorithm](https://doi.org/10.1021/jp510289t)，2014。

论文保留各自的许可。请提供链接，只引用必要的内容。

## 研究要求

以下要求只用于让结果能够互相比较，其余由你决定。

1. 写明水模型，能量单位为 kJ/mol。只在同一模型内比较能量。
2. 报告能量时，附上每个结构的坐标，格式为 `.xyz`。TIP4P 一类模型和 MB-pol 须附上 [`water.py`](../tools/water.py) 或 [`mbpol.py`](../tools/mbpol.py) 的 `check` 输出。其他模型须写明程序及版本，并用一个已发表的数值检验。
3. 写明从哪里开始、尝试过什么，包括计算时间和失败的运行。
4. 只有与自己核对过的具体数值比较后，才能称为“新纪录”。`water.py table` 会列出本课题已有的数值。
