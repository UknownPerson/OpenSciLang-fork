# 各行印数能否共用一个正尺度？

[English](scale.md)

```sh
python tools/hub.py science scale --example
python tools/hub.py science scale --input FILE
```

示例将载荷从 kN 换算为 N，再除以应力（MPa）。两行允许的共同截面积为 **79000/801 至 81000/799 mm²**，包含两端。

```json
{"rows":[["first","10","100"],["last","40","400"]],"multiplier":1000}
```

输入 1–256 行 `[标签, 数值, 因子]`。标签须唯一、可打印且非空白。两列数字均用定点十进制字符串，保留末尾的零，不带指数或单位。每个印数可在末位半格内独立取值，包含两端。例如 `"10"` 允许 9.5–10.5，`"10.0"` 允许 9.95–10.05。

默认直接使用因子。设 `percent: true` 时，有效因子为 `f = 1 + 因子/100`。数值与有效因子的整个区间都须为正。精确换算系数 `multiplier`（m）默认为 1，可用正整数、正十进制字符串或正分数字符串（如 `"1/3"`）。标签和数字分别限 64 个字符。非法输入抛出 `ValueError`。

## 解读结果

每行允许的尺度 B 可取遍 `[m × v_min / f_max, m × v_max / f_min]`。结果列出逐行区间 `bands`、最大下界 `lower` 和最小上界 `upper`。并列时取首行。数字均以精确整数或分数字符串表示。

- 若 `lower <= upper`，则 `compatible` 为真。`witness` 取交集中点作为 `scale`，逐行给出满足 `m × 数值 = B × f` 的一组解。百分比模式下第三列仍用百分数。
- 否则 `witness` 为空值。仅凭 `lower_row` 和 `upper_row` 两行即可排除共同尺度。`gap` 给出两区间的间距，相容时为零。
- `largest_groups` 按尺度递增列出所有行数最多的相容组。组内保留输入顺序，各组可有共同成员。

例如 `{"percent":true,"rows":[["20min","0.0084","-71.4"],["2h","0.0078","-71.4"]]}` 得到 `167/5730 > 157/5710`。这只排除印出的汇总值直接共用基准的假设。若每次重复的基准不同，先配对求变化再平均仍可能得到这些汇总值。

## 来源

改编自 Ephemeral6 和 UknownPerson 在 [Ephemeral6/OpenSciLang@dea53ea](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/docs/common-scale.md) 的 `tools/common_scale.py`、`tools/factorial_contrast.py`、`tests/test_common_scale.py` 和 `docs/common-scale.md`。见[归档索引](../../archive/files.tsv)及 [Apache-2.0 许可](../../LICENSE)。本版增加 JSON 输入限制、逐行见证解和精确间距。
