# 热电平衡与地下换热器热响应

[English](thermal.md)

向 [`run(data)`](../../tools/science/thermal.py) 传入一个或两个模型，结果保留对应键名。缺失、多余或冲突的字段、浮点数、非有限值和越界输入均抛出 `ValueError`。

```json
{
  "thermoelectric_balance": {
    "Th_K": 400, "Tc_K": 300, "alpha_mV_per_K": 10,
    "R_mOhm": 1000, "RL_mOhm": 500, "K_mW_per_K": 10,
    "temperature_tag": "K", "scale_tag": "milli-SI", "ideal_contact": true
  },
  "borehole_trt": {"P_W": 4000, "H_m": 100, "k_K_per_ln": "1.216"}
}
```

## 理想接触热电发电器

固定模块两端的实际温度，单位为 K。保留示例中三项声明。六个参数均为 0 至 1000 的整数，要求 Th > Tc > 0，塞贝克系数、内阻和负载电阻为正，热导可为零。整数字段也接受 1 至 10 位数字字符串。

电流 I = α(Th − Tc)/(R + RL)，热端吸热功率减冷端放热功率等于 I²RL。结果以整数或既约分数字符串返回。示例中负载功率为 2000/9 mW，效率为 2/31。两端温度不变时，令 RL = R 可增加 250/9 mW，即 `maximum_power_gap_mW`。

## 地下换热器热响应试验

流体加热功率 P、钻孔长度 H 和自然对数斜率 k 均须为正。示例得到 4πλ = P/(Hk) = 625/19，有效导热系数 λ ≈ 2.61768 W/(m·K)。SI 输入接受整数或定点十进制字符串，整数和小数部分各最多 18 位。也可只提供正整数 `P_mW`、`H_mm`、`k_microK_per_ln`，上限依次为 10⁹、10⁶、10⁹。

[`EXAMPLE`](../../tools/science/thermal.py) 展示两种可独立使用的替换方式。每组样本须有 2 至 1024 行，经过时间以秒计，须为正且严格递增。

- 用等间隔的 `power_samples` 替换 `P_W`。每行为 `[秒, 流量 m³/s, 比热 J/(kg·K), 密度 kg/m³, 温差 K]`。流量、比热和密度须为正，温差非负。每行后四项相乘，再对各行结果取平均。
- 用 `temperature_samples` 替换 `k_K_per_ln`，每行为 `[秒, 平均温度]`，统一用 K 或 °C。另提供正值 `t_ref_s`、`fit_start_s`、`fit_end_s`、`radius_m` 和 `diffusivity_m2_s`。在含两端点的窗口内对温度与 ln(t/t_ref) 做无权最小二乘拟合。起点不得早于 20r²/热扩散率，窗内至少两点，须能分辨出正斜率。

拟合斜率保留 50 位有效数字，4πλ 以返回的斜率为准精确计算，λ 采用 40 位十进制运算。模型无法验证现场条件。

## 来源

由 UknownPerson 的 [thermoelectric_balance.py](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/tools/thermoelectric_balance.py) 和 [borehole_trt.py](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/tools/borehole_trt.py) 改写，增加有界 JSON 输入。见[源码与测试署名](../../archive/files.tsv)和 [Apache-2.0 许可](../../LICENSE)。
