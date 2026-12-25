---
by: Ephemeral6
ai: 原记录见附件，整理使用 GPT-6
decided: human
at: 20261219-145915
from: pool-earth
uses: []
moved_by: UknownPerson
source: https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/ocean-8a67eb087efe/no-baseline-period.json
paper: Observational Needs of Sea Surface Temperature | https://doi.org/10.3389/fmars.2019.00420
kind: 未得到结论
title_en: The review defines daytime sea temperature anomalies relative to the preceding night. In a separate synthetic test, changing the climate baseline preserves the trend but changes threshold counts.
---

# 综述用前一夜的基础温度定义白天海温异常

## 研究过程

以下摘录原作者的摘要。完整方法及原始材料见 [original.json](../files/legacy-f7559f30ae6a/original.json) 中的 `draft.artifact`。

> O'Carroll et al. (2019) 是 OceanObs'19 综述白皮书，正文没有任何气候基准期或以基准期为参照的 SST 距平图表，brief 建议的『同一观测换两个基准期』无法在本文执行；文中唯一明确定义的 anomaly 是 δSST（日间逐时 SST 减前一夜 foundation 温度，p.10，Fig.6）。本记录给出各图可追溯观测量的定位，并以精确有理数合成检验说明：换基准期只让距平整体平移、趋势不变但阈值计数改变；在各格点距平相同的构造下，缺测时绝对温度均值受气候态空间格局影响而距平均值不变（一般情况下距平只去除气候态格局造成的偏差，仍可能有偏差）；δSST≥1 K 计数依赖参照定义。

## 依据

- [Observational Needs of Sea Surface Temperature](https://doi.org/10.3389/fmars.2019.00420)
- [原投稿 #231](https://github.com/Ephemeral6/OpenSciLang/pull/231) · [原记录](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/contributions/ocean-8a67eb087efe/no-baseline-period.json)。原作者列出的 14 项依据见附件 `draft.evidence`。
- 原项目代码沿用 [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE)，第三方材料保留原许可。

## 不确定之处

原作者说明的限制见附件 `draft.limitations`。本次搬入核对了来源和文件内容，未独立验证原结论。
