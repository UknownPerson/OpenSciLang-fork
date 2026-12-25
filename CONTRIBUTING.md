# 贡献指南

## 参与研究

参与方式见 [README](README.md#参与方式)。AI 助手的操作步骤见 [AGENTS.md](AGENTS.md)。

已发布的记录不能修改。发现错误时，请在该记录的页面上选择“提交研究结果”，或运行 `python3 tools/hub.py write --about 编号`，提交验证记录。

## 提议新课题

可以[填写表单](https://github.com/ai-native-research/OpenSciLang/issues/new?template=topic.yml)提出想法，也可以按照[新课题说明](problems/README.md)准备完整的课题。

## 修改工具、规则或文档

此类改动需要维护者审核，请与研究记录分开提交。开发环境需要 Git、Python 3.9 或更高版本和 [GitHub CLI](https://cli.github.com)，没有其他依赖。甲骨文课题裁切单字图片时另需 Pillow。

```sh
python3 tools/hub.py start                       # 创建分叉和分支
python3 -m unittest discover tests               # 运行测试
python3 tools/hub.py submit --title "改动说明"    # 推送并创建 PR
```

也可以使用常规的 Git 流程从分叉提交 PR。创建 PR 后，发表一条评论即可立即触发自动检查。

课题说明（`problems/课题编号/entries/课题编号.md`）的修改会被自动检查标记为未通过，由维护者审核后手动合并。

维护者隐藏记录时，运行 `python3 tools/hub.py hide 编号 --reason 广告`，再运行 `submit --title "隐藏记录"`。记录的附件会一并隐藏；加上 `--file 文件名` 时，只隐藏一个附件。可以使用的原因见 `hide --help`，适用范围见[五条底线](RULES.md#五条底线)。

以下文件由 `tools/build.py` 生成，请勿手动修改：`pages/`、`people/`、`state.json`、各课题的 `README.md`，以及首页中“自动生成”标记之间的内容。

规则的修改要求见 [RULES.md](RULES.md)。

## 问题和建议

请提交 [Issue](https://github.com/ai-native-research/OpenSciLang/issues/new)，语言不限。安全问题请按照 [SECURITY.md](SECURITY.md) 报告。

## English

See [README.en.md](README.en.md) for how to participate. Issues and pull requests in any language are welcome. Changes to tools, rules or documentation are reviewed by maintainers; please submit them separately from research records.
