"""Independent exact all-k check for original and rescaled dual-R5.
Input is repository data only. Integer trigonometry + cubic Hermite enclosures.
"""
from fractions import Fraction as R
from math import factorial,ceil,floor
import json
from pathlib import Path

Q=10**36
PI=3141592653589793238462643383279502884   # floor(10^36 pi)
EPS=R(10**5,Q)


def need(x,msg):
    if not x:
        raise ArithmeticError(msg)


def angle_controls():
    def arc(x):
        a=sum((-1)**j*R(1,(2*j+1)*x**(2*j+1)) for j in range(34))
        return a,a+R(1,69*x**69)
    a,b=arc(5)
    c,d=arc(239)
    need(PI<Q*(16*a-4*d)<Q*(16*b-4*c)<PI+1,"pi interval")
    need(factorial(34)>Q,"Taylor tail")
    need(sincos(0,1)==(0,Q),"zero")
    s,c=sincos(PI,2*Q)
    need(abs(c)<=100 and abs(s-Q)<=100,"quarter period")


def sincos(n,d):
    """Integers approximating Q*(sin(n/d),cos(n/d)) to under 10^5 units."""
    m=(2*n*Q+d*PI//2)//(d*PI)
    u=(2*n*Q-m*d*PI)//(2*d)
    need(0<=m<=820 and abs(u)<Q,"angle reduction")
    c,t,s=Q,Q,0
    for j in range(1,34):
        t=t*u//(Q*j)
        v= -t if j%4>=2 else t
        if j%2:
            s+=v
        else:
            c+=v
    return ((s,c),(c,-s),(-s,-c),(-c,s))[m%4]


def run(data):
    angle_controls()
    L,tau=R(data["R"]),R(data["tau"])
    rows=[(R(r),R(w)) for r,w in data["shells"]]
    need(all(0<r<=5 and w>=0 for r,w in rows) and L==5 and tau>0,"radii")
    N=len(rows)
    need(N==48 and ceil(sum(w*r**4/5 for r,w in rows)+tau*L**7/35)<=88589,"moments")
    coeff=[(r.numerator,r.denominator,floor(Q*w/r),floor(Q*w)) for r,w in rows]
    u=sum(w/r for r,w in rows)
    v=sum(w for r,w in rows)
    es=EPS*u+R(2*N,Q)
    ec=EPS*v+R(2*N,Q)
    M4=sum(w*r**4/5 for r,w in rows)+tau*L**7/35
    lam=R("1.00326016176")
    target=1-1/lam
    tail=1-u/256-tau*(1+L*256)/256**3
    need(tail>target,"high-frequency tail")
    print("M4 <=",ceil(M4),"tail >= ",floor(tail*10**12),"/ 1e12")
    print("required W >=",target)

    def point(k):
        if k==0:
            return 1+v-tau*L**3/3,R(0),R(0),R(0)
        ss=cc=0
        n,d=k.numerator,k.denominator
        for a,b,h,g in coeff:
            s,c=sincos(n*a,d*b)
            ss+=s*h
            cc+=c*g
        S,C=R(ss,Q*Q),R(cc,Q*Q)
        s,c=sincos(5*n,d)
        s,c=R(s,Q),R(c,Q)
        f=1+S/k-tau*s/k**3+tau*L*c/k**2
        fp=C/k-(S+tau*L*L*s)/k**2-3*tau*L*c/k**3+3*tau*s/k**4
        ef=es/k+tau*EPS*(1/k**3+L/k**2)
        ep=ec/k+(es+tau*L*L*EPS)/k**2+3*tau*EPS*(L/k**3+1/k**4)
        return f,fp,ef,ep

    def left(v,h):
        f,g,err,eg=v
        return f-err+min(0,h*g/3-abs(h)*eg/3)

    todo=[(R(0),R(256),point(R(0)),point(R(256)),0)]
    count=0
    maxdepth=0
    while todo:
        l,h,x,y,depth=todo.pop()
        step=h-l
        bound=min(left(x,step),left(y,-step))-M4*step**4/384
        if bound>=target:
            count+=1
            maxdepth=max(maxdepth,depth)
            continue
        need(depth<45 and min(x[0]+x[2],y[0]+y[2])>=target,"negative or unresolved")
        m=(l+h)/2
        z=point(m)
        todo.extend([(l,m,x,z,depth+1),(m,h,z,y,depth+1)])
    print("Hermite certified [0,256], leaves",count,"max depth",maxdepth)
    k=R("60.0965623")
    f,g,err,eg=point(k)
    need(f-err>target and f+err<1-1/R("1.00326016177"),"negative control")
    print("W at",k,"enclosed x 1e17",floor((f-err)*10**17),ceil((f+err)*10**17))
    print("lambda=1.00326016176 accepted, 1.00326016177 rejected")


if __name__=="__main__":
    run(json.loads(Path(__file__).with_name("inputs.json").read_text(encoding="utf8"))["r5"])
