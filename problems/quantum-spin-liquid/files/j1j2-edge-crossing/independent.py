"""Independent numerical controls. No symmetry reduction and no imports from square.py."""
import os
for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"

from itertools import product
import numpy as np
from scipy.sparse.linalg import LinearOperator, eigsh

def plaquette():
    """Open 2 by 2 via Pauli tensor products; include a doubled-edge control."""
    pauli = np.array([[[0,1],[1,0]], [[0,-1j],[1j,0]], [[1,0],[0,-1]]])
    def pair(i,j):
        value = 0
        for op in pauli:
            p = np.ones((1,1))
            for k in range(4):
                p = np.kron(p, op/2 if k in (i,j) else np.eye(2))
            value += p
        return value
    h0 = pair(0,1)+pair(0,2)+pair(1,3)+pair(2,3)
    h2 = pair(0,3)+pair(1,2)
    for g in (0., .50, .55, 1.):
        h = h0 + g*h2
        reference = []
        for a,b in product((0,1), repeat=2):
            for s in range(abs(a-b),a+b+1):
                q = a*(a+1) + b*(b+1)
                reference.extend([(s*(s+1)+(g-1)*q-3*g)/2]*(2*s+1))
        spec = np.linalg.eigvalsh(h)
        err = max(abs(spec-np.sort(reference)))
        print("2x2",g,"max spectral error",err)
        np.testing.assert_allclose(spec, np.sort(reference), atol=1e-12, rtol=0)
    doubled = h0 + pair(0,1)
    for h,expected in [(h0, (12,-2)),(doubled, (21,-1.25-np.sqrt(7)/2))]:
        got = (np.trace(h@h).real, np.linalg.eigvalsh(h)[0])
        print("trace H^2, lowest",*got)
        np.testing.assert_allclose(got, expected, atol=1e-12, rtol=0)

N, DIM = 16, 2**16
SHAPE = (2,)*N
ORD = np.arange(N)

def build(g,a,b):
    """Generate oriented steps. A double wrap gets a single factor b."""
    h = []
    for x,y in product(range(4),repeat=2):
        for dx,dy in [(1,0),(0,1),(1,1),(1,-1)]:
            u,v = x+dx,y+dy
            diag = dx*dy != 0
            w = g if diag else 1.
            if not (0 <= u < 4 and 0 <= v < 4):
                w *= b if diag else a
            if w:
                h.append((x+4*y,u%4+4*(v%4),w))
    unique = {tuple(sorted((i,j))) for i,j,w in h}
    if len(unique) != len(h) or len(h) != 24+18*(g!=0)+8*(a!=0)+14*(b*g!=0):
        raise ArithmeticError("bond count")
    return h

def apply(v, h):
    """S_i . S_j = swap(i,j)/2 - I/4."""
    u = v.reshape(SHAPE)
    z = np.zeros_like(u)
    for i,j,w in h:
        z += w*u.swapaxes(i,j)
    return .5*z.ravel() - (.25*sum(w for i,j,w in h))*u.ravel()

def spin(v, signs):
    u = v.reshape(SHAPE)
    sx, iy, sz = np.zeros((3,)+SHAPE)
    for k,s in enumerate(signs):
        z = np.array([.5,-.5]).reshape((1,)*k+(2,)+(1,)*(15-k))
        t = np.flip(u, axis=k)
        sx += (s/2)*t
        iy += s*z*t
        sz += s*z*u
    return sum(t.ravel()@t.ravel() for t in (sx,iy,sz))

def ladder(v, target):
    """Total S+ (target=0) or S- (target=1), in a second spin check."""
    t = v.reshape(SHAPE)
    out = np.zeros_like(t)
    for i in range(N):
        np.moveaxis(out,i,0)[target] += np.moveaxis(t,i,0)[1-target]
    return out.ravel()

def observables(v):
    m2 = spin(v,(-1)**(ORD%4+ORD//4))/256
    values = [m2]
    for step, pos, start in [(1, ORD%4,4),(4,ORD//4,1)]:
        d = apply(v,[(k,k+step,(-1)**int(pos[k])/12) for k in ORD if pos[k]<3])
        pair = [apply(v,[(i,i+step,1.)]) for i in (start,start+2*step)]
        left,right = pair
        values += [v@d,d@d,d@d-(v@d)**2,v@left,left@right,
                   left@right-(v@left)*(v@right)]
    np.testing.assert_allclose(values[1:7], values[7:], atol=2e-11, rtol=0)
    return values[:7]

def run():
    plaquette()
    for g,a,b in [(.5,0.,0.),(.55,0.,0.),(.5,.1,.1)]:
        h = build(g,a,b)
        field = np.array([8-i.bit_count() for i in range(DIM)], dtype=float)
        repeat = []
        # Diagnostic: a Krylov run can miss a member of an exactly degenerate
        # triplet, even with tiny residuals. This depends on solver and platform.
        # Two small auxiliary fields resolve it. Use only zero-field observables.
        for seed,ncv,k,eps in [(2718,24,6,0.),(2718,24,6,.0003),(3141,36,8,.001)]:
            op = LinearOperator((DIM,DIM), dtype=float,
                    matvec=lambda v:apply(v,h)-eps*field*v)
            v0 = np.random.default_rng(seed).normal(size=DIM)
            _,v = eigsh(op,k=k,ncv=ncv,tol=0.,which="SA",v0=v0)
            levels = []
            for i in range(v.shape[1]):
                u = v[:,i]
                w = apply(u,h)
                e = u@w
                s2 = spin(u,np.ones(N))
                levels.append((e,s2,np.linalg.norm(w-e*u),i))
            levels.sort()
            gs = v[:,levels[0][3]]
            excited = sorted(levels[1:5],key=lambda z:round(z[1]))
            if not eps:
                print("zero-field diagnostic",g,a,b,"returned <S^2>",
                      [round(float(s[1]),6) for s in levels],"max residual",
                      max(s[2] for s in levels),flush=True)
                print("energies",*(f"{s[0]:.12f}" for s in levels))
                continue
            np.testing.assert_allclose([levels[0][1]]+[s[1] for s in excited],
                                        [0,0,2,2,2],atol=1e-10,rtol=0)
            np.testing.assert_allclose(v.T@v,np.eye(k),atol=1e-11,rtol=0)
            triplet = v[:,[s[3] for s in excited[1:]]]
            mt = field[:,None]*triplet
            mz = np.linalg.eigvalsh(triplet.T @ mt)
            np.testing.assert_allclose(mz,[-1,0,1],atol=1e-10,rtol=0)
            # Check closure under all three generators, and the S^2 residual
            # on each state, before averaging the three zero-field energies.
            for actions in [mt]+[np.column_stack([ladder(u,j) for u in triplet.T])
                                 for j in (0,1)]:
                if np.linalg.norm(actions-triplet@(triplet.T@actions)) > 1e-8:
                    raise ArithmeticError("triplet not closed")
            for e,s2,_,i in levels[:5]:
                u = v[:,i]
                z = ladder(ladder(u,0),1) + (field*(field+1)-round(s2))*u
                if np.linalg.norm(z) > 1e-8:
                    raise ArithmeticError("total spin residual")
            if not levels[4][0] < -6.73 < levels[5][0]:
                raise ArithmeticError("unexpected level count")
            if excited[-1][0] - excited[1][0] > 1e-10:
                raise ArithmeticError("split zero-field triplet")
            es = excited[0][0]
            et = sum(s[0] for s in excited[1:])/3
            result = [levels[0][0]/16,es,et,es-et] + observables(gs)
            repeat.append(result)
            res = max(s[2] for s in levels[:5])
            if res > 1e-10:
                raise ArithmeticError("large residual")
            print("g, a, b, seed, field, max |Hv-Ev|",g,a,b,seed,eps,res,flush=True)
            print("E/site, Es, Et, F, m2, D, D2, var, B, raw, connected")
            print(*(f"{z:.12f}" for z in result),flush=True)
        np.testing.assert_allclose(*repeat,atol=1e-10,rtol=0)
        print("max repeat difference",max(abs(np.subtract(*repeat))))
    print("PASS")

if __name__ == "__main__":
    run()
