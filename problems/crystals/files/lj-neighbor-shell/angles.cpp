// Exhaustive angular test in R^3. Angles of different directions must be
// in [57,63] or [96,180] degrees. Assumes an 11-point counterexample
// with maximum close degree 4 or 5 (see the record for the degree bound).
// C++20, single thread, no floating point or external libraries.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <stdexcept>
#include <vector>

namespace {
using namespace std;
static_assert(sizeof(int) >= 4);
using I = int64_t;
using Bits = uint64_t;
using Small = uint32_t;
constexpr int d = 128;                 // integer ticks in a degree
constexpr int half = 180*d;
constexpr int full = 360*d;
constexpr I S = 1000000;
constexpr I S2 = S*S;
constexpr I slack = 12*S2;
constexpr int step = 3*d;
constexpr int L = full/step;
constexpr int bands = 1+(180-96)/3;
constexpr int N = L*bands;
constexpr int W = (N+63)/64;
constexpr int rays = 10;                // other than the north pole

void require(bool ok, const char* why) {
    if (!ok) throw runtime_error(why);
}

// All trig arguments are doubled tick counts, so midpoints are exact.
// The only numerical approximation used for exclusion is |table/S-cos|<1/S.
array<I, 2*full> table;
void prepare_cosines() {
    constexpr I Q = 1000000000;
    for (int i=0; i<2*full; ++i) {
        int j = min(i, 2*full-i);        // 0 through 180 degrees
        bool neg = j > half;
        if (neg) j = full-j;
        I x = 3141592654LL*j/full;       // angle in radians times Q
        I t = Q, a = Q;
        for (int k=1; k<=18; ++k) {
            t = (t*x)/(k*Q);
            if (!(k%2)) a += k%4 ? -t : t;
        }
        I c = (a+500)/1000;
        require(0 <= c && c <= S, "cosine table");
        table[i] = neg ? -c : c;
    }
}
I cs(int i) { return table[(i+4*full)%(2*full)]; }

struct Interval { int lo,hi; };
struct Box { Interval polar,az; };
struct Polar { I c,s; };
Polar polar(int a) { return {cs(a), cs(half-a)}; }
I dot(Polar a, Polar b, I az_cos) {
    return a.c*b.c*S + a.s*b.s*az_cos;
}

// Bit 1: close possible. Bit 2: far possible. False positives are safe.
int possible(Interval a, Interval b, I cmin, I cmax) {
    I mn = 2*S2*S, mx = -mn;
    for (int i : {a.lo,a.hi}) for (int j : {b.lo,b.hi}) {
        auto x = polar(2*i), y = polar(2*j);
        mn = min(mn, dot(x,y,cmin));
        mx = max(mx, dot(x,y,cmax));
    }
    I f = cs(a.hi-a.lo)*cs(b.hi-b.lo);
    bool close = mx >= cs(2*63*d)*f-slack && mn <= cs(2*57*d)*S2+slack;
    bool far = mn <= cs(2*96*d)*f+slack;
    return int(close)+2*int(far);
}

// Azimuth difference lies between -360 and +360 degrees.
int relation_of(Box a, Box b) {
    int u = a.az.lo-b.az.hi, v = a.az.hi-b.az.lo;
    I x = cs(2*u), y = cs(2*v);
    I lo = min(x,y), hi = max(x,y);
    if ((u<=0 && v>=0) || u<=-full || v>=full) hi = S;
    if ((u<=-half && v>=-half) || (u<=half && v>=half)) lo = -S;
    return possible(a.polar,b.polar,lo,hi);
}

struct Set {
    array<Bits,W> v{};
    void put(int i) { v[i/64] |= Bits(1)<<(i%64); }
    void del(int i) { v[i/64] &= ~(Bits(1)<<(i%64)); }
    bool has(int i) const { return v[i/64] & (Bits(1)<<(i%64)); }
    void remove(const Set& b, int start) {
        for (int i=start; i<W; ++i) v[i] &= ~b.v[i];
    }
    Set intersect(const Set& b) const {
        Set r;
        for (int i=0; i<W; ++i) r.v[i] = v[i] & b.v[i];
        return r;
    }
    int first(int w=0) const {
        while (w<W && !v[w]) ++w;
        return w==W ? -1 : 64*w+countr_zero(v[w]);
    }
};

array<Set,N> links, close_links;
Set anchored;
array<Interval,bands> ring;
array<int,rays> cells;                 // cell 0 is fixed at azimuth zero

void grid() {
    ring[0] = {57*d,63*d};
    for (int i=1; i<bands; ++i) ring[i] = {96*d+(i-1)*step,96*d+i*step};
    for (int i=0; i<bands; ++i) for (int j=0; j<bands; ++j) {
        for (int h=0; h<L; ++h) {
            Box a{ring[i],{-step/2,step/2}};
            Box b{ring[j],{h*step-step/2,h*step+step/2}};
            int t = relation_of(a,b);
            require(t != 3, "ambiguous classification");
            require(!t || i!=j || h!=0, "two directions in one cell");
            if (i==0 && relation_of({ring[0],{0,0}},b)) anchored.put(j*L+h);
            if (!t) continue;
            for (int k=0; k<L; ++k) {
                int x=i*L+k, y=j*L+(k+h)%L;
                links[x].put(y);
                if (t==1) close_links[x].put(y);
            }
        }
    }
    for (int i=0; i<N; ++i) for (int j=0; j<i; ++j) {
        require(links[i].has(j)==links[j].has(i), "asymmetry");
        require(close_links[i].has(j)==close_links[j].has(i), "asymmetry");
    }
}

// Split close bands into 8 polar rows and far bands into 4.
// Four azimuth columns per cell except for the fixed first ray.
using Domain = array<Small,rays>;
using Rule = array<Small,32>;
array<vector<Box>,bands+1> pieces;
vector<Rule> rules;
int type(int cell) { return cell==0 ? 0 : cell/L+1; }
int key(int i, int j, int delta) { return (i*(bands+1)+j)*L+delta; }

void refine_grid() {
    for (int i=0; i<=bands; ++i) {
        Interval t=ring[max(0,i-1)];
        int n = i<=1 ? 8 : 4, np = i ? 4 : 1;
        int h=(t.hi-t.lo)/n;
        require(n*h == t.hi-t.lo && step%4==0 && n*np<=32, "tile sizes");
        for (int j=0; j<n; ++j) for (int k=0; k<np; ++k) {
            Interval az = i ? Interval{k*step/4-step/2,(k+1)*step/4-step/2}
                            : Interval{0,0};
            pieces[i].push_back({{t.lo+j*h,t.lo+(j+1)*h},az});
        }
    }
    rules.resize((bands+1)*(bands+1)*L);
    for (int i=0; i<=bands; ++i) for (int j=0; j<=bands; ++j) {
        for (int h=0; h<L; ++h) {
            auto &rule=rules[key(i,j,h)];
            for (size_t a=0; a<pieces[i].size(); ++a) {
                for (size_t b=0; b<pieces[j].size(); ++b) {
                    Box p=pieces[j][b];
                    p.az.lo+=h*step; p.az.hi+=h*step;
                    if (relation_of(pieces[i][a],p)) rule[a] |= Small(1)<<b;
                }
            }
        }
    }
}

int degree;                            // maximum close degree in hypothesized code
uint64_t chains, calls, candidates, subboxes;
int deepest;
bool near(int i, int j) {
    if (i==-1 || j==-1) return (i==-1 ? j : i) < degree && i!=j;
    return close_links[cells[i]].has(cells[j]);
}

// A close neighborhood has size <=5. Four selected neighbors have two
// or three close edges; five form a cycle. Vertex -1 denotes the pole.
bool degree_test(int i) {
    for (int v=0; v<=i; ++v) {
        if (v!=i && !near(i,v)) continue;
        int count=0;
        array<int,5> a{};
        for (int j=-1; j<=i; ++j) if (near(v,j)) {
            if (count==degree) return false;
            a[count++]=j;
        }
        if (count<4) continue;
        int total=0;
        for (int j=0; j<count; ++j) {
            int q=0;
            for (int k=0; k<count; ++k) q+=near(a[j],a[k]);
            if (q>2 || (count==5 && q<2)) return false;
            total+=q;
        }
        if (count==4 && (total<4 || total>6)) return false;
    }
    return true;
}

// Enforce pairwise support among the remaining subcells. A removed tile
// lacks a compatible partner in some other direction's entire domain.
bool append(Domain& z, int i) {
    if (!degree_test(i)) return false;
    z[i] = Small((Bits(1)<<pieces[type(cells[i])].size())-1);
    unsigned todo=(2u<<i)-1;
    while (todo) {
        int a=countr_zero(todo);
        todo &= todo-1;
        for (int j=0; j<=i; ++j) if (a!=j) {
            int h=(cells[j]%L-cells[a]%L+L)%L;
            auto &rule=rules[key(type(cells[a]),type(cells[j]),h)];
            Small m=0;
            for (Small b=z[a]; b; b &= b-1) {
                m |= rule[countr_zero(b)];
                if ((m & z[j])==z[j]) break;
            }
            m &= z[j];
            if (!m) return false;
            if (m!=z[j]) {
                todo |= 1u<<j;
                z[j]=m;
            }
        }
    }
    return true;
}

using State = array<Box,rays>;

// Split heuristic only. No region can be discarded on the score alone.
Interval* choose(State& p) {
    I best=-1;
    Interval* which=nullptr;
    for (int i=0; i<rays; ++i) for (int j=0; j<i; ++j) {
        auto mid=[](Interval t){return t.lo+t.hi;};
        auto a=polar(mid(p[i].polar)), b=polar(mid(p[j].polar));
        int h=mid(p[i].az)-mid(p[j].az);
        I x=cs(h), y=cs(half-h), z=dot(a,b,x)/S2;
        I err=max(z-cs(2*57*d), min(cs(2*63*d)-z, z-cs(2*96*d)));
        auto rank=[&](Interval& t,I slope) {
            if (t.hi-t.lo<2) return;
            I score=(max<I>(0,err)+1)*(t.hi-t.lo)*(abs(slope)/S2+1000);
            if (score>best) {best=score; which=&t;}
        };
        rank(p[i].polar, a.c*b.s*x-a.s*b.c*S);
        rank(p[j].polar, b.c*a.s*x-b.s*a.c*S);
        rank(p[i].az,a.s*b.s*y);
        rank(p[j].az,a.s*b.s*y);
    }
    return which;
}

void exclude(State p, int level) {
    ++subboxes;
    deepest=max(deepest,level);
    bool change=true;
    while (change) {
        change=false;
        for (int i=0; i<rays; ++i) for (int j=0; j<i; ++j) {
            if (!relation_of(p[i],p[j])) return;
            for (auto t : {&p[i].polar,&p[i].az,&p[j].polar,&p[j].az}) {
                int a=t->lo, b=t->hi;
                if (b-a<2) continue;
                int m=(a+b)/2;
                t->hi=m;
                if (!relation_of(p[i],p[j])) {
                    *t={m,b}; change=true;
                } else {
                    *t={m,b};
                    if (!relation_of(p[i],p[j])) {t->hi=m; change=true;}
                    t->lo=a;
                }
            }
        }
    }
    Interval* t=choose(p);
    require(t && level<96, "unresolved box");
    int h=t->hi;
    t->hi=(t->lo+h)/2;
    exclude(p,level+1);
    *t={t->hi,h};
    exclude(p,level+1);
}

void check_candidate(Domain z) {
    ++candidates;
    State p{};
    for (int i=0; i<rays; ++i) {
        Box u{{half,0},{full,-full}};
        for (Small b=z[i]; b; b &= b-1) {
            const auto &v=pieces[type(cells[i])][countr_zero(b)];
            u.polar.lo=min(u.polar.lo,v.polar.lo);
            u.polar.hi=max(u.polar.hi,v.polar.hi);
            u.az.lo=min(u.az.lo,v.az.lo);
            u.az.hi=max(u.az.hi,v.az.hi);
        }
        int k=step*(cells[i]%L);
        u.az.lo+=k; u.az.hi+=k;
        p[i]=u;
    }
    exclude(p,0);
}

// Candidates must form a clique. Any clique of size need must use a
// vertex outside the union of the first need-1 independent sets.
void far_search(Set p, int i, Domain z) {
    ++calls;
    int need=rays-i;
    Set rest=p;
    if (need>2) {
        for (int j=0; j<need-1; ++j) {
            if (rest.first()<0) return;
            Set pool=rest;
            for (int v=pool.first(); v>=0; v=pool.first(v/64)) {
                pool.del(v);
                rest.del(v);
                pool.remove(links[v],v/64);
            }
        }
    }
    for (int v=rest.first(); v>=0; v=rest.first(v/64)) {
        rest.del(v);
        p.del(v);
        cells[i]=v;
        Domain trial=z;
        if (need==1) {
            if (append(trial,i)) check_candidate(trial);
        } else {
            Set child=p.intersect(links[v]);
            if (child.first()>=0 && append(trial,i)) far_search(child,i+1,trial);
        }
    }
}

void close_search(const Set& p,int i) {
    if (i==degree && i>=4) {
        // Start just after a largest gap. Reflect to order the two
        // gaps flanking that gap. Each measured gap can err by one step.
        if (cells[1] > cells[i-1]-cells[i-2]+2) return;
        int last_gap=L-cells[i-1];
        for (int j=1; j<i; ++j)
            if (cells[j]-cells[j-1] > last_gap+2) return;
        ++chains;
        Domain z{};
        for (int j=0; j<i; ++j) if (!append(z,j)) return;
        Set far=p;
        for (int j=0; j<L; ++j) far.del(j);
        far_search(far,i,z);
        return;
    }
    for (int v=cells[i-1]+1; v<L; ++v) if (p.has(v)) {
        cells[i]=v;
        close_search(p.intersect(links[v]),i+1);
    }
}

// North pole, regular pentagon at polar angle 60, south pole.
// Require each actual direction to retain a tile containing it.
void controls() {
    degree=5;
    Domain z{};
    for (int i=0; i<6; ++i) {
        int c = i<5 ? 24*i : (bands-1)*L;
        cells[i]=c;
        require(i==0 || anchored.has(c), "control from anchor");
        for (int j=0; j<i; ++j) {
            require(links[c].has(cells[j]), "control coarse cell");
            require(near(i,j)==(i<5 && (i-j==1 || i-j==4)), "pentagon edges");
        }
        require(append(z,i), "control tile pruning");
    }
    for (int i=0; i<6; ++i) {
        bool covered=false;
        int theta=(i<5 ? 60 : 180)*d;
        for (Small b=z[i]; b; b &= b-1) {
            Box p=pieces[type(cells[i])][countr_zero(b)];
            covered |= p.polar.lo<=theta && theta<=p.polar.hi &&
                       p.az.lo<=0 && 0<=p.az.hi;
        }
        require(covered, "lost control direction");
    }
    cout << "axis and seven-direction controls passed" << endl;
}
} // namespace

int main() {
    prepare_cosines();
    grid();
    require(anchored.has(24) && anchored.has(60) && !anchored.has(30), "axis controls");
    refine_grid();
    controls();
    for (int degree_case : {4,5}) {
        degree=degree_case;
        chains=calls=candidates=subboxes=deepest=0;
        cells[0]=0;
        close_search(anchored,1);
        require(chains>0 && calls>0, "empty search");
        cout << "excluded d=" << degree << " chains=" << chains << " calls=" << calls
             << " candidates=" << candidates << " boxes=" << subboxes
             << " depth=" << deepest << endl;
    }
}
