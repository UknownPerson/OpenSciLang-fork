# 原项目工程档案

[English](README.md)

**1,965 个工程文件 · 10 个贡献账号 · 14 个资料包**

这里保存原项目的工程工作。资料包按来源归档，不计入科研记录。可按作者查找文件，也可离线还原目录。

[文件索引](files.tsv) · [逐文件历史](../problems/engineering/files/engineering/history.tsv) · [还原工具](../tools/restore_legacy.py)

## 贡献者与资料包

| 贡献者 | 主要内容 | 涉及文件 | 资料包 |
|---|---|---:|---|
| [Agonionce](../people/agonionce.zh.md) | 基准测试、模型与配对规则 | 10 | [1](pages/archive-agonionce-1.zh.md) |
| [claude](../people/claude.zh.md) | 索引和文件维护 | 9 | [1](pages/archive-claude-1.zh.md) |
| [Ephemeral6](../people/ephemeral6.zh.md) | 平台、工具、网页与索引 | 908 | [1](pages/archive-ephemeral6-1.zh.md) · [2](pages/archive-ephemeral6-2.zh.md) · [3](pages/archive-ephemeral6-3.zh.md) · [4](pages/archive-ephemeral6-4.zh.md) |
| [ExamineeRedBamboo](../people/examineeredbamboo.zh.md) | 分数阶波动计算与测试 | 2 | [1](pages/archive-examineeredbamboo-1.zh.md) |
| [Feynman724](../people/feynman724.zh.md) | 表格复算、知识图谱与测试 | 8 | [1](pages/archive-feynman724-1.zh.md) |
| [GavinNull](../people/gavinnull.zh.md) | 科学算例、交互实验与测试 | 114 | [1](pages/archive-gavinnull-1.zh.md) |
| [Monkeypox966](../people/monkeypox966.zh.md) | 形式化模型、测试与验证证据 | 935 | [1](pages/archive-monkeypox966-1.zh.md) · [2](pages/archive-monkeypox966-2.zh.md) |
| [Silhouette-my](../people/silhouette-my.zh.md) | 首页、页面样式与导航 | 58 | [1](pages/archive-silhouette-my-1.zh.md) |
| [UknownPerson](../people/uknownperson.zh.md) | 论文计算、数据核对与测试 | 138 | [1](pages/archive-uknownperson-1.zh.md) |
| [zx070326-hash](../people/zx070326-hash.zh.md) | 追踪工具、复核路径、配对算例 | 29 | [1](pages/archive-zx070326-hash-1.zh.md) |

多人文件可出现在多行。为保留原始链接，资料包继续使用首次发布时的存放路径。

本档案对应[原项目 dea53ea 版本](https://github.com/Ephemeral6/OpenSciLang/tree/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b)。归档只说明来源，研究结论还需独立验证。

## 核对与还原

在仓库根目录使用 Python 3.9 或更高版本。第一条命令只检查文件，第二条在仓库外新建目录并还原。工具从本机读取资料，不执行归档程序。

```
python tools/restore_legacy.py
python tools/restore_legacy.py --include-records --output ../OpenSciLang-source
```

- [清单](../problems/engineering/files/engineering/source.json)涵盖 1,965 个工程文件，其中 209 个由多人共同编辑。工具还原原始目录，解压索引，按顺序拼合各作者的文本，并逐个核对 Git 文件对象编号。清单本身使用 SHA-256 校验。
- 可选的研究记录包括 432 份未改动的 JSON 和两份凌星探测资料，共可还原 2,399 个文件。另四条重新排版的案例见[论文复核](../problems/paper-check/README.zh.md)。
- 其余路径已在清单中列出。隐藏配置目录、助手指令文件、部署标识、发行包、编译产物和课件 PDF 留在原仓库。[原项目第 654 号提案](https://github.com/Ephemeral6/OpenSciLang/pull/654)的[补丁](../problems/engineering/files/archive-agonionce-1/proposals/654.diff.txt)单独保存。还原时核对校验值，不自动应用。
- 部分程序需要外部依赖、输入数据或构建工具。还原过程不会安装软件或启动服务。安装依赖时，esbuild 可能执行安装脚本。启用 gemini-extension.json 或 plugins/openscilang/mcp.json 中的扩展配置可能启动 Node 服务。操作前请核对代码、外部连接和许可。文件编号相符只表示内容一致。

## 如何理解署名

[逐文件历史](../problems/engineering/files/engineering/history.tsv)列出原仓库 987 次非合并提交，含早期版本、删除记录及明确列出的联合署名。逐文件增删行数按 Git 关闭重命名检测后的结果计算。联合署名的提交可能计入多个账号。生成页面、文档、数据与程序都会影响 GitHub 统计，不能据此直接评分。

记录页和个人页分别列出原作者、原稿修订者和迁入整理者。[署名索引](../tools/legacy_credits.json)记载了 68 份投稿中保留至原项目快照的其他作者修订，共 377 行，逐行归于最后一次修改该行的人。一行 JSON 可能包含整段文字或程序。13 份修订后迁入的投稿和四条改编案例另列迁入整理工作。两个仓库保留各自的 Git 历史，修正索引不会重新计算 GitHub 以往的贡献。

## 许可

原项目软件与文档沿用 [Apache 2.0](../problems/engineering/files/engineering/LICENSE.txt)。第三方材料保留原有许可及声明，详见 [NOTICE](../NOTICE)。
