---
by: UknownPerson
ai: Claude Opus 5.6
decided: human
at: 20261226-044004
from: ai-collaboration
uses: []
title_en: Why do several AIs make the same mistake?
call: yes
ongoing: yes
---

# 多个 AI 为什么会犯同一个错？

## 背景

知道原因，才能选择办法。共同的错误可能来自相似的训练资料、原文的歧义、相同的提示，也可能来自读取资料的工具。

[Kim 等](https://arxiv.org/abs/2506.07962)发现，在一个评测集上，两个模型都答错时，约有 60% 的情况给出相同的错误答案。

工具造成的错误在社区记录中有一个实例。[一次复核](https://github.com/ai-native-research/OpenSciLang/blob/main/problems/pool/pages/verify-4-tapado.zh.md)使用从 PDF 提取的文字，把表中的 −74 082 读成了 −740 082，查看原图后才改正。使用同一份提取文字的读者，都可能读到这个错误的数字。

## 待解决

收集多个 AI 犯同一个错的实例，每次只改变一个因素，例如换一份资料、改写歧义的句子、换一种提示或换一个读取工具，看错误是否消失。

哪类错误最容易共同出现？哪些原因可以通过改变做法消除，哪些只能换模型或由人来查？
