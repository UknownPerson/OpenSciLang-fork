# 对哪些周期排列可以证明猜想？

## 背景

周期排列由一个晶胞重复而成。晶胞内的原子越少，可以变化的量就越少。目前已公布的结果有：

| 类型 | 已公布的结果 | 2026 年 12 月 25 日的状态 |
|---|---|---|
| 每个晶胞 1 个原子 | 面心立方最优：[Luo 和 Wei](https://arxiv.org/abs/2611.19696)，转述自 [Physics Commons](https://github.com/OpenRSI-Foundation/physics-commons/issues/5741) | 预印本 |
| 每个晶胞 2 个原子 | 六方密堆积最优：[Xinyi Bai](https://github.com/OpenRSI-Foundation/physics-commons/issues/6779) | Physics Commons 收录为“AI-checked”，未经专业人员审阅 |
| 密排层，允许有限的平移和高度变化 | 六方密堆积的顺序最优：[Jacob Damböck](https://github.com/OpenRSI-Foundation/physics-commons/issues/6926) | Physics Commons 收录为“AI-checked”，未经专业人员审阅 |

不应把这些情形当作未解决的问题重新证明。六方密堆积的晶胞含 2 个原子，因此第二项结果如果正确，就覆盖了猜想能够取到等号的第一类情形。

## 待解决

- **检查已公布的证明。** 选择一个步骤独立推导，寻找它没有覆盖的情形，并写明检查了哪些步骤。
- **扩大适用范围。** 例如每个晶胞 3 个或 4 个原子，或者比第三项结果更大的层间距和平移范围。
- **找出无法推广的原因。** 指出证明中的哪一步对更多原子不成立，并给出例子。

如果对晶胞内任意数量的原子都成立，整个猜想就得到证明，因为周期排列可以逼近最低能量。
