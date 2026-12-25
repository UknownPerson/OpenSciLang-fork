# 重跑论文中的命题

[English](replay.md)

记录可选配 `problems/TOPIC/files/ID/claim.json`。重跑只用给定的用例计算表达式，不会自动验证论文，也不会运行附件中的程序。

## 先试一次

运行 `python3 tools/hub.py demo --lang zh` 可体验[完整的凌星案例](transit.zh.md)，查看已有复核和复用同一方法的后续研究。只看原始计算可用下面三条命令。

```sh
python tools/hub.py methods
python tools/hub.py claim transit-figure-9 --show
python tools/hub.py replay transit-figure-9 --strict
```

图 9 的四个计数来自已有记录。结果约为 0.9804335874。另两组对照数据的准确率同为 99.02%，TSS 分别为 0.97 和 0.9804。可用 `--json` 查看各项输入、精确结果和检出错误的用例。三个配套示例均由 GPT-6 根据原记录整理，原作者未提交这些新增模板。

## 提取一条命题

向 AI 提供论文原文和下列要求，先独立得出结果，再与已有记录比较。

> 直接读我提供的原文，选一个可以检验的命题。先写下可能推翻它的证据。标明版本及图表、公式、页码，区分原文、你的推导和合成对照。写出变量、单位、定义域与舍入规则。独立算出一组输入的预期值，再只改一个条件构造反例。若证据不足，说明缺什么，不填猜测的值。按本指南填写 claim.json，并把实际步骤和限制写进研究记录。

将 `ID` 换成记录编号。为草稿选择一种模板，要复用方法就在创建时加 `--reuse`。已发布的记录不会被修改。

| 命令 | 用途 |
| --- | --- |
| `python tools/hub.py claim ID` | 为草稿创建附件模板，含方法和用例。 |
| `python tools/hub.py claim ID --statement-only` | 仅创建命题模板。 |
| `python tools/hub.py claim ID --show` | 只读显示 JSON，包含完整命题、解析引用后的方法（如有）及各自的指纹。 |

1. 直接查看原文、表格或原图。将 `version` 设为 `1`。在 `source` 中填写论文链接 `url`、论文版本 `version` 和具体位置 `locator`，例如表号、行和列。
2. 在 `statement` 中写一条可检验的命题。例如，按表中数值重算，[五个试件](../tools/examples/five-specimen-average/claim.json)的平均载荷为 1308.608 N，舍入后为 1308.61 N。另记表中报告值 1228.79 N。
3. 用 `assumptions` 列出前提，用 `falsifier` 写明什么观察结果能推翻命题，用 `limitations` 说明缺少的证据。例如，读[凌星探测论文图 9](../tools/examples/transit-figure-9/claim.json) 时，先分清哪一轴是真实标签、哪一轴是预测标签，再确定 TSS 各项的分母。

只记录结构化命题时，填完以上必填字段即可。删去不用的可选字段。第 1 版不接受额外字段。

`formal` 可选。要保留完整的形式化目标，须同时填写 `formal.goal`（含量词、定义域、单位和误差界的完整命题）和 `formal.assumptions`（全部前提）。重跑不会证明该目标。

## 定义计算方法

填写 `method` 的名称 `name` 和说明 `description`。在 `variables` 中逐个写明输入的类型 `type`（`integer` 或 `rational`）、单位 `unit`（无量纲用 `"1"`）和含义 `description`。用 `domain` 写出输入须满足的条件，排除分母为零等情况。用 `expression` 写公式，在 `output` 中写结果的 `type` 和 `unit`。输出类型还可以是 `boolean`。

每条公式限单行 ASCII，最多 512 个字符。支持十进制整数和小数、`abs`、`min`、`max`、`+ - * /`、`**`（指数须为 0 至 8 的整数字面量）、单次或链式比较，以及 `and`、`or`、`not`。无条件限制时可写 `True`。工具不推断单位，须自行换算并检查量纲。一个文件最多 64 KiB、16 个变量、64 个用例、16 种错误。分子与分母各限 512 个二进制位。

用例中的数值用 JSON 整数或加引号的小数、分数，如 `"0.25"` 和 `"1/4"`。禁用 JSON 浮点数。比较前先说明舍入规则和精度依据。

## 检验方法

- 有了方法才可添加 `cases`。每条填写唯一的名称 `name`、类别 `kind` 和输入 `inputs`。为 `example`、`boundary`、`positive` 和 `negative` 独立推导期望值 `expected`。布尔值用 JSON 的 `true` 或 `false`。仅数值结果可选填非负的绝对误差容限 `tolerance`。`invalid` 必须在定义域外，且不填 `expected` 和 `tolerance`。
- 正反对照都要能通过。以 `x / 2 >= 3` 为例，正对照 `x = 6` 期望为 `true`，反对照 `x = 4` 期望为 `false`。
- 有了用例才可添加 `mutations`，用人为错误检验对照能否发现问题。每条取唯一的 `name`，替换整个 `expression`。反对照能检出 `x * 2 >= 3`。对 `x >= 6`，在 `equivalent` 中说明不等式两边同乘二不改变判断。人工声明的等价变异单列，不计入检出率。若实测表现不同，须排查冲突。

## 重跑并判断

```sh
python tools/hub.py replay ID [--auto-mutate] [--json] [--strict]
python tools/hub.py check
```

可先试跑 `python tools/hub.py replay five-specimen-average`。加 `--json` 可输出便于程序读取的结果。修改后再次执行以上两条命令。没有用例时只运行 `check`。

### 自动注入错误

```sh
python tools/hub.py replay five-specimen-average --auto-mutate --json
```

给出正、反对照后，即使没有手写 `mutations`，也可以加 `--auto-mutate`。程序每次替换公式中的一个运算符，保留原始输入、定义域和精度。它先保留手写变体，去重后按顺序补到最多 16 个，仅在本次运行中使用。原始命题文件和社区验证状态保持不变。

在 JSON 中查看 `summary.generated` 及标有 `generated: true` 的变体。每个变体列出算式和检出它的用例。`survived` 表示现有用例未区分两种算式。请检查是否等价，或补充能区分它们的边界用例。`invalid` 表示计算失败，不能算作检出。自动生成的变体用于检验用例，不能据此断言论文有误。与 `--strict` 同用时还要求至少生成一个新变体。

原公式须通过全部用例，且等价声明与实测结果无冲突。`--strict` 还要求正反对照使用不同的输入、布尔输出覆盖两种真值、至少检出一个变异，且没有未检出或无效的变异。检出率只统计能完成计算且未声明等价的变异，分母为零时不计分。提交检查只校验结构和方法引用。投稿时注明实际运行的命令、结果与未检出的错误。

先纠正抄录错误，排查未通过的对照。按报告精度能得到原值时，记为“相符”。判断“不符”前，须排除舍入、截断、单位换算、样本范围和其他合理算法的影响。缺少必要数据或方法时，记为“未能判断”。结论只限于所检验的命题。

## 复用方法

```sh
python tools/hub.py methods [QUERY] [--json]
python tools/hub.py claim ID --reuse METHOD_ID
```

按关键词查找，省略 `QUERY` 可列出方法。选择直接定义方法的记录，核对单位和定义域。`--reuse` 在模板中写入 `method.ref` 和方法指纹 `method.sha256`。复用工具自带的示例时，指纹必填。若指纹不符，回到原提交核对定义。**新记录头部的 `uses` 列表必须包含 `METHOD_ID`。** 保留已有引用，填入自己的来源和用例，再重跑并检查。

复用同一方法可以检验新的数据，但仅重复原作者的用例无法独立验证方法本身。直接使用验证对象的方法时，维护者将审核独立证据和验证范围。
