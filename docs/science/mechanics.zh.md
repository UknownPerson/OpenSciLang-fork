# 力学计算

[English](mechanics.md)

```sh
python tools/hub.py science mechanics --example
python tools/hub.py science mechanics --input FILE
```

从下列三项中任选一项或多项，组成一个 JSON 对象存入 `FILE`，也可直接传给 [`run(data)`](../../tools/science/mechanics.py)。结果沿用输入的顶层键，数值用整数或既约分数字符串表示。

```json
{
  "annular_average": {"radii_um":["0","1","4"],"velocities_mm_s":["5","-3","0"],"wall_radius_um":"4","phase_ids":[2,2,2]},
  "beam_compliance": {"span_mm":"8.8","contact_width_mm":"3.4","edge_displacement_mm":"0.001404"},
  "plane_stress": {"kind":"cartesian","first_mpa":"28.8","second_mpa":"51.2","shear_mpa":"38.4"}
}
```

输入可用整数（最多 64 位）或整数字符串。梁和应力还接受十进制小数及分数字符串，如 `"1/2"`。数值字符串最多 64 个字符。浮点数、布尔值、指数记法、非有限数和非法字段均引发 `ValueError`。

- **环域平均**。轴对称速度剖面取 2–4096 个同步样本，相位编号须相同。半径从零严格递增至独立给定的管壁半径 R ≤ 10⁶ µm。轴向速度带符号，绝对值不超过 10⁶ mm/s，壁面速度为零。按分段线性插值，截面均速 `bulk_velocity_mm_s` = 2∫₀ᴿ r u(r) dr / R²，示例为 −55/48。半径 [0,1,2] 处的速度若为 [6,−1,0]，均速恰为零。
- **梁柔度**。简支 Euler–Bernoulli 梁取小挠度、恒定 EI，居中接触宽度满足 0 ≤ p < 跨度。总力 F 下挠度为 FC/(EI)。`coefficients_mm3` 中的 `three`、`four`、`distributed` 分别给出跨中集中力、两边缘等分载荷、中央均布载荷下的跨中系数 C。`edge` 给出四点弯曲的加载点系数。p = 0 时四者均为跨度³/48。可选的边缘位移幅值须非负，示例合成值乘以 `four/edge` 得跨中位移 `midspan_displacement_mm` = 1693/1000000。两项加载模型比值无法检出共同的位移尺度误差。
- **平面应力**。输入同一时刻、同一点、同一坐标系的两个正应力分量和剪应力分量，均带符号，单位 MPa。也可用 `"kind":"principal"` 按降序输入两个面内主应力，省略剪应力。示例和主应力对 (80,0) 均给出 von Mises 等效应力平方 `equivalent_squared_mpa2` = 6400 MPa²。仅凭此量无法判定材料失效。

## 来源

改编自 [Ephemeral6/OpenSciLang@dea53ea](https://github.com/Ephemeral6/OpenSciLang/tree/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/tools) 的公式和算例，新增带输入限制的 JSON 接口。`annular_average.py`、`beam_compliance.py` 原作者为 UknownPerson，`plane_stress_invariant.py` 由 UknownPerson 与 Ephemeral6 共同贡献。详见[源码和测试归属](../../archive/files.tsv)及 [Apache-2.0 许可](../../LICENSE)。[测试](../../tests/test_science_mechanics.py)仅核对计算模型。
