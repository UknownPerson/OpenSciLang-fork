# 表格算术与舍入区间

[English](tables.md)

```sh
python tools/hub.py science tables --example
python tools/hub.py science tables --input FILE
```

每个 JSON 对象核对一行或一列。内置反例如下。

```json
{"mode":"sum","values":["1.2","2.3"],"reported":"3.8"}
```

最大可能和为 3.60，报告值下界为 3.75，仍差 0.15。把 `reported` 改成 `"3.5"` 即为相容的正对照。

`values` 和 `reported` 中的十进制字符串保留末尾零，每个数可独立浮动末位半格，含两端。
例如 `"2"` 允许 [1.5, 2.5]，`"2.0"` 允许 [1.95, 2.05]，JSON 整数 `2` 表示精确值。请统一单位，省略百分号。

| 模式 | 算法 |
|---|---|
| `sum`、`mean` | 1 至 256 个数的和或算术均值 |
| `weighted_mean` | 加权均值，需提供等长的精确正权重 `weights`，如 `[1,"0.5","1/3"]` |
| `ratio`、`percent` | 输入 `[x,y]`，分别计算 x/y、100x/y |
| `percent_change` | 输入 `[新值,旧值]`，计算 100(新值/旧值 − 1) |

分母区间不能含零。字符串最多 64 个字符，整数最多 64 位十进制数字，权重分母的最小公倍数最多 512 个二进制位。浮点数、指数写法等非法输入引发 `ValueError`。

`center` 按印数中心计算。`reachable` 由求和的上下界或商的四个角点确定，与报告区间 `reported` 的交集为 `overlap`。
相容时 `compatible` 为真，`witness` 给出一组可行输入。否则交集和可行输入均为 null，`gap` 给出最小间隔。计算值以精确有理数字符串表示。
`requires_tie` 为真表示必须取舍入中点才相容，具体舍入规则可能排除该解。区间仅反映显示精度，不能给出统计置信度、判断差异原因或保证有关联的单元格同时可行。

## 来源

改编自 Feynman724 的[汇总算法](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/tools/table_arithmetic.py)及[测试](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/tests/test_table_arithmetic.py)，
舍入区间参考 UknownPerson 和 Ephemeral6 的[实现](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/tools/factorial_contrast.py)。
见[归档索引](../../archive/files.tsv)和 [Apache-2.0 许可](../../LICENSE)。本版新增精确计数、比值类运算和舍入中点标记。
