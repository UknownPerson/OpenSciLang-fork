"""Optional floating-point search. Neither a proof nor needed to check it."""
import os
os.environ['OPENBLAS_NUM_THREADS'] = os.environ['OMP_NUM_THREADS'] = '1'
from fractions import Fraction as Q
from math import ceil, comb, factorial, floor, radians, sin
from pathlib import Path
import json
import numpy as np
from scipy.optimize import linprog
from scipy.signal import find_peaks


def shell(a,b):
    d=.91
    l=ceil(2*b*sin(radians(28.5))*1e5)/1e5
    u=floor(2*a*sin(radians(31.5))*1e5)/1e5
    end=ceil(2*b*sin(radians(48))*1e5)/1e5
    if not (d<l<u and end>1.32 and b<1.01 and a>.94):return
    diff=b*b-a*a
    if b*b-d*d/4+(diff/d)**2 >= d*d:return
    if 1.382*(b*b-1.32**2/4)+(diff/1.32)**2 >= d*d:return
    return 10,[(a,b,1),(0,d,-15),(d,l,-2.5),(u,1.32,-2.5),(1.32,end,-2)]


def batch():
    terms = []
    for i in range(-60, 61):
        for width in (.012, .016, .019):
            c = .975+.0002*i
            term = shell(round(c-width,5), round(c+width,5))
            if term:
                terms.append(term)
    return terms


def lag(k,d):
    # Ignore the common factor 1/6; exponential improves numerical range.
    k = np.asarray(k)
    out = np.empty((len(k),d+1),order='F')
    out[:,0] = np.exp(-k)
    out[:,1] = out[:,0]*(.5*k-1)
    for j in range(1,d):
        out[:,j+1]=((2*k-2*j-4)*out[:,j]-j*out[:,j-1])/(j+4)
    return out


def U(theta,d):
    # y=theta/2=atan(r/s); r tends to infinity as theta tends to pi.
    x = 2*np.cos(theta)
    out = np.empty((len(x),d+1),order='F')
    out[:,0]=x
    out[:,1]=x*x-1
    for j in range(1,d):
        out[:,j+1]=x*out[:,j]-out[:,j-1]
    return out


def phys(theta,d,s):
    # Divide the r-space constraint by 2*t^3.
    t = np.cos(theta/2)**2
    z = 1/(s**6 * np.sin(theta/2)**6)
    return U(theta,d), z*(.5*t**3*z-1)


def run(terms):
    d, s, kn, rn = 80, 2., 8, 8
    tol, pad, maxiter = 5e-10, 3e-8, 20
    method = 'highs-ds'
    r0 = .70
    kmax = 2.5*d+25
    opt = dict(presolve=True,dual_feasibility_tolerance=tol,primal_feasibility_tolerance=tol,
               ipm_optimality_tolerance=tol)
    # terms are (bound, [(a,b,penalty),...]) on distance intervals
    limits=sorted({r0,np.inf}|{v for m,bands in terms for lo,hi,c in bands for v in (lo,hi) if v>=r0})
    intervals=[(2*np.arctan(lo/s),2*np.arctan(hi/s),
                [sum(c for l,h,c in bands if l<=lo and hi<=h) for m,bands in terms])
               for lo,hi in zip(limits,limits[1:])]
    def mat(x,j):
        if j<0:
            a = -lag(x,d)
            b = np.zeros(len(x))
            if terms:a = np.c_[a,np.zeros((len(x),len(terms)))]
        else:
            a,b = phys(x,d,s)
            if terms:
                f = np.array(intervals[j][2])
                a = np.c_[a,-.5*f[None,:]/np.maximum(np.cos(x/2)**6,1e-42)[:,None]]
        norm = np.linalg.norm(a[:,:d+1],axis=1)
        return a/norm[:,None], b/norm - pad
    dd = [(-1,0,kmax)]+[(j,l,h) for j,(l,h,f) in enumerate(intervals)]
    def points(j,lo,hi,n=1):
        if j<0:return np.linspace(0,1,n*kn*d+1)**2*kmax
        return np.linspace(lo,hi,int(np.ceil(n*rn*d*(hi-lo)/np.pi))+2)
    fine = [points(j,l,h,20) for j,l,h in dd]
    grid = [points(j,l,h) for j,l,h in dd]
    def matrices(xx):
        a,b=zip(*(mat(x,j) for x,(j,l,h) in zip(xx,dd)))
        return np.vstack(a),np.hstack(b)
    af,bf=matrices(fine)
    c = np.r_[np.arange(d+1)+2.,[m/2 for m,bands in terms]]
    bounds = [(None,None)]*(d+1)+[(0,None)]*len(terms)
    best=None
    for loop in range(maxiter):
        a,b = matrices(grid)
        res = linprog(c,A_ub=a,b_ub=b,bounds=bounds,method=method,options=opt)
        if not res.success:
            raise RuntimeError(res.message)
        y=res.x
        vv = af@y-bf
        vl=np.split(vv,np.cumsum(list(map(len,fine)))[:-1])
        errors = [vi.max() for vi in vl]
        best=y
        for n,(j,l,h) in enumerate(dd):
            v=vl[n]
            inds=find_peaks(v)[0]
            inds=inds[v[inds]>-1e-4]
            if not len(inds):continue
            # ternary refinement of local maxima in one vectorized batch
            p, q = fine[n][inds-1], fine[n][inds+1]
            for it in range(29):
                r=(p*2+q)/3
                t=(p+q*2)/3
                an,bn=mat(np.r_[r,t],j)
                left,right=np.split(an@y-bn,2)
                p,q=np.where(left<right,r,p),np.where(left<right,q,t)
            x0=(p+q)/2
            aj,bj=mat(x0,j)
            err=aj@y-bj
            errors[n]=max(errors[n],np.max(err))
            nz=err>max(tol*2,1e-12)
            if nz.any():grid[n]=np.unique(np.r_[grid[n],x0[nz]])

        if max(errors)<=tol*2:
            break
    return best


def to_mono(aa):
    d = len(aa)-1
    coeff = [Q((-1)**j, (j+1)*(j+2)*(j+3)) * v for j,v in enumerate(aa)]
    p = [Q((-2)**i, factorial(i))*sum(comb(j+3,j-i)*coeff[j] for j in range(i,d+1)) for i in range(d+1)]
    if sum((j+2)*v for j,v in enumerate(aa))*2 != sum(factorial(j+4)*v for j,v in enumerate(p)):
        raise ValueError('origin')
    return p


def dump(y,tt):
    aa=[Q(int(round(v*2**50)),2**50) for v in y[:81]]
    p=to_mono(aa)
    data={'s':'2','p':list(map(str,p)),'shells':[]}
    for x,(_,terms) in zip(y[81:],tt):
        n=int(round(x*2**50))
        if n:
            row = (terms[0][0], terms[0][1], terms[2][1],
                   terms[3][0], terms[4][1], Q(n,2**50))
            data['shells'].append(list(map(str, row)))
    return data


if __name__ == "__main__":
    terms = batch()
    solution = dump(run(terms), terms)
    expected = Path(__file__).with_name('data.json')
    print("candidate shells:", len(terms))
    print("positive multipliers:", len(solution['shells']))
    print("matches data.json:", solution == json.loads(expected.read_text(encoding='utf8')))
