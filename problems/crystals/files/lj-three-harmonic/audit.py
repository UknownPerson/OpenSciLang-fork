"""Exact checks of the shell obstruction, the old finite LP upper bound,
and positive/negative controls. Uses only this submission's own verify.py.
"""
import json
import runpy
import sys
from fractions import Fraction as R
from pathlib import Path

HERE=Path(__file__).resolve().parent
lib=runpy.run_path(str(HERE/'verify.py'))
require,prove,legendre,horner,scale,add,check,read=[
    lib[k] for k in ('require','prove','legendre','horner','scale','add','check','read')]
alpha=lib['ALPHA']
bands=[(R(l,1000),R(h,1000)) for l,h in ((970,980),(1550,1598),(1860,1915))]
a,b=bands[0]
coeff=list(map(R,['1','.45','0','.8','.15','0','0','0','5','2.4']))
B=sum(coeff)
F=legendre(coeff)
def floor_text(x,digits=9):
    z=(x*10**digits)//1
    return '%d.%0*d'%(z//10**digits,digits,z%10**digits)

def support(name,atoms):
    # Distances squared and ordered non-self mass per centre, in base units.
    obs=R(0)
    counts=[0]*3
    for y,w in atoms:
        require(y>0 and w>=0,'atom weights')
        if y>4*b*b:
            continue
        which=[i for i,(l,h) in enumerate(bands) if l*l<=y<=h*h]
        require(len(which)==1,'uncovered atom')
        counts[which[0]]+=1
        if which[0]==0:
            obs+=w
    require(obs>B,'did not separate')
    print(name,'band counts',counts,'mass >=',floor_text(obs),
          'required outside mass >=',floor_text((obs-B)/(alpha*B)))
    return obs

def cubic_test(atoms):
    # Distances squared. Target x_0 is the unique shortest radial row.
    atoms=sorted(atoms)
    y0,m=atoms[0]
    require(atoms[1][0]>y0>0,'unique first shell')
    p=legendre([R(249),R(726),R(1312),R(1024)])
    rhs=lib['mul'](lib['mul']([-1,2],[11,32]),[37,40])
    require(p==rhs and horner(p,1)==3311,'cubic expansion')
    angles=[1-y/(2*y0) for y,w in atoms if y<=4*y0]
    require(len(angles)==5 and angles[0]==R(1,2),'triangle support')
    require(all(-1<=v<=R(-37,40) or R(-11,32)<=v<=R(1,2) for v in angles),'support')
    require(all(horner(p,t)<=0 for t in angles),'cubic sign')
    require(249*m>3311,'cubic failed to separate')
    # Relaxation with moments only at the first shell. For every m >= 1
    # the off-diagonal mass m(m-1) can use the probability law below
    # through angular degree two. This is not a global triple measure.
    low=angles[-1]
    for poly in ([0,1],[R(-1,2),0,R(3,2)]):
        require(3*horner(poly,R(1,2))+horner(poly,low)>0,'degree-two law')
    print('single-shell degrees 1,2 admit the test law, degree 3 forces mass <= 3311/249')

def fixed_upper(data):
    # Enclose each component sum by adding downward-rounded terms with
    # an explicit one-unit allowance for every term.
    require(data['d']==80 and R(data['s'])==2,'degree or scale')
    grid=10**75
    rows=data['dual']
    require(len(rows)==81,'dual rows')
    e=[(j+2)*grid for j in range(81)]
    M=0
    atoms=[]
    for ty,point,weight in rows:
        u,w=R(point),R(weight)
        require(w>=0,'negative multiplier')
        if ty=='k':
            require(u>=0,'frequency')
            # Row -6 B_j. Derivation by the associated Laguerre recurrence.
            row=[R(-1),1-u/2]
            for i in range(1,80):
                row.append(((2*u-2*i-4)*row[-1]-i*row[-2])/(i+4))
        else:
            require(ty=='x' and -1<u<1,'spatial node')
            row=[2*u,4*u*u-1]
            for i in range(1,80):
                row.append(2*u*row[-1]-row[-2])
            t=(1+u)/2
            y=4*(1-t)/t
            atoms.append((y,w/t**3))
            M+=w*(y**-6-2*y**-3)/(2*t**3)
        for j,v in enumerate(row):
            e[j]+=(w*v*grid)//1
    delta=2*83**6*R(sum(max(abs(z),abs(z+len(rows))) for z in e),grid)
    require(any(z>0 or z+len(rows)<0 for z in e),'expected nonzero dual residual')
    require(len(atoms)==41 and M<0 and delta<R(1,10**40),'large dual residual')
    U=M/(1+delta)
    require(U<=R('-9.131675566769957437089'),'old upper endpoint')
    print('fixed LP: 40 spectral and 41 spatial rows, delta < 1e-40, upper <= -'+floor_text(-U,21))
    cubic_test(atoms)
    require(support('fixed LP',atoms)>R('13.40177'),'fixed shell mass')
    return U

def rescaled(data):
    shells=[(R(r),R(w)) for r,w in data['shells']]
    radius,tau=R(data['R']),R(data['tau'])
    require(radius==5 and radius>2*b and tau>0 and len(shells)==48,'tail')
    require(all(0<r<=radius and w>=0 for r,w in shells),'R5 data')
    def moment(n):
        return sum(w*r**(-n) for r,w in shells)+tau*radius**(3-n)/(n-3)
    c6=moment(12)/moment(6)
    require(R('1.00258')**6<c6<R('1.00259')**6,'rescale')
    # All three bands are in units of c. No irrational comparison required.
    for name,mult in [('R5',R(1)),('R5 rescaled',R('1.00326016176'))]:
        mass=support(name,[(r*r,w*mult) for r,w in shells])
        require(mass>R('12.82426'),'R5 mass')

def controls():
    require(B==R('9.8') and horner(F,1)==B,'P at 1')
    for l,h in bands:
        require(l*l+a*a>b*b,'monotonicity')
        lo=max(-1,1-h*h/(2*a*a))
        hi=1-l*l/(2*b*b)
        prove(add(scale(F,-1),[-R(1,250)]),lo,hi,'three distance bands')
    print('three angle intervals: F <= -1/250, F(1) = 49/5')
    # A regular tetrahedron of side 39/40 has three neighbours per vertex.
    tt=horner(F,R(1,2))
    require(3*B+6*tt>=9 and 6*tt<9 and 3<B,'tetrahedron')
    # Two collinear packets. All cross edges in the first band. Short
    # intrapacket edges show why the off-band term cannot be discarded.
    pts=[R(k,5000)+shift for shift in (0,R(39,40)) for k in range(13)]
    n=bad=0
    for x in pts:
        for y in pts:
            z=abs(x-y)
            if z==0:
                continue
            n+=a<=z<=b
            bad+=z<=2*b and not any(l<=z<=h for l,h in bands)
    require(n==13*26 and bad==12*26 and n>26*B and n-alpha*B*bad<=26*B,'packets')
    require(horner(F,0)>0,'right angle should not be allowed')
    # An algebraic counterexample to the pointwise step with alpha=1.
    n,d=20,14
    require(n-d>B/2 and (n-B)**2+(B-n)*d<0,'alpha=1')
    print('tetrahedron passed, omission of diagonal and deletion of penalty rejected')
    print('two packets: 13 neighbours, 12 short edges per point. The alpha=1 local step fails')
    # Dyadic subdivision and compactification tests.
    for end in (R(2),None):
        prove([1,-2,1],R(0),end,'square')
        try:
            prove([R(99,100),-2,1],R(0),end,'negative near 1')
        except ValueError:
            continue
        raise ValueError('missed negative polynomial')

def aggregate_example():
    # Two types of centres, with multiplicities. Every triangle is Euclidean,
    # but the full example does not embed in dimension three.
    g=R(39,40)
    s=400
    width=R(s-1,100000)
    require(0<width<a<g-width<g+width<b and 4>2*b,'packet separations')
    require(legendre([0,0,0,1])==[0,-R(3,2),0,R(5,2)],'P3')
    original=19+19*18*horner(legendre([0,0,0,1]),R(1,2))
    require(original==R(-1045,8),'simplex subset')
    groups=[(19000*20,19,0,-1),(2*s,s,s-1,1)]
    N=A=J=second=angle=relaxed=0
    for count,n,j,bound in groups:
        N+=count
        A+=count*n
        J+=count*j
        second+=count*n*n
        angle+=count*(n+bound*n*(n-1))
        relaxed+=count*n*(B+B*j-n)
    require(N*second-A*A>0 and angle==5260000 and relaxed==1059976000,'averages')
    gap=A-B*(N+alpha*J)
    require((N,A,J,gap)==(380800,7540000,319200,R(115432,5)),'countermodel')
    print('aggregate N A J',N,A,J,'all-order floor',angle,'slack',relaxed)
    print('excess over (4), summed',gap,'P3 per remaining centre',original)

def rejected(rows):
    require(len(rows)==2,'rejected inputs')
    for data in rows:
        k=R(data['k'])
        f=sum(R(coef)*k**i for i,coef in enumerate(data['p']))
        left=f*10**16//1
        require(left+1<0,'expected between-grid failure')
        print('rejected at',k,'p times 1e16 in',left,left+1)

if __name__=='__main__':
    data=json.loads((HERE/'inputs.json').read_text(encoding='utf8'))
    if len(sys.argv)>1:
        root=Path(sys.argv[1])
        for key,path in [('upper',root/'lj-fixed-80'/'upper.json'),
                         ('r5',root/'crystal-two-point-limit'/'dual-R5.json')]:
            require(data[key]==json.loads(path.read_text(encoding='utf8')),'source mismatch')
        print('Both reference JSON objects match their repository sources')
    controls()
    aggregate_example()
    rejected(data['rejected'])
    upper=fixed_upper(data['upper'])
    rescaled(data['r5'])
    l,r,p,q=read(HERE/'certificate.json')
    cost=check(l,r,p,q)
    require(-cost-upper>=R('0.003600927096216550'),'comparison')
    print('same-family improvement >=',floor_text(-cost-upper,18))
    for label,pp,qq in [('p reduced',scale(p,R(999,1000)),q),
                        ('negative p(0)',[-abs(p[0])]+p[1:],q),
                        ('bad angular coefficient',p,q[:6]+[R(-1,10**8)]+q[7:])]:
        try:
            check(l,r,pp,qq)
        except ValueError as err:
            print('control rejected:',label,str(err))
        else:
            raise ValueError('control accepted: '+label)
