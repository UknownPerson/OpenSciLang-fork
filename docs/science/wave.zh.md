# Caputo 导数的有限记忆截断

[English](wave.md)

```sh
python tools/hub.py science wave --example
python tools/hub.py science wave --input FILE
```

```json
{"nu":"1.5","h":"0.25","window":4,"d2_history":[1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1]}
```

按从旧到新的顺序输入 1 至 10000 个**二阶导数**，每段宽度 h > 0，段内取常值。
阶数 1 < ν < 2，保留最近 M = `window` 段，M 为 1 至 n 的整数。
实数用定点十进制字符串（最多 64 个字符）或整数（最多 64 位）表示。非法输入引发 `ValueError`。
若时间以秒计，信号单位为 U，则输入单位为 U/s²，结果单位为 U/s^ν。

## 在时刻 nh 核对单步截断

令 a = 2−ν，c = h^a / Γ(1+a)，bₖ = (k+1)^a − k^a。dₖ 为滞后 k 段的二阶导数，k = 0 对应最新一段。
将 c bₖ dₖ 分别对全部、k < M、k ≥ M 的项求和，得到 `full`、`truncated` 和有符号误差 `truncation_error`。
直接累加尾项可避免两个大数相减丢失误差。正权重求和后中间项相消，故 `error_bound` = c D (n^a − M^a)，
D 为舍弃段中最大的 |dₖ|，无舍弃时取零。该界不含求积误差和时间推进误差。

`bound_holds` 使用双精度浮点数核对绝对误差，相对容差为 10⁻¹²。
全历史值为零时 `relative_error` 为 null，接近零时易受抵消影响。
示例中全历史值为 4/√π，截断值为 2/√π，损失一半。

## ν = 1.5 的精确对照

仅该阶数可指定整数 `scale` S（1 至 10⁹，默认 100）。在 `half_order` 中，
非零常值历史的 `exact_relative_error` 为 1−√(M/n)，仅在有理时给出。
`scaled_tail` 估算 S(√n−√M)，若为整数则由 `exact_scaled_tail` 给出精确值。条件不满足时相应精确字段为 null。

当 M < n 时，向外取整上界 `outward_tail_upper` T = ⌈S√n⌉−⌊S√M⌋，M = n 时取零。
取 n = 10000、M = 2500、S = 100，T 与精确缩放尾权均为 5000，逐项向下取整之和 `naive_floor_tail_sum` 却为零。

用整数平方根和 π 的有理上下界求 C = ⌈Sc⌉、wₖ = ⌊Sbₖ⌋。
`truncation_upper` = CTD/S²。仅对保留段求和，`quantized_truncated` = C Σwₖdₖ/S²。
它相对全历史离散和的绝对误差上界 `quantized_error_upper` 在截断界上加计系数舍入项 (CM + Σwₖ) max|dₖ|/S²。
这三个字段均为精确有理数字符串。

## 来源

[Iafrate 与 Orsingher 的式 (3)](https://www.mdpi.com/2227-7390/8/6/874) 给出连续导数定义。
离散核对方法改编自 ExamineeRedBamboo、Ephemeral6 和 UknownPerson 贡献的
[fractional_wave.py](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/tools/fractional_wave.py)
及[测试](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/tests/test_fractional_wave.py)，
见[归档索引](../../archive/files.tsv)与 [Apache-2.0 许可](../../LICENSE)。本版共用一个系数缩放倍数，精确对照保留输入的十进制数值。
