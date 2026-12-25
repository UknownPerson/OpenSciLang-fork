# 单位换算与量纲

[English](units.md)

```sh
python tools/hub.py science units --example
python tools/hub.py science units --input FILE
```

每个文件提供一个 JSON 对象。

- `{"value":"2.5","from":"N/mm","to":"J/m^2"}` 返回 `value: "2500"`、`unit: "J/m^2"`、`factor: "1000"` 和 `dimension: {"kg":1,"s":-2}`。换算系数为源单位和目标单位的 SI 倍率之比。结果与系数均为整数或既约分数字符串。
- `{"check":["cSt","Pa*s"]}` 返回 `compatible: false`，并在 `dimensions` 中列出两组 SI 基本单位指数。两种黏度之间换算还需要密度。量纲相同也不能保证物理意义相同。

建议用十进制字符串，最多 64 字符，科学计数法指数限 −100 至 100。也可用等长限制的分数字符串（如 `"5/18"`）或最多 64 位的整数。非法输入、浮点数及量纲不符的换算均抛出 `ValueError`。

单位区分大小写，最多 96 字符，不含空格。乘法用 `*` 或 `·`，最多一个斜杠，分母连乘须加括号，如 `W/(m*K)`。幂用非零整数，如 `s^-2`。各指数绝对值最多 12，合计最多 16，省略的指数按 1 计。

- `m g s A K mol cd L Hz N Pa J W V Ohm Ω` 可加一个前缀 `G M k d c m u µ μ n`。
- `1 % min h d bar atm cSt deltaK deltaC deltaF` 不加前缀。温度只处理温差。按 [NIST](https://www.nist.gov/pml/owm/si-units-temperature) 的定义，1 deltaF 等于 5/9 K，1 deltaC 等于 1 K。不接受摄氏或华氏温标读数。

## 来源

新写的解析器和接口采用 [Ephemeral6/OpenSciLang@dea53ea](https://github.com/Ephemeral6/OpenSciLang/tree/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/tools) 中 UknownPerson 的 `prnt_plastic_j.py`、`bearing_mist_drag.py`、`borehole_trt.py` 和 `thermoelectric_balance.py` 涉及的换算关系，仅覆盖单位换算。原文件见[归档索引](../../archive/files.tsv)，许可为 [Apache-2.0](../../LICENSE)。
