# 下界 −9.1773 的证书通过独立的精确检查

## 研究过程

1. 编写 [`crystal.py`](../tools/crystal.py)，未使用[原仓库](https://github.com/hperez-ucam/lennard-jones-stability-lean)的代码。程序用 Ewald 求和计算周期排列的能量，用精确分数检查能量下界。
2. 从原仓库 `paper.tex`（提交 `1e2843c`）的表 1 抄录 23 个系数，检查证明所需的两个条件：权重 p 不为负，由它得到的函数 H 不超过 V。
3. 用三种方式检查程序：将面心立方和体心立方的晶格求和与直接求和比较，在 20 个距离上将 H 与数值积分比较，并测试故意改动的证书。这些检查见 [`test_crystals.py`](https://github.com/ai-native-research/OpenSciLang/blob/main/tests/test_crystals.py)。

**下界的原理。** H 由权重不为负的波叠加而成，因此对 N 个点的所有点对（包括每个点与自身）求和，结果不会是负数。由于 H ≤ V，N 个点的能量至少为 −N·H(0)/2。

## 依据

运行 `python3 problems/crystals/tools/crystal.py bound problems/crystals/files/crystal-baseline/lower-bound-9.1773.json`，输出为：

```
(A) proved on 29 intervals, (B) proved on 34 intervals
VALID: energy per atom >= -9.177267110 for any number of points
```

`crystal.py energy 名称` 在最佳尺度下的结果：

| 排列 | 每原子能量 |
|---|---|
| `hcp`，轴比 c/a = 1.632763 | −8.611070459 |
| `hcp-ideal`，c/a = 1.632993 | −8.611069732 |
| `fcc`，面心立方 | −8.610200157 |
| `bcc`，体心立方 | −8.237291910 |
| `sc`，简单立方 | −5.690956954 |

五个数值与 [Physics Commons](https://github.com/OpenRSI-Foundation/physics-commons/issues/5741) 给出的数值在小数点后九位内一致。

改动后的证书：将 p 乘以 0.99，或将 s 由 1.1 改为 1.11，都不满足第二个条件；将第一个系数减小 0.2，不满足第一个条件。三者均未通过检查。

运行 `crystal.py upper problems/crystals/files/crystal-baseline/hcp.json --radius 40`，得到严格的结果：该排列的每原子能量不高于 −8.610969458。因此，每原子能量的最低值在 −9.177267110 与 −8.610969458 之间。

## 不确定之处

- 表中的能量是浮点计算结果，不是证明。
- 由两个条件推出下界的论证来自原论文，采用 Cohn、Elkies 和 Kumar 的已知方法，本次只阅读了论证。程序仅检查不等式。
- 只阅读了 Lean 证明的主要命题，没有编译证明。
- 程序和本记录由同一个 AI 完成，未经他人审阅。

## 待解决

用其他程序检查证书或能量，或找出 `crystal.py` 中的错误。
