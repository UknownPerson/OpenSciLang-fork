"""Supplement. Reuse the core, dilate every coordinate, count new ideal sites by balls."""
from fractions import Fraction as F
from math import comb
from audit import pretty
from hcp import REF232
from witness import ELO,EHI,witness,energy

def bonus(a,h,dilation,B,R,n):
    # N(u) >= K(u-C)^3-n for the newly added sites, B < u <= R.
    C,K=F('0.71'),F(4,3)*F('3.14')*F('1.414')
    assert F('1.414')**2<2 and C*C>F(1,2)
    # pi/4 = atan(1/2)+atan(1/3). The partial sums below end in negative terms.
    assert 4*sum(F((-1)**j,(2*j+1)*v**(2*j+1)) for j in range(6) for v in (2,3))>F('3.14')
    B,R=F(B),F(R)
    assert R>B>1/a and 0<dilation<=1
    I=sum(F(comb(3,j),3+j)*(-C)**j*(B**(-3-j)-R**(-3-j)) for j in range(4))
    weighted=K*((R-C)**3/R**6+6*I)-n/B**6
    assert weighted>0
    return dilation*(1-(B*a)**-6/2)*weighted/(a+h/B)**6

def split_at_200(a,h,x,first,n):
    # Recompute shells by the i,j triangular form used for the original witness.
    # Enclose both moments before combining, with the rational x=t^{-6}.
    from witness import shells,root,W,radial_moments,add,energy
    table=shells(200)
    assert sum(m for q,m in table.items() if q<=12*160**2)==n
    data=(0,0,0,0)
    extra=0
    for q,m in table.items():
        if q<=12*160**2: continue
        extra+=m
        v=root(a*a*q/12)+int(h*W)
        data=add(data,radial_moments(v,m))
    assert extra==23126678
    print('160 to 200, increment only')
    _,inc=energy(data,extra,x)
    # A prism of radius < C covers the indicated annulus on the reference lattice.
    C=F(71,100)
    D,J=200+C,480-C
    slope=a+(a*C+h)/D
    vol=F(4,3)*F('3.14')*F('1.414')*(D**-3-J**-3)
    loss=vol*x*(1-(200*a)**-6/2)/slope**6
    prior=F(pretty(first,18,True))
    upper=prior+F(pretty(inc,18,True))-F(pretty(loss,18))
    print('200 to 480, decrease >=',pretty(loss,18))
    print('split upper at 480',pretty(upper,18,True))
    assert upper<=F('-8.611070468905470944')
    # Round the #232 two-parameter HCP reference outwards, to 18 decimals.
    # The independent interval from hcp.py is already sufficient for this result.
    lo,hi=REF232
    flo,fhi=F(pretty(lo,18)),F(pretty(hi,18,True))
    assert ELO<=flo<=lo<hi<=fhi<=EHI
    print('HCP #232 outward',pretty(flo,18),pretty(fhi,18,True))
    for desc,L in [('independent',ELO),('#232',flo),('coarse',F('-8.611072'))]:
        ok=upper<L
        assert ok==(desc!='coarse')
        print(desc,'L - upper =',pretty(L-upper,18),'certifies:',ok)
    return upper


if __name__=='__main__':
    a,h,delta2,base,data,n=witness(160)
    assert n==24264338
    for d in (F('0.982213'),F('0.982214')):
        print('R=48 dilated to',d)
        l,u=energy(base,655246,(delta2/d**2)**3)
        if d==F('0.982213'): assert u<ELO
        else: assert l>EHI
    x=(delta2/F('0.982218')**2)**3
    print('R=160 dilated to 0.982218')
    l,u=energy(data,n,x)
    assert l>EHI
    for R in (480,720):
        loss=bonus(a,h,x,160,R,n+1)
        print('R',R,'decrease >=',pretty(loss,18),'half <=',pretty(u-loss,18,True))
        assert u-loss<ELO
    split_at_200(a,h,x,u,n)
