# 振动测量与板中水平剪切波模式

[English](oscillator.md)

```sh
python tools/hub.py science oscillator --example
python tools/hub.py science oscillator --input FILE
```

```json
{
  "oscillator_observer": {
    "phase_zero":0, "drive_hz":1, "amplitude_n":1, "windows":1, "cosine_m":".002",
    "samples":[[0,".002"],[".25",0],[".5","-.002"],[".75",0],[1,".002"]]
  },
  "sh_plate_cutoff": {
    "frequency_hz":200000, "total_thickness_m":".004", "mode":1, "shear_speed_sq_m2_s2":2560000
  }
}
```

将其中一项或两项传给 [`run(data)`](../../tools/science/oscillator.py)，结果沿用输入的顶层键。数值可用最多 32 位的整数，或最多 32 个字符的定点十进制、分数字符串。`windows` 和 `mode` 必须是 JSON 整数。浮点数、指数记法、布尔值、非有限数和非法字段均引发 `ValueError`。

## 驱动周期积分

输入 3–4096 个时间严格递增的 `[时间（秒）, 位移（米）]` 样本。驱动力为 `F = amplitude_n × sin(2π × drive_hz × (t − phase_zero))`，振幅（N）和频率（Hz）均须为正。样本须覆盖从 `phase_zero`（秒）开始的所有请求周期，每个周期开区间内至少有一个样本。

`cycle_integrals_j` 给出逐周期带符号积分 ∫z dF，单位 J。相位和边界线性插值使用精确分数。梯形积分采用浮点正弦值和高精度求和。两端驱动力为零，因此每个内部点贡献 `Fᵢ(zᵢ₋₁ − zᵢ₊₁)/2`。

可选的 `cosine_m` 是与驱动同周期的响应在基频处的余弦系数。连续参考值 `fundamental_integral_j` 为 π × 驱动力振幅 × 余弦系数。`residuals_j` 为逐周期估计值减参考值。示例采样较稀，积分为 0.004 J，参考值为 0.002π J。单周期时最大相邻差 `largest_adjacent_difference_j` 为空。相同的积分不能确定响应周期，半频余弦分量可能无法检出。

## 自由表面均匀板

输入正频率 f（Hz）、正的**总厚度** d（m）和非负整数模态序号 n。剪切波速平方 c²（m²/s²）可按示例直接给出，也可用下列一组字段替换。

- `young_pa`、`poisson`、`density_kg_m3` 用于各向同性固体，c² = E/[2(1+ν)ρ]，−1 < ν < ½。
- `length_m`、`fundamental_hz` 由两端自由圆杆的首个非零扭转模态推算 c² = (2Lf₁)²，假设板与杆同材且剪切波速无频散。
- `shear_speed_sq_bounds` 接受正值闭区间 [下界, 上界]，返回所有可能状态 `possible_regimes`，包括区间内部的截止点。

单个波速下，`k_over_2pi_squared_per_m2` 为精确有理数字符串 q = f²/c² − (n/2d)²。正、零、负分别对应 `regime` 中的传播（propagating）、截止（cutoff，本例）和倏逝（evanescent）。仅当 q > 0 时，波长平方 `wavelength_squared_m2` 为 1/q，其余情形为空。计算不预测激励强度或衰减。

## 来源

改编自 UknownPerson 与 Ephemeral6 的 [oscillator_observer.py](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/tools/oscillator_observer.py)、[sh_plate_cutoff.py](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/tools/sh_plate_cutoff.py) 及配套测试，沿用 [Apache-2.0 许可](../../LICENSE)。见[文件归属](../../archive/files.tsv)。本版新增 JSON 输入限制、精确相位对齐和参考残差。
