"""Run both independent HCP proofs, then compare exact intervals and controls.
Python 3.9+, standard library only. No downloads, outputs to stdout.
"""
from collections import Counter
from fractions import Fraction as Q
from math import factorial, isqrt
from pathlib import Path
from runpy import run_path

if not __debug__:
    raise RuntimeError("enable assertions")
directory = Path(__file__).resolve().parent

def overlap(a,b):
    assert max(a[0],b[0])<=min(a[1],b[1]),(a,b)

def constants(g,c):
    lo,hi=g['pi0'],g['pi1']
    assert c['pi'].bounds()[0]<lo<hi<c['pi'].bounds()[1]
    for n,p,q in [(2,1,6),(6,1,945),(12,691,638512875)]:
        a,b=c['hz'](Q(n)).bounds()
        assert a<p*lo**n/q<p*hi**n/q<b
    for m in (3,6):
        a,b=c['polynomials'](m)
        want=[Q(factorial(2*m-2-i),factorial(m-1)*factorial(m-1-i)*factorial(i)*2**(2*m-2-i))
              for i in range(m)]
        assert a==want
        assert b==[(1+i)*v-u for i,(v,u) in enumerate(zip(want+[0],[0]+want))]
    print('pi, zeta(2,6,12) and Fourier coefficients PASS')

def compare(g,c):
    L,U=g['L'],g['U']
    for x in (Q('.66'),Q('.68'),Q(2,3),Q('1.632763305')**2/4,
              Q(7997,12000),Q(15997,24000),L,U):
        (a,A),(b,B)=g['gaussian'](x)[:2]
        pairs=[(a,A),(b,B),g['signs'](x),(-A*A/(2*b),-a*a/(2*B))]
        for u,v in zip(pairs,c['columns'](x)):
            overlap(u,v.bounds())
    assert g['signs'](L-(U-L))[1]<0<g['signs'](U+(U-L))[0]
    print('8 shapes, 32 interval overlaps PASS. Adjacent shifted root brackets rejected.')

def weights(M,wrong=False):
    # r(n)=6 sum_{d|n} chi_{-3}(d), independent of planar enumeration.
    r=[0]*(M*M)
    for d in range(1,len(r)):
        a=(0,6,-6)[d%3]
        if a:
            for n in range(d,len(r),d):
                r[n]+=a
    w={3:Counter(),6:Counter()}
    for q in range(1,len(r)):
        count=r[q//3] if q%3==0 else r[q]//2
        if not count:
            continue
        for k in range(1,isqrt((M*M-1)//q)+1):
            sign=-1 if not wrong and q%3 and k%2 else 1
            for m in w:
                w[m][q*k*k]+=count*sign*k**(2*m-1)
    return w

def wrong_variable(g,c,minimum):
    # On ideal HCP, changing x to c/a without changing the coefficient is false.
    lo,hi=minimum
    elo=Q('-8.6110704593713856049165582681121545903300')
    ehi=Q('-8.6110704593713856049165582681121545903299')
    assert ehi-elo==Q(1,10**40) and elo<lo<hi<ehi
    ideal=Q(2,3)
    exact=c['columns'](ideal)[3].bounds()
    (a,A),(b,B)=g['gaussian'](ideal)[:2]
    overlap(exact,(-A*A/(2*b),-a*a/(2*B)))
    loss=max(exact[1],-a*a/(2*B))-lo
    assert Q('1.632993')**2<Q(8,3)
    assert 4*g['U']<Q('1.632764')**2
    wrong=15*Q('0.000229')**2
    assert loss<Q('0.000000728')<wrong<Q('0.050')
    # The cap changes branch exactly at |x-x*|^2=1/300.
    assert 15*Q(1,300)==Q('0.050')
    left,right=g['L'],g['U']
    assert (left-Q('0.60'))**2>Q(1,300) and (Q('0.73')-right)**2>Q(1,300)
    assert 15*(ideal-left)**2 < min(exact[0],-A*A/(2*b))-hi
    print('energy width 1e-40, cap crossover squared 1/300, ideal bound PASS')
    print('wrong c/a substitution rejected: true loss < 7.28e-7, wrong penalty > 7.86615e-7')

def controls(g,c):
    assert weights(c['M'])==c['weights']
    # The following changes affect only this in-memory stress test.
    c['M']=60
    try:
        c['constants'](6)
    except AssertionError as exc:
        assert len(exc.args)==1 and isinstance(exc.args[0],Q) and exc.args[0]>=Q(1,10**33)
        print('insufficient cutoff M=60 rejected')
    else:
        raise AssertionError('expected tail criterion failure')
    c['M'],c['N'],c['R']=90,96,14
    c['T']=18*(Q(1,3*12**3)+Q(1,2*12**4)+Q(1,5*12**5))
    c['tab']=c['shells']()
    c['rough'].cache_clear()
    def reset(w):
        c['weights']=w
        c['cc']={m:c['constants'](m) for m in (3,6)}
        c['modes']={n:c['root'](Q(n,3)) for n in w[3]}
    w=weights(90)
    assert w==c['planar']()
    reset(w)
    L,U=g['L'],g['U']
    A,B,G,E=c['columns'](L)
    gl,gh=G.bounds(),c['columns'](U)[2].bounds()
    assert gl[1]<0<gh[0]
    overlap(g['signs'](L),gl)
    overlap(g['signs'](U),gh)
    assert A.bounds()[1]*(-gl[0])/(4*L*B.bounds()[0]**2)<Q(1,10**30)
    assert Q('-8.6110704593713856049165582681121545903300')<E.bounds()[0]-Q(1,10**64)
    assert E.bounds()[1]<Q('-8.6110704593713856049165582681121545903299')
    z=min(c['curvature'](Q(i,2000),Q(i+1,2000)) for i in range(1200,1460))
    assert z>30
    print('M=80,90 weights match divisor counts. M=90 N=96 R=14: modes',
          len(c['modes']),'curvature bound',c['show'](z,z,10),'root and tangent PASS')
    reset(weights(90,True))
    a,b,_,_=c['columns'](Q(2,3))
    u,v=g['gaussian'](Q(2,3))[:2]
    assert u[1]<81<a.bounds()[0] and v[1]<2187<b.bounds()[0]
    print('lost phase rejected, incorrect A,B',a.out(10),b.out(10))

if __name__=='__main__':
    print('=== 3D Gaussian ===')
    g=run_path(str(directory/'gaussian.py'))['main'].__globals__
    first=g['main']()
    print('=== vertical columns ===')
    c=run_path(str(directory/'columns.py'))['main'].__globals__
    second=c['main']()
    overlap(first,second)
    print('=== independent comparisons ===')
    constants(g,c)
    compare(g,c)
    wrong_variable(g,c,first)
    controls(g,c)
    print('PASS: both proofs, exact overlap, controls')
