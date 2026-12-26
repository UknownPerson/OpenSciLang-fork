"""Generate the floating one-shell candidate, then compare its rounded values.
Only the separate rational checker certifies the bound.
"""
import os
import sys
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS',
             'NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[name]='1'
import json
import math
import warnings
from fractions import Fraction as Q
from pathlib import Path
import numpy as np
from numpy.polynomial.legendre import legvander, legder, legroots, legval
from scipy.optimize import linprog, OptimizeWarning

warnings.filterwarnings('ignore',message='Unrecognized options detected.*threads.*',
                        category=OptimizeWarning)
D=80
ALPHA=1.21

def spectrum(k):
    # -6 B_j(k) via associated Laguerre recurrence
    f=np.empty((len(k),D+1))
    f[:,0]=-1
    f[:,1]=1-k/2
    for i in range(1,D):
        f[:,i+1]=((2*k-2*i-4)*f[:,i]-i*f[:,i-1])/(i+4)
    return f/np.linalg.norm(f,axis=1)[:,None]

def space(t):
    # t = 4/(4+r^2). Use the limiting polynomial inequality at t=0.
    x=2*t-1
    f=np.empty((len(t),D+1))
    f[:,0]=2*x
    f[:,1]=4*x*x-1
    for i in range(1,D):
        f[:,i+1]=2*x*f[:,i]-f[:,i-1]
    z=(1-t)**-3/64
    b=z*(t**3*z/2-1)
    norm=np.linalg.norm(f,axis=1)
    return f/norm[:,None],b/norm,1/(norm*2*np.maximum(1e-60,t**3))

def charge(r,a,b,m,pol):
    lo=np.maximum(-1,1-r*r/(2*a*a))
    hi=np.maximum(-1,1-r*r/(2*b*b))
    if isinstance(pol,str):
        T=lo if pol=='lo' else hi
        on=(r<=2*b)&(pol!='zero')
    else:
        y0,y1=legval(lo,pol),legval(hi,pol)
        T=np.where(y0>y1,lo,hi)
        M=np.maximum(y0,y1)
        for z in legroots(legder(pol)):
            if abs(z.imag)<1e-8:
                z=z.real
                y=legval(z,pol)
                sel=(lo<z)&(hi>z)&(M<y)
                M[sel]=y
                T[sel]=z
        on=(r<=2*b)&(M>0)
    cols=legvander(T,m)*(ALPHA*on[:,None])
    cols[:,0]-=(r>=a)&(r<=b)
    return cols

def solve(a,b,m,margin=1.5e-8,rounds=32,verbose=True):
    cost=np.r_[np.arange(D+1)+2,np.full(m+1,0.5)]
    box=[(None,None)]*(D+1)+[(0,None)]*(m+1)
    def nodes(n):
        ang=np.linspace(0,2*np.arctan(2/.7),n)
        t=np.sin(ang/2)**2
        r=2/np.tan(np.maximum(ang,1e-50)/2)
        rr=np.r_[np.linspace(.7,2*b,n),
                 np.linspace(.93,1.02,n//5),
                 [v+h for v in [a,b,2*a,2*b] for h in (-1e-12,0,1e-12)]]
        return np.r_[r,rr],np.r_[t,4/(4+rr*rr)]
    kval=np.linspace(0,225,22501)
    rval,tval=nodes(12001)
    Ap=spectrum(kval)
    Ah,bh,wt=space(tval)
    K=spectrum(np.r_[np.linspace(0,180,321),190,210,225])
    A=[np.c_[K,np.zeros((len(K),m+1))]]
    rhs=[np.zeros(len(K))]
    r,t=nodes(144)
    H,v,f=space(t)
    for kind in ['zero','lo','hi']:
        idx=(r<=2*b) if kind!='zero' else np.ones(len(r),bool)
        A.append(np.c_[H[idx],f[idx,None]*charge(r[idx],a,b,m,kind)])
        rhs.append(v[idx])
    for it in range(rounds):
        mat,vec=np.vstack(A),np.hstack(rhs)
        res=linprog(cost,A_ub=mat,b_ub=vec-margin,bounds=box,method='highs-ds',
                    options={'threads':1,'primal_feasibility_tolerance':4e-10,
                             'dual_feasibility_tolerance':4e-10})
        if not res.success:
            print('solver failed',it,res.message,flush=True)
            return None
        h,q=res.x[:D+1],res.x[D+1:]
        B=charge(rval,a,b,m,q)
        vk=Ap@h+margin
        peaks=np.flatnonzero((vk[1:-1]>=vk[:-2])&(vk[1:-1]>vk[2:]))+1
        delta=(vk[peaks+1]-vk[peaks-1])/(2*(2*vk[peaks]-vk[peaks+1]-vk[peaks-1]))
        refined=spectrum(kval[peaks]+delta*(kval[1]-kval[0]))
        fk=np.vstack((Ap,refined))
        vk=np.r_[vk,refined@h+margin]
        vr=Ah@h+wt*(B@q)-bh+margin
        if verbose:
            print('%2d %4d %.12f %.2e %.2e %.7g' %
                  (it,len(mat),res.fun,vk.max(),vr.max(),rval[vr.argmax()]),flush=True)
        if max(vk.max(),vr.max())<0.30*margin:
            break
        if it in (7,15,23):
            keep=(res.slack<2e-5)|(np.arange(len(mat))%5==0)
            A=[mat[keep]]
            rhs=[vec[keep]]
        for is_k,vio in [(True,vk),(False,vr)]:
            idx=np.flatnonzero((vio>margin*.05)&(vio>=np.roll(vio,1))&(vio>=np.roll(vio,-1)))
            idx=idx[np.argsort(-vio[idx])[:130]]
            if not len(idx):
                continue
            if is_k:
                A.append(np.c_[fk[idx],np.zeros((len(idx),m+1))])
                rhs.append(np.zeros(len(idx)))
            else:
                A.append(np.c_[Ah[idx],wt[idx,None]*B[idx]])
                rhs.append(bh[idx])
    else:
        sys.exit('Iteration limit, no converged candidate.')
    print('shell',a,b,'degree',m,'cost %.12f violation %.3e rounds %d'%
          (res.fun,max(vk.max(),vr.max()),it+1),flush=True)
    return h,q

def encoded(a,b,h,q):
    def quantize(row):
        return [Q(round(v*2**50),2**50) for v in row]
    w=quantize(h)
    p=[sum((-1)**(j+i)*math.comb(j,i)*w[j] for j in range(i,D+1))
       *2**i/math.factorial(i+3) for i in range(D+1)]
    return dict(s='2',p=list(map(str,p)),a=str(a),b=str(b),
                q=list(map(str,quantize(q))))

if __name__=='__main__':
    a,b,m=.96,.99,16
    solution=solve(a,b,m)
    if solution is None:
        sys.exit('No candidate')
    h,q=solution
    out=encoded(a,b,h,q)
    path=Path(__file__).with_name('certificate.json')
    match=json.loads(path.read_text(encoding='utf-8'))==out
    print('Matches certificate.json:',match)
    if not match:
        sys.exit('Different floating candidate. Run verify.py on the archived certificate.')
