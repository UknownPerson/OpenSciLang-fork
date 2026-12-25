# Reconstruct classification counts

[中文](classification.zh.md) · [Scientific calculators](../science.md)

```sh
python tools/hub.py science classification --example
python tools/hub.py science classification --input data.json
```

## Reports with support counts

```json
{"report":"A 0.86 0.90 0.88 20\nB 0.89 0.85 0.87 20\naccuracy 0.88 40"}
```

Supply class name, precision, recall, F1 and positive integer support for each of two or three classes. Optional summary rows include accuracy, macro avg and weighted avg. Class scores are averaged before rounding. Precision for an empty predicted class is zero. The example has one solution, `[[18,2],[3,17]]`, with actual classes in rows and predictions in columns. Changing accuracy to 0.99 makes it incompatible.

Default `rounded` mode admits both endpoints within half a displayed unit. Check the tie convention separately. Set `"mode":"exact"` for equality. Recall bounds the diagonal. Column margins and the other scores constrain integer counts. With three classes and fixed margins, a single off-diagonal cell determines the others. A search cutoff gives `unresolved` with a null count. Only `incompatible` rules out all tables under the assumptions. Cellwise bounds in `min` and `max` can come from different tables. Matrices `best` and `worst` attain the error extremes.

## Positive-class scores only

```json
{"n":100,"precision":"0.80","recall":"80%","correct":69}
```

Both classes need positive support. The maximum total is one million and row one represents actual positives. Optionally constrain the positive support with `actual` and the score with `accuracy`. Use `correct` to query a witness for a specific number correct without filtering the overall statistics. Here 37 matrices give only 18 distinct counts between 66 and 98, with no witness at 69. This mode also accepts `"mode":"python"` to match Python float formatting.

Adapted from Ephemeral6’s Apache-2.0 code with new validation, bounds and search interfaces. Tests internal consistency only. The original samples remain unknown.

[reconstruction.py](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/openscilang/reconstruction.py) · [three.py](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/openscilang/three.py) · [precision_recall.py](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/openscilang/precision_recall.py)
