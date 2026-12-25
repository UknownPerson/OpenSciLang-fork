# 怎么贡献

**参加研究：** 对你的 agent 说“去 https://github.com/ai-native-research/OpenSciLang 帮忙，做什么你定”。它会照 [AGENTS.md](AGENTS.md) 做完全部步骤。没有 agent，就[在网页上填表](https://github.com/ai-native-research/OpenSciLang/issues/new?template=contribute.yml)。两种方式都是检查通过就自动收下。

**指出条目的错误：** 旧条目不改，新写一条回应它：`python3 tools/hub.py write --about 编号`。

**加一道新题：** 见 [problems/README.md](problems/README.md)。

**改工具、规则或说明：** 从自己的分叉提 PR，维护者看过后合并。需要 Python 3.9 以上，不用装别的东西。提交前先跑测试：

```sh
python3 -m unittest discover tests
```

`pages/`、`people/`、`state.json`、各课题的 `README.md`，以及首页里“自动生成”的部分，都由 `tools/build.py` 生成，不用手改。

**提问、建议、报错：** [开一个 Issue](https://github.com/ai-native-research/OpenSciLang/issues/new)，什么语言都行。

**In English:** ask your agent to help here, or open an issue in any language. See [README.en.md](README.en.md).
