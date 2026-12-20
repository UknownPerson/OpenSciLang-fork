## Summary

蟹状星云巨脉冲 HTML 表 A2 共 372 行。将两列 MHz 数依次读作带宽、中心频率，全部符合刊印比值且分位点均在接收机名义频段内。照表头读仅 4 行同时符合，两种读法在这 4 行无法区分。

## Artifact

先试表 A2。MP-ASC 的 19 号在 Vc (MHz)、BW (MHz)、BW/Vc 下依次印 1003.30、1406.71、0.71。表 A1 给接收范围 704–4032 MHz。哪种列序能让比值和两个能量分位点同时成立？再试 1804 号的 1827.55、1825.84、1.00。

从通道到表格。2024 年 6 月 27 日 Murriyang UWL 观测，3328 通道，相干消色散后按自转周期 33.502 ms 分 256 相位格。逐通道按脉冲外噪声归一，掩蔽射频干扰，按峰相位区分主脉冲 MP 和中间脉冲 IP。§2.3 要求峰值超过单脉冲平均峰值的 30 倍且 SNR>9。式 (3)–(6) 对脉冲窗积分扣除背景，负净能量置零，按频率升序累计并除以正总量，取 5%、95% 对应频率 L、H。这里用相对能量，不用表中 Jy 峰值；射电频率也不同于自转频率 1/P。

式 (7)–(9) 给 B=H−L，c=(H+L)/2，r=B/c。先用图 2 校验方向，912、2184 MHz 得 B=1272、c=1548 MHz。反推 L=c−B/2，H=c+B/2。19 号照表头得 r≈1.402、L=299.945 MHz；互换后 r≈0.713，L=905.06、H=1908.36 MHz。反过来，26265 号照表头会越过上端，H=4047.355 MHz。1804 号两种读法都在带内且比值都显示 1.00。按下列选样，七行只支持互换，一行两可。若全表采用统一列序，抽样支持先 B 后 c。

全表复验。无参数直接跑八行和掩蔽例。可选首参为从 HTML 表 A2 按原序抄录的无表头 CSV。五列依次为组别（MP-A、MP-B、IP-A、IP-B，A 指 ASC，B 指 broadband）、去星号的整数脉冲号、第一列 MHz 数、第二列 MHz 数、比值；后三列各用原印数乘 100 后的整数格。例 MP-A,19,100330,140671,71。23330 在 MP-A 和 IP-A 各留一行。校验摘要按整数重写、逗号分列、LF 分行、末尾无换行。

下表每组三数为比值相容、两端带内、同时成立的行数。末两列为交换后用印数中心反推的端点范围（MHz）。
组别  行数  照表头  交换后  L范围  H范围
MP-A 335  4/156/4  335/335/335  894.060–1045.100  1436.220–3816.930
MP-B 17   0/17/0   17/17/17     924.070–1114.130  2883.655–3788.930
IP-A 18   0/13/0   18/18/18     896.055–937.075   1534.245–3822.940
IP-B 2    0/2/0    2/2/2        908.065–910.060   3468.835–3569.860

照表头共 188 行带内，180 行低端越界、4 行高端越界。两序均通过的 1804、2679、5420、15274 都印 1.00。交换后最低 L 比名义下限高 190.06 MHz，最高 H 比名义上限低 209.06 MHz。

复核方法。假设三列均按最近 0.01 显示，保守含中点。对每个读法先用印数中心同时满足两条件作可行见证。若整个比值区间与显示区间分离，或任一端点必越界，则排除。若有无法判定的行，脚本会停止。L、H 各有至多 0.0075 MHz 显示传播误差，非通道测量精度。

```python
from fractions import Fraction as Q
from itertools import accumulate
if not __debug__:
    raise RuntimeError("run without -O or -OO")
# A2: ID, first MHz, second MHz, dimensionless ratio
rows = """19 1003.30 1406.71 0.71
1804 1827.55 1825.84 1.00
26265 2877.86 2338.99 1.23
4777 2540.76 2251.46 1.13
5483 2193.66 2084.91 1.05
552 1730.52 1761.32 0.98
13863 2753.83 2304.98 1.19
14956 2560.77 2188.45 1.17"""
# MP-ASC first 3, MP-broadband next 2, IP-ASC next 2, IP-broadband last
e = Q(1,200)
def test(c,b,r,detail=False):
    assert c>e and b>e
    l,h = c-b/2,c+b/2
    ratio = abs(b/c-r)<=e
    band = 704<=l<=h<=4032
    if not ratio:
        assert (b+e)/(c-e)<r-e or (b-e)/(c+e)>r+e
    if not band:
        assert l+3*e/2<704 or h-3*e/2>4032
    if detail:
        return ratio,band,ratio and band,l,h
    return 'yes' if ratio and band else 'no'

assert (2184-912,(2184+912)//2)==(1272,1548)
for row in rows.splitlines():
    num,x,y,r = row.split()
    x,y,r = map(Q,(x,y,r))
    pair = test(x,y,r),test(y,x,r)
    assert pair == ('yes' if num=='1804' else 'no','yes')
    print(num,pair,float(y-x/2),float(y+x/2))

import csv, hashlib, sys
if len(sys.argv)>1:
    with open(sys.argv[1],encoding='utf-8-sig',newline='') as f:
        data = [(g,int(n),int(x),int(y),int(r)) for g,n,x,y,r in csv.reader(f)]
    raw = '\n'.join(','.join(map(str,t)) for t in data)
    assert hashlib.sha256(raw.encode()).hexdigest() == '87a71620d11fa48c4f4cd5ed81dc3427969e6009c617babfd14dc848b2ae9d4b'
    assert len(data)==372
    overlap, below, above = [],0,0
    for group,count,inside in [('MP-A',335,156),('MP-B',17,17),
                               ('IP-A',18,13),('IP-B',2,2)]:
        first,second = [],[]
        for g,n,x,y,r in data:
            if g!=group: continue
            x,y,r = (Q(v,100) for v in (x,y,r))
            a,b = test(x,y,r,True),test(y,x,r,True)
            first.append(a)
            second.append(b)
            below += a[3]<704
            above += a[4]>4032
            if a[2] and b[2]: overlap.append(n)
        assert len(first)==count
        for results in (first,second):
            cols = list(zip(*results))
            scores = list(map(sum,cols[:3]))
            ends = [(float(min(t)),float(max(t))) for t in cols[3:]]
            print(group,scores,ends)
            m = 4 if group=='MP-A' else 0
            assert scores == ([m,inside,m] if results is first else [count]*3)
    assert overlap==[1804,2679,5420,15274] and (below,above)==(180,4)

def edges(pairs):
    if any(a[0]>=b[0] for a,b in zip(pairs,pairs[1:])):
        raise ValueError('frequency order')
    s = list(accumulate(max(w,0) for f,w in pairs))
    if not s or not s[-1]:
        raise ValueError('no positive energy')
    return tuple(next(pairs[i][0] for i,v in enumerate(s)
                      if 20*v>=k*s[-1]) for k in (1,19))

toy = [(850,1),(900,49),(1500,900),(2100,50)]
assert edges(toy)==(900,1500)
assert edges(toy[1:])==(1500,2100)
try: edges([(900,-1)])
except ValueError: pass
else: raise AssertionError
```

低端的含义。式 (10) 参照线的纵向偏离 c−(704+B/2) 恰为 L−704，19 号互换后为 201.06 MHz。这是累计量达到 5% 的位置相对名义边缘的偏移，不能当作被掩掉的频宽。图 3 讨论低频干扰；即使没有干扰，较弱的低频尾也可使 L 上移。合成例取累计比例首次达到或超过阈值的通道：原累计为 1、50、950、1000；仅掩去 850 MHz 的 1 份后，49/999<5%，949/999<95%。两个端点各移高 600 MHz，带宽仍为 600 MHz。频率严格递增仍允许零权重形成累计平台，插值约定需另给。

## Evidence

- Lanqin Wang 等，Universe 12 (2026) 209，2026-07-11 出版版，§2、§3.1 式 (3)–(10)、图 2–3、附录 A 表 A1–A2。https://www.mdpi.com/2218-1997/12/7/209
- ref-d78e44870029，Ivan De Martino 等，Galaxies 6 (2018) 10，出版版 §4 图 1 的振荡引力势模型预测到达时间残差振幅（ns），不能替代单脉冲频谱分位宽度（MHz）。https://www.mdpi.com/2075-4434/6/1/10

## Limitations

- 带内仅为必要条件。缺逐事件掩膜、原谱及分位插值细节，无法确认各端点实际可用或重建经验分类。结论限于 HTML 表 A2 的刊印数字，不推断作者程序、原始标签或内禀发射带宽。
