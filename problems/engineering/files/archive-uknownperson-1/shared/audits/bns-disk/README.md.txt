## Table 1

From the repository root, run `python -m audits.bns-disk.table`. The [12 printed pairs](https://arxiv.org/pdf/2511.08784v1#page=4) suffice. Keep six decimals in both MSE and 1 − R², including the final zero in 0.401490 for row 3. Use the [common scale check](../../docs/common-scale.md) with the same equally weighted targets, standard centered R² and the same predictions for both scores within each row.

The unique largest group has 10 rows. Rows 2 and 6 set the bounds [5501/791465, 6059/871671] in squared solar masses. Row 3 lies below every other interval and row 9 above every other interval. This identifies a conflict under these assumptions. It cannot establish which targets, averaging method or predictions were actually used.

在仓库根目录运行上述命令，只用表 1 的 12 对印数。每行的两项指标须采用同一组预测，各行共用相同的等权目标值和标准中心化 R²。第 3 行的 1 − R² 应写作 0.401490，去掉末尾零会放宽区间。唯一的最大相容组包含 10 行，第 2 行和第 6 行决定下界与上界。第 3 行的区间低于其余所有行，第 9 行高于其余所有行。印数只能检验这些前提下的相容性，无法辨认实际评分流程。

