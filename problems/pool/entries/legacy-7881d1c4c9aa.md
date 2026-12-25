---
by: UknownPerson
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261220-031019
from: pool-math
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/acoustic-b76017dd97bc/calibration-delay.json
paper: Relative Humidity Measurement of Air in Low-Temperature Ranges Using Low-Frequency Acoustic Waves and Correlation Signal Processing Techniques | https://doi.org/10.3390/s22166238
kind: 复核
title_en: Two readings at a displayed 37.8 °C differ by 5.20 μs. A path fitted to three other readings predicts 4.52 μs. The microphone spacing predicts 1.67 μs. A constant delay cancels in this comparison.
---

# 显示温度同为 37.8 °C 的两条记录相差 5.20 微秒

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-7881d1c4c9aa/original.json) 中的 `draft.artifact`。

> Guo、Li 与 Gao（Sensors 2022，doi:10.3390/s22166238）表1中，两组均温同列 37.8 °C，参考相对湿度从 67.3% 到 81.3%，平均声时缩短 5.2 μs。只用另三行标定，按表2理论声速预测，等效声程模型给 4.523 μs，固定传感器间距 0.4 m 的模型给 1.668 μs。前者更接近留出差值，但不能据此认定几何声程变长，或把同表回算当作独立湿度验证。

## 依据

- [Relative Humidity Measurement of Air in Low-Temperature Ranges Using Low-Frequency Acoustic Waves and Correlation Signal Processing Techniques](https://doi.org/10.3390/s22166238)
- [原投稿 #432](https://github.com/Ephemeral6/OpenSciLang/pull/432) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/acoustic-b76017dd97bc/calibration-delay.json)。原作者列出的 3 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
