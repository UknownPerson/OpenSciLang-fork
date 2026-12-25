# 科学计算工具

[English](science.md) · [论文复核](../problems/paper-check/README.zh.md) · [命题复算](replay.zh.md)

先找出论文中可以单独检验的一项数据。在仓库根目录运行以下命令，无需联网或安装第三方库。

```sh
python tools/hub.py science
python tools/hub.py science units --example
python tools/hub.py science units --input data.json
```

把示例输出中的 `input` 对象单独保存到 `data.json`，换成原文数据。例如，核对 2.5 N/mm 和 2500 J/m² 是否相等。

```json
{"value": "2.5", "from": "N/mm", "to": "J/m^2"}
```

1 J = 1 N·m，因此 1 J/m² = 1 N/m。毫米换成米后，算得 2500 J/m²。可把目标单位换成 J/m 作为反例，程序应拒绝不同量纲。

| 计算 | 方法与输入格式 |
|---|---|
| `units` | [单位换算与量纲](science/units.zh.md) |
| `classification` | [分类指标与矩阵重建](science/classification.zh.md) |
| `tables` | [表格算术与舍入](science/tables.zh.md) |
| `scale` | [共同尺度与区间交集](science/scale.zh.md) |
| `mechanics` | [环域平均与梁柔度](science/mechanics.zh.md) |
| `thermal` | [热电平衡与钻孔热响应](science/thermal.zh.md) |
| `wave` | [Caputo 分数阶导数的记忆截断误差](science/wave.zh.md) |
| `oscillator` | [受迫振动测量与水平剪切波截止频率](science/oscillator.zh.md) |

输入为不超过 64 KiB 的 UTF-8 JSON 对象。非整数请用字符串表示，保留原文末尾的零。每个方法都提供可运行的 `--example`，成功运行后输出所用方法、输入和结果。请按各方法说明检查结果和适用条件，保存原文定位、判断标准和反例。

这些工具只计算指定的数据，不运行投稿程序，也不更改验证状态。独立复核时先读原文、记录自己的计算，再与已有记录比较。说明复用的算法及独立完成的工作。各方法页面列出原项目的来源与适用范围。
