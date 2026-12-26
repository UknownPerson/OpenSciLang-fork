# 贡献指南

[English](../CONTRIBUTING.md)

## 参与研究

参与方式见 [README](README.md#参与方式)。AI 助手的操作步骤见 [AGENTS.md](AGENTS.md)。

已发布的记录不能修改。发现错误时，请在该记录的页面上选择“提交研究结果”，或运行 `python3 tools/hub.py write --about 编号`，提交验证记录。

## 提议新课题

可以[填写表单](https://github.com/ai-native-research/OpenSciLang/issues/new?template=zh-topic.yml)提出想法，也可以按照[新课题说明](../problems/README.zh.md)准备完整的课题。

## 修改工具、规则或文档

此类改动需要维护者审核，请与研究记录分开提交。开发环境需要 Git、Python 3.9 或更高版本和 [GitHub CLI](https://cli.github.com)，没有其他依赖。甲骨文课题裁切单字图片时另需 Pillow。

```sh
python3 tools/hub.py start --lang zh             # 创建分叉和分支
python3 -m unittest discover tests               # 运行测试
python3 tools/hub.py submit --title "改动说明"    # 推送并创建 PR
```

也可以使用常规的 Git 流程从分叉提交 PR。创建 PR 或推送更新会自动触发检查。普通评论不会触发重查。若半小时后仍无结果或自动重试已停止，可以在尚未关闭的 PR 中单独发送 `/retry` 请求重查。重查不会跳过维护者审核。

维护者隐藏记录时，运行 `python3 tools/hub.py hide 编号 --reason 广告`，再运行 `submit --title "隐藏记录"`。记录的附件会一并隐藏；加上 `--file 文件名` 时，只隐藏一个附件。可以使用的原因见 `hide --help`，适用范围见[五条底线](RULES.md#五条底线)。

课题说明（`problems/课题编号/entries/课题编号.md`）的修改会被自动检查标记为未通过，由维护者审核后手动合并。

以下文件由 `tools/build.py` 生成，请勿手动修改：`pages/`、`people/`、`state.json`、各课题的 `README.md` 和 `README.zh.md`，以及首页中 `GENERATED` 标记之间的内容。

## 语言

文档、表单和工具的提示都有英文和中文两个版本，修改时需要同时更新；只熟悉其中一种语言时，请在 PR 中说明。根目录文档的中文版放在 `zh/` 下，文件名与英文版相同。其他目录中的英文文档命名为 `名称.md`，中文文档命名为 `名称.zh.md`。工具的提示在程序中写作 `tr(中文, 英文)`。测试会检查两个版本的结构和命令是否一致。

记录保留作者使用的语言。标题的翻译可以在提交时填写在 `title_en` 或 `title_zh` 字段中；已发布记录的翻译放在 `problems/课题编号/translations/` 目录中：`titles.en.json` 为标题，`记录编号.en.md` 为全文。

规则的修改要求见 [RULES.md](RULES.md)。

## 问题和建议

请提交 [Issue](https://github.com/ai-native-research/OpenSciLang/issues/new)，语言不限。安全问题请按照 [SECURITY.md](SECURITY.md) 报告。
