"""Floating point search, never the verification step. See check.py for exact arithmetic."""
import os
for key in 'OPENBLAS_NUM_THREADS OMP_NUM_THREADS MKL_NUM_THREADS NUMEXPR_NUM_THREADS BLIS_NUM_THREADS VECLIB_MAXIMUM_THREADS'.split():
    os.environ[key]='1'
import json
from pathlib import Path
from fractions import Fraction as Q
from math import factorial, comb
from warnings import filterwarnings
import numpy as np
from scipy.optimize import linprog, OptimizeWarning
filterwarnings('ignore', message='Unrecognized options detected', category=OptimizeWarning)
root=Path(__file__).resolve().parent
j1=.910722
j2=1.092018
j3=2.209058
cuts=[.91,1.007,1.021,1.07,1.32,1.35,1.375,1.42,1.44,1.50]+[v/10000 for v in range(10130,10171,5)]


def primary(r,terms):
    # Vectorized piecewise corrections including a conservative value at each jump.
    if len(terms)==0:return np.zeros((len(r),0))
    t=r[:,None]**2
    data=np.asarray(terms)
    a,m,b=(data[:,:3].T/10000.)**2
    bound=data[:,3]
    L=j1
    U=j2
    def right(z):return np.maximum(0,1-(np.maximum(z-m,0)/(b-m))**2)
    def left(z):return np.maximum(0,1-(np.maximum(m-z,0)/(m-a))**2)
    face=left(t)+right(t)-1
    short=right(t/L)**2
    med=left(t/U)**2
    far=right(t/j3)**2
    loss=np.where(t<=.91**2+1.e-12,9+.5*bound,
                  np.where(t<=1.32**2+1.e-12,2.5*(short+med),
                           np.where(t<=1.42**2+1.e-12,2.,
                                    np.where(t<=1.44**2+1.e-12,1.5,far))))
    loss+=((t>=1.07**2-1.e-12)&(t<=1.375**2+1.e-12))*(14-bound)/2
    return face-loss


def allowed(a,m,b):
    x,y,z=(np.array([a,m,b])/1.e4)**2
    lo,hi=y-x,z-y
    return (a>=9440 and b<=9950 and a<m<b and
            max(lo,hi)**2*2*.545*hi<=hi*hi*.91*x and
            ((.987**2-y)/hi)>=.55)


def pool(step=10):
    return [(m-l,m,m+u,10) for m in range(9710,9781,step)
            for l in range(130,221,step*2) for u in range(140,231,step*2) if allowed(m-l,m,m+u)]


def values(r,terms):
    if not terms:return np.zeros((len(r),0))
    data=np.asarray(terms)
    P=primary(r,data[:,:4])
    a,m,b,n,z,B=data.T
    z=z/1200.
    B=B/10000.
    M=(m/10000.)**2
    H=(b/10000.)**2
    t=r[:,None]**2
    # Secant of sqrt over [m^2,b^2] gives an upper bound on the short chord.
    k=2*.544639*B/((b+m)/10000)
    cut=(t-B**2+k*(m*b)/1.e8)/(1-k)
    short=np.maximum(0,1-(np.maximum(cut-M,0)/(H-M))**2)
    P-=np.where(t<=.91**2+1.e-12,27*z,2.5*z*short)
    # From 1.021 onward for the selected auxiliary layers the upper-close
    # contribution is 1. The extra guard also screens exploratory layers.
    P-=np.where((t>=1.021**2-1.e-12)&(t<=1.32**2+1.e-12)&(z>0),2.5*(1-np.maximum(0,1-(np.maximum(M-t/j2,0)/(M-(a/10000.)**2))**2)**2),0)
    P-=np.where((t>1.32**2+1.e-12)&(t<=1.35**2+1.e-12)&(z>0),.5,0)
    # Price for at most 2 full and two extra light centres.
    F=np.maximum(0,1-(np.maximum(t/j3-M,0)/(H-M))**2)**2
    P-=np.where((t>1.44**2+1.e-12)&(t<=1.50**2+1.e-12),z*(2-F),
                np.where((t>1.50**2+1.e-12)&(t<=B*B*j3+1.e-12),z,0))
    P+=np.where((t>1.007**2+1.e-12)&(t<B**2-1.e-12),z,0)
    return P


def geometry(theta,d,s,terms):
    t=np.cos(theta/2)**2
    nz=(s*np.sin(theta/2))**-6
    j=np.arange(2,d+3)
    V=np.sin(theta[:,None]*j)/np.sin(theta)[:,None]
    V[theta==np.pi]=(-1.)**(j+1)*j
    norm=np.linalg.norm(V,axis=1)
    r=s*np.tan(theta/2)
    full=np.zeros((len(r),d+1+len(terms)))
    full[:,:d+1]=V
    keep=(r<=1.52)
    full[keep,d+1:]=-values(r[keep],terms)/np.maximum(2*t[keep,None]**3,1.e-30)
    return full/norm[:,None],nz*(.5*t**3*nz-1)/norm,norm


def spectral(k,d):
    # The B_j basis and the equivalent sine representation used above are
    # derived in lj-fixed-80. Here the positive common factor is 6 exp(-k).
    S=np.empty((d+1,len(k)))
    S[0]=-np.exp(-k)
    S[1]=S[0]*(.5*k-1)
    for j in range(1,d):
        S[j+1]=((2*k-2*j-4)*S[j]-j*S[j-1])/(j+4)
    return (S/np.linalg.norm(S,axis=0)).T


def kmat(k,d,nterms):
    return np.pad(spectral(k,d),((0,0),(0,nterms)))


def getrows(k,theta,d,s,terms,pad):
    A,B,H=geometry(theta,d,s,terms)
    J=kmat(k,d,len(terms))
    return np.vstack((J,A)),np.r_[np.zeros(len(k)),B]-pad,H


def find_extrema(k,theta,d,s,terms,y,pad,tol):
    # Refine violations of the two continuous inequalities. Jump points are in the fixed grid.
    active=[x for x,v in zip(terms,y[d+1:]) if v>0]
    z=np.r_[y[:d+1],y[d+1:][y[d+1:]>0]]
    def space(t):
        A,b,_=geometry(t,d,s,active)
        return A@z-b+pad
    def spec(w):
        return spectral(w,d)@y[:d+1]+pad
    add=[];worst=-1.
    for arr,fn in [(k,spec),(theta,space)]:
        v=fn(arr)
        worst=max(worst,np.max(v))
        ix=np.flatnonzero((v[1:-1]>v[:-2])&(v[1:-1]>=v[2:])&(v[1:-1]>-1.e-4))+1
        if not len(ix):add.append(np.empty(0));continue
        l,h=arr[ix-1],arr[ix+1]
        for _ in range(23):
            x=(l+l+h)/3.;w=(l+h+h)/3.
            left,right=np.split(fn(np.r_[x,w]),2)
            l,h=np.where(left<right,x,l),np.where(left<right,h,w)
        new=(l+h)/2
        loc=np.r_[arr[ix],new]
        val=np.r_[v[ix],fn(new)]
        worst=max(worst,np.max(val))
        add.append(loc[val>tol])
    return worst,add


def optimize(terms,d=80,s=2.,pad=3.e-9,tol=2.e-10,nit=14,verbose=False,trim=True,details=False):
    ks=2.6*d+25
    v=np.r_[np.arange(d+1)+2.,[row[3]/2 for row in terms]]
    def kde(z):return ks*np.linspace(0,1,z*d+1)**2
    def thetas(z):
        sub=8/z
        return np.unique(np.r_[np.linspace(2*np.arctan(.70/s),np.pi,z*d+1),
                              2*np.arctan(np.r_[cuts,np.arange(.927,1.036,sub*.00047),
                                               np.arange(1.441,1.484,sub*.00092)]/s)])
    k=kde(8);theta=thetas(8)
    kf=kde(85);tf=thetas(80)
    a,b,H=getrows(k,theta,d,s,terms,pad)
    options=dict(threads=1,parallel=False,dual_feasibility_tolerance=tol,
                 primal_feasibility_tolerance=tol)
    kept=None
    for loop in range(nit):
        def fit(idx):
            return linprog(v,A_ub=a[idx],b_ub=b[idx],bounds=[(None,None)]*(d+1)+[(0,None)]*len(terms),
                           method='highs-ds',options=options)
        ix=np.arange(len(b))
        sel=ix if kept is None else kept
        ans=fit(sel)
        if kept is not None and (not ans.success or (a@ans.x-b).max()>tol*4):
            sel=ix;ans=fit(sel)
        if not ans.success:
            print('failed d,s,round',d,s,loop,ans.message,flush=True)
            return None
        y=ans.x
        err,(k0,t0)=find_extrema(kf,tf,d,s,terms,y,pad,tol*2)
        n=np.sum(y[d+1:]>0)
        if verbose:print('it',loop,len(sel),n,'%.10f'%ans.fun,'%.1e'%err,flush=True)
        if err<=tol*3 or len(k0)+len(t0)==0 or loop==nit-1:break
        a0,b0,h0=getrows(k0,t0,d,s,terms,pad)
        if trim:
            rm=a@y-b
            kept=np.r_[np.flatnonzero(rm>-(.0004 if loop==0 else .00002)),len(b)+np.arange(len(b0))]
        a=np.vstack((a,a0));b=np.r_[b,b0]
    active=[(row,round(float(c),10)) for row,c in zip(terms,y[d+1:]) if c>1.e-10]
    print('degree %d scale %.6g cost %.11f err %.2g active %d/%d'%(d,s,ans.fun,err,n,len(terms)),flush=True)
    if details:
        print('active',active,flush=True)
        sample=np.arange(.91,1.501,.00002)
        P,B,N=geometry(2*np.arctan(sample/s),d,s,[r for r,c in active])
        yz=np.r_[y[:d+1],[c for r,c in active]]
        slacks=(B-P@yz)*N*2/(1+(sample/s)**2)**3
        print('lowest sampled gaps',[(round(sample[i],6),round(slacks[i],8)) for i in np.where((slacks[1:-1]<slacks[2:])&(slacks[1:-1]<=slacks[:-2])&(slacks[1:-1]<.0005))[0]+1][:25])
    return ans.fun,err,y


def payload(y,d,s,terms):
    # The monomial conversion is exact after the initial dyadic rounding.
    scaled=[Q(int(round(c*2**50)),2**50) for c in y]
    mono=[Q(2**i,factorial(i+3))*sum((-1)**(i+j)*comb(j,i)*scaled[j] for j in range(i,d+1)) for i in range(d+1)]
    return {'s':str(Q(str(s))),'p':list(map(str,mono)),
            'layers':[list(row)+[str(c)] for row,c in zip(terms,scaled[d+1:]) if c]}


def candidates():
    out=[]
    for a,m,b,n in pool():
        out.append((a,m,b,n,0,10150))
        if a>=9480 and 9730<=m<=9770:
            for B in (10150,10170):
                out.append((a,m,b,n,200,B))
    return out

if __name__=='__main__':
    terms=candidates()
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scan',action='store_true',help='repeat the optional degree/scale comparisons')
    args=parser.parse_args()
    out=optimize(terms,d=80,s=2.,pad=3.e-9,tol=2.e-10,nit=14)
    if out is None:
        raise SystemExit('solver failed')
    found=payload(out[2],80,2.,terms)
    rows=found['layers']
    if all(n==10 and z==200 for a,m,b,n,z,y,c in rows):
        found['layers']=[[a,m,b,y,c] for a,m,b,n,z,y,c in rows]
    expected=root/'solution.json'
    print('solution.json reproduced:',found==json.loads(expected.read_text(encoding='utf-8')))
    saved=json.loads(expected.read_text(encoding='utf-8'))
    restricted=[(a,m,b,10,200,Y) for a,m,b,Y,c in saved['layers']]
    extra=[(64,1.5),(72,1.75),(80,1.5),(80,2.25),(88,2),(96,2.),(108,2.2)]
    for d,s in (extra if args.scan else [(96,2.)]):
        out=optimize(restricted,d=d,s=s,pad=2.e-9,tol=1.5e-10,nit=12)
        if out is None:
            continue
        term=payload(out[2],d,s,restricted)
        if Q(term['p'][-1])<0:
            print('rejected: negative leading coefficient')
        if d==96:
            term['layers']=[[a,m,b,y,c] for a,m,b,n,z,y,c in term['layers']]
            ref96=json.loads((root/'solution96.json').read_text(encoding='utf-8'))
            print('solution96.json reproduced:',term==ref96)
