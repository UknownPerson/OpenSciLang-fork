# 从分类指标重建计数

[English](classification.md) · [科学计算工具](../science.zh.md)

```sh
python tools/hub.py science classification --example
python tools/hub.py science classification --input data.json
```

## 已知各类的真实样本数

```json
{"report":"A 0.86 0.90 0.88 20\nB 0.89 0.85 0.87 20\naccuracy 0.88 40"}
```

每行依次为类别名、精确率、召回率、F1、真实样本数，支持二分类和三分类。可以追加 accuracy、macro avg 和 weighted avg。每类真实数为正整数，预测数为零时精确率取零。按每一类未舍入的值计算平均数。示例只有一个解，矩阵为 `[[18,2],[3,17]]`，行是真实类别，列是预测类别。把报告中的准确率改为 0.99 即可观察不相容的情况。

默认 `rounded` 允许显示末位半个单位的误差，包含两端，恰好在边界时需另查舍入规则。可设 `"mode":"exact"` 要求完全相等。方法用召回率约束对角线，按列边际和其余指标筛选整数解。三分类在边际固定时用一个非对角元素确定余项。遇到搜索上限返回 `unresolved` 和空计数。只有 `incompatible` 才表示在指定假设下无解。逐格范围 `min` 和 `max` 不保证能同时取得，`best` 和 `worst` 是错误数极值对应的可行矩阵。

## 只知道正类指标

```json
{"n":100,"precision":"0.80","recall":"80%","correct":69}
```

适用于两类均有真实样本的情况，最多一百万个样本。第一行是真实正类。可用 `actual` 约束真实正类数、`accuracy` 约束准确率。可选 `correct` 仅查询指定正确数的见证解，不改变全体可行矩阵的统计。本例有 37 个解，正确数从 66 到 98 之间只取 18 个值，69 没有见证解。还可设 `"mode":"python"` 来模拟 Python 的浮点格式化舍入。

源自 Ephemeral6 的 Apache-2.0 实现。重写了输入校验、边界计算和搜索接口。仅检查报告的内部一致性，不重建原始样本。

[reconstruction.py](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/openscilang/reconstruction.py) · [three.py](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/openscilang/three.py) · [precision_recall.py](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/openscilang/precision_recall.py)
