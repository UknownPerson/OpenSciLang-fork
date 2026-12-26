// No ten unit vectors in R^3 with pair dots in [.469,.530] U [-1,-.104].
// Single-threaded, C++20. No data files, solver or floating-point arithmetic.
// The proof of the minimum possible maximum degree is in the accompanying text.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
using namespace std;

using Z = int64_t;
// A, B and C are OUTER bounds on the POLAR ANGLES alone (millidegrees).
// All other pairs use the exact rational DOT bounds below, never A, B or C.
constexpr int D=1000, H=180*D, T=2*H, A=57994, B=62031, C=95969;
constexpr Z nearLo=469000, nearHi=530000, farHi=-104000; // scaled by S
constexpr int N=9; // nine directions other than the pole
constexpr Z S=1000000, S2=S*S, error=12*S2;
static_assert(sizeof(int)>=4);
void check(bool x){ if(!x)throw runtime_error("failed check or unresolved box"); }
Z cosine[T+1]; // arguments in half-millidegrees
void init(){
    constexpr Z Q=1000000000;
    for(int i=0;i<=H;i++){
        Z x=3141592654LL*i/T, t=Q, sum=Q;
        for(int k=1;k<=18;k++){
            t=t*x/(Q*k);
            if(k%2==0)sum+=k%4?-t:t;
        }
        Z v=(sum+500)/1000;
        check(v>=0 && v<=S);
        cosine[i]=v; cosine[T-i]=-v;
    }
    check(cosine[H]==0 && cosine[2*A]-1>nearHi && cosine[2*B]+1<nearLo
          && cosine[2*C]-1>farHi);
}
Z prod(int x,int y,int z){
    return cosine[2*x]*cosine[2*y]*S
         + cosine[abs(H-2*x)]*cosine[abs(H-2*y)]*cosine[2*z];
}
struct Band{int l,h; int width()const{return h-l;}};
struct Limits{int l,h,f;};
map<array<int,4>,Limits> cache;
Limits limits(Band p,Band q){
    if(p.l>q.l)swap(p,q);
    array<int,4> key{p.l,p.h,q.l,q.h};
    auto it=cache.find(key);
    if(it!=cache.end())return it->second;
    // Endpoints of two chords. Only a strictly certified cut discards an angle.
    Z factor=cosine[p.width()]*cosine[q.width()];
    auto cut=[&](Z rhs,bool lower){
        int lo=-1,hi=H+1;
        while(hi-lo>1){
            int z=(lo+hi)/2;
            bool reject=true;
            for(int x:{p.l,p.h})for(int y:{q.l,q.h}){
                Z w=prod(x,y,z);
                if(lower?w<=rhs+error:w>=rhs-error)reject=false;
            }
            if(reject==lower)lo=z;else hi=z;
        }
        if(lower)return lo==H?H+1:max(0,lo);
        return hi==0?-1:min(hi,H);
    };
    return cache[key]={cut(nearHi*S2,true),cut(nearLo*factor,false),
                       cut(farHi*factor,true)};
}
struct Arc {int l,h;bool near;};
struct Arcs {
    Arc v[6]; int n=0;
    void add(int l,int h,bool near){if(l<=h)v[n++]={l,h,near};}
    Arcs(Band x,Band y,bool nonnegative){
        auto [l,h,f]=limits(x,y);
        for(int r:{0,-T}){
            add(r+l,r+h,true); add(r+T-h,r+T-l,true); add(r+f,r+T-f,false);
            if(nonnegative)break;
        }
    }
};
struct Zone {
    Band p[N]{};
    int u[N][N]{}; // phi[j]-phi[i] <= u[i][j]
    unsigned g[N+1]{}; // pole N
    bool edge(int i,int j)const{return g[i]&(1u<<j);}
    void toggle(int i,int j){g[i]^=1u<<j;g[j]^=1u<<i;}
    // Reject negative cycles. All entries initially in [-T,T]. Check each sum.
    bool close(int n){
        for(int k=0;k<n;k++)for(int i=0;i<n;i++)for(int j=0;j<n;j++){
            int v=u[i][k]+u[k][j];
            if(v<u[i][j]){
                if(v< -T || v< -u[j][i])return false;
                u[i][j]=v;
            }
        }
        return true;
    }
};
int d,step;
bool extra;
uint64_t nodes,complete,boxes;
int deepest;
// Independently verified feasible codes: (polar,azimuth) in quarter-degrees.
// The first d directions are the neighbors of the pole in their cyclic order.
// The others are sorted by polar angle. The pole is implicit.
struct Point {int x,y;};
constexpr Point control[3][8]={
    {{242,0},{242,476},{242,964},{450,1308},{450,132},{476,1036},{476,404},{582,720}},
    {{246,0},{234,290},{246,580},{234,854},{434,142},{448,726},{462,1316},{598,1010}},
    {{233,0},{233,279},{247,570},{233,860},{247,1150},{434,1316},{434,403},{441,140}}
};
bool test,found;
Point sample(int i){
    check(3<=d && d<=5 && i>=0 && i<8);
    Point v=control[d-3][i];
    return {v.x*(D/4),v.y*(D/4)};
}
bool actual_edge(int i,int j){
    auto [x,u]=sample(i);auto [y,v]=sample(j);
    int z=abs(u-v); Z w=prod(x,y,min(z,T-z));
    if(w>nearLo*S2+error && w<nearHi*S2-error)return true;
    check(w<farHi*S2-error);return false;
}
bool contains(const Zone& s,int n){
    for(int i=0;i<n;i++){
        auto [x,u]=sample(i);
        check(x<=H && (i<d ? (cosine[2*x]-1>nearLo && cosine[2*x]+1<nearHi)
                            : cosine[2*x]+1<farHi));
        if(x<s.p[i].l || x>s.p[i].h || s.edge(i,N)!=(x<=B))return false;
        for(int j=0;j<n;j++)if(i!=j){
            if(sample(j).y-u>s.u[i][j] || actual_edge(i,j)!=s.edge(i,j))return false;
        }
    }
    return true;
}
// Optional. Every four neighbors induce three edges, every five induce five.
bool local(const Zone& s,int m){
    for(int i=0;i<m;i++){
        int k=popcount(s.g[i]);
        if(k<4)continue;
        int sum=0;
        for(int j=0;j<=N;j++)if(s.edge(i,j))sum+=popcount(s.g[i]&s.g[j]);
        if(sum!=(k==4?6:10))return false;
    }
    return true;
}
void bisect(Zone s,int n,int level){
    boxes++; deepest=max(deepest,level);
    for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){
        Arcs aa(s.p[i],s.p[j],i==0 || j<d);
        int lo=T+1,hi=-T-1;
        for(int k=0;k<aa.n;k++){
            auto r=aa.v[k];
            if(r.near!=s.edge(i,j) || r.l>s.u[i][j] || r.h< -s.u[j][i])continue;
            lo=min(lo,r.l);hi=max(hi,r.h);
        }
        if(lo>hi)return;
        s.u[i][j]=min(s.u[i][j],hi);s.u[j][i]=min(s.u[j][i],-lo);
    }
    if(!s.close(n))return;
    if(test && !contains(s,n))return;
    int ix=-1,w=1;
    for(int i=0;i<n;i++)if(s.p[i].width()>w){ix=i;w=s.p[i].width();}
    if(ix<0){check(test);found=true;return;}
    int l=s.p[ix].l,h=s.p[ix].h,mid=(l+h)/2;
    if(!test || sample(ix).x<=mid){s.p[ix]={l,mid};bisect(s,n,level+1);}
    if(!test || sample(ix).x>mid){s.p[ix]={mid,h};bisect(s,n,level+1);}
}
void search(Zone s,int m);
void assign_arcs(Zone &s,int m,int i){
    if(i==m){search(s,m+1);return;}
    Arcs options(s.p[i],s.p[m],i==0);
    for(int k=0;k<options.n;k++){
        auto [l,h,near]=options.v[k];
        if(near && (popcount(s.g[i])>=d || popcount(s.g[m])>=d))continue;
        if(test && (near!=actual_edge(i,m) || sample(m).y-sample(i).y<l ||
                    sample(m).y-sample(i).y>h))continue;
        bool ok=true;
        // Necessary triangle inequalities via each previously assigned j.
        for(int j=0;j<i;j++)
            if(l>s.u[i][j]+s.u[j][m] || -h>s.u[m][j]+s.u[j][i]){ok=false;break;}
        if(!ok)continue;
        s.u[i][m]=h; s.u[m][i]=-l;
        if(near)s.toggle(i,m);
        assign_arcs(s,m,i+1);
        if(near)s.toggle(i,m);
    }
}
void search(Zone s,int m){
    if((extra && !local(s,m)) || !s.close(m))return;
    if(test && !contains(s,m))return;
    nodes++;
    if(m==(test?8:N)){complete++;bisect(s,m,0);return;}
    check(m<N);
    // Nondecreasing band numbers, including repetitions. No azimuth grid.
    for(int x=(m==d?C:s.p[m-1].l);x<H;x+=step){
        s.p[m]={x,min(x+step,H)};
        if(test && (sample(m).x<x || sample(m).x>s.p[m].h))continue;
        assign_arcs(s,m,0);
    }
}
void run(const string &word,bool control_mode){
    d=int(word.size());Zone s;
    test=control_mode;found=false;
    nodes=complete=boxes=deepest=0;
    for(int i=0;i<d;i++){
        s.p[i]={A,B};s.toggle(i,N);
        for(int j=i+1;j<d;j++)s.u[i][j]=T;
    }
    auto [l,h,f]=limits({A,B},{A,B});
    for(int i=0;i<d;i++){
        int j=(i+1)%d,r=j?0:T;
        if(word[i]=='1'){s.toggle(i,j);s.u[i][j]=h-r;s.u[j][i]=r-l;}
        else {s.u[i][j]=T-f-r;s.u[j][i]=r-f;}
    }
    // Nonconsecutive neighbors are necessarily far. Restrict their differences.
    for(int i=0;i<d;i++)for(int j=i+2;j<d;j++)if(i!=0 || j!=d-1){
        s.u[i][j]=T-f;s.u[j][i]=-f;
    }
    search(s,d);
    check(nodes && found==test);
    if(!test)cout<<word<<" nodes="<<nodes<<" complete="<<complete<<" boxes="<<boxes
                 <<" depth="<<deepest<<" unresolved=0\n"<<flush;
}
int main(int argc,char**argv){
    check(argc==1 || (argc==2 && string(argv[1])=="cross"));
    extra=argc==1;step=(extra?6:5)*D;
    init();
    auto [l,h,f]=limits({A,B},{A,B});
    check(6*l>T && 4*h<T && 2*l>h && f>h && 2*(l+f)>T && 4*l+f>T);
    cout<<"bands="<<step<<" local="<<extra<<" azimuth="<<l<<" "<<h<<" "<<f<<"\n";
    // Negative controls: 90-degree azimuth at polar 60; inconsistent cycle.
    auto r=limits({60*D,60*D},{60*D,60*D});
    check(r.h<90*D && r.f>90*D);
    Zone bad;
    bad.u[0][1]=bad.u[1][2]=1000;bad.u[2][0]=-2001;
    bad.u[1][0]=bad.u[2][1]=bad.u[0][2]=T;
    check(!bad.close(3));
    for(string w:{"000","1110","11111"})run(w,true);
    cout<<"three nine-point controls retained to one tick; two negative controls rejected\n";
    for(string w:{"000","100","110","1110","11111"})run(w,false);
    cout<<"excluded 10 for pair dots in [469,530]/1000 U [-1000,-104]/1000\n";
#ifdef EXPORT_CUTS
    // Optional transcript for an independent rational audit of every cut.
    for(const auto &[k,v]:cache){
        cout<<"cut";
        for(int x:k)cout<<" "<<x;
        cout<<" "<<v.l<<" "<<v.h<<" "<<v.f<<"\n";
    }
#endif
}
