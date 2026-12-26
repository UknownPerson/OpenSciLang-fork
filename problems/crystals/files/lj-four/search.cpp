// Four-atom Lennard-Jones search. CC BY 4.0, dainuofei.
// c++ -O3 -std=c++17 -ffp-contract=off search.cpp -o search
// ./search 0 12000 > replay.csv     (first index, number of starts)
// ./search test                   (derivatives and invariance, exits on failure)
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>

using std::array;
using std::sqrt;
using V = array<double,3>;
using M = array<V,3>;
using X = array<double,15>;
constexpr double pi=3.14159265358979323846, p3=pi*pi*pi, p6=p3*p3;
constexpr double fs=1.5;   // x[6:] stores scaled fractional positions; f0=0
constexpr int I[6]={0,1,1,2,2,2}, J[6]={0,0,1,0,1,2};

template<size_t n> double dot(const array<double,n>& a,const array<double,n>& b) {
    double t=0;
    for (size_t j=0;j<n;++j) t+=a[j]*b[j];
    return t;
}
V mul(const M& B,const V& a) {
    return {dot(B[0],a),dot(B[1],a),dot(B[2],a)};
}
V row(const V& a,const M& B) {
    V r{};
    for (int j=0;j<3;++j)
        for (int i=0;i<3;++i) r[j]+=a[i]*B[i][j];
    return r;
}
M lattice(const X& x) {
    return {{{x[0],0,0},{x[1],x[2],0},{x[3],x[4],x[5]}}};
}
V site(const X& x,int i) {
    if (!i) return V{};
    return {x[3+3*i]/fs,x[4+3*i]/fs,x[5+3*i]/fs};
}

// Ewald split at pi. Both Gaussian arguments are cut at cut.
// Return the energy at the actual scale; g differentiates all 15 parameters.
double energy(const X& x, X& g, double cut) {
    g={};
    for (int i : {0,2,5}) if (!(x[i]>.15 && x[i]<9)) return 1e100;
    for (double t:x) if (!(std::abs(t)<15)) return 1e100;
    M B=lattice(x);
    double vol=x[0]*x[2]*x[5];
    if (vol<.4 || vol>24) return 1e100;
    M D={{{1/x[0],0,0}, {-x[1]/(x[0]*x[2]),1/x[2],0},
          {(x[1]*x[4]-x[2]*x[3])/vol,-x[4]/(x[2]*x[5]),1/x[5]}}};  // inverse B
    const double qmax=cut/pi;
    V reach;
    int top[3];
    for (int i=0;i<3;++i) {
        V col={D[0][i],D[1][i],D[2][i]};
        reach[i]=sqrt(qmax*dot(col,col));
        if (reach[i]>30) return 1e100;
        top[i]=int(sqrt(qmax*dot(B[i],B[i])));
    }

    double real=0, recip=0;
    V f[4], grad[4]{};
    for (int i=0;i<4;++i) f[i]=site(x,i);
    for (int i=0;i<4;++i) for (int j=(i?i+1:0);j<4;++j) {
        // Combine all four self-image lists into the (0,0) list.
        const double w=(i==j?.5:.25);
        V d;
        int lo[3],hi[3];
        for (int k=0;k<3;++k) {
            d[k]=f[j][k]-f[i][k];
            lo[k]=int(std::ceil(-d[k]-reach[k]));
            hi[k]=int(std::floor(-d[k]+reach[k]));
        }
        for (int l=lo[2];l<=hi[2];++l)
        for (int n=lo[1];n<=hi[1];++n)
        for (int m=lo[0];m<=hi[0];++m) {
            if (i==j && !m && !n && !l) continue;
            V u={m+d[0],n+d[1],l+d[2]}, r=row(u,B);
            double q=dot(r,r);
            if (q>qmax) continue;
            if (q<1e-6) return 1e100;
            double e=w*std::exp(-pi*q), a=1/q;
            double R3=e*a*((a+pi)*a+pi*pi/2), R4=(R3+e*p3/6)*a;
            double R6=((R4+e*p3*pi/24)*a+e*p3*pi*pi/120)*a;
            double R7=(R6+e*p6/720)*a;
            real+=R6-2*R3;
            for (double& v:r) v*=12*(R4-R7);
            for (int k=0;k<6;++k) g[k]+=u[I[k]]*r[J[k]];
            if (i!=j) {
                V z=mul(B,r);
                for (int k=0;k<3;++k) {grad[j][k]+=z[k]; grad[i][k]-=z[k];}
            }
        }
    }

    // Include the zero mode here. The remaining sum uses one of each +/- pair.
    recip=16*(p6/(120*4.5)-p3/1.5)/(8*vol);
    for (int m=0;m<=top[0];++m)
    for (int n=m?-top[1]:0;n<=top[1];++n)
    for (int l=(m||n)?-top[2]:1;l<=top[2];++l) {
        V h={double(m),double(n),double(l)}, v=mul(D,h);
        double y=pi*dot(v,v);
        if (y>cut) continue;
        double e=std::exp(-y);
        double j1=sqrt(pi/y)*std::erfc(sqrt(y)), j2=2*(e-y*j1);
        double j3=(e-y*j2)/1.5, j4=(e-y*j3)/2.5;
        double j5=(e-y*j4)/3.5, j6=(e-y*j5)/4.5;
        double s[4],c[4],re=1,im=0;
        for (int i=1;i<4;++i) {
            double angle=2*pi*dot(f[i],h);
            s[i]=std::sin(angle); c[i]=std::cos(angle);
            re+=c[i]; im+=s[i];
        }
        double w=(p6*j6/120-p3*j3)/(4*vol);
        double f2=re*re+im*im;
        recip+=w*f2;
        V t=row(v,D);
        double kappa=2*pi*(p6*j5/120-p3*j2)*f2/(4*vol);
        for (int k=0;k<6;++k) g[k]+=kappa*t[I[k]]*v[J[k]];
        for (int i=1;i<4;++i) {
            double d=4*pi*w*(im*c[i]-re*s[i]);
            for (int k=0;k<3;++k) grad[i][k]+=d*h[k];
        }
    }
    for (int k=0;k<6;++k) g[k]-=recip*D[J[k]][I[k]];
    for (int i=1;i<4;++i)
        for (int k=0;k<3;++k) g[3+3*i+k]=grad[i][k]/fs;
    return real+recip-(p6/720-p3/3)/2;
}

// SplitMix64 mixing constants: Sebastiano Vigna, public domain,
// https://prng.di.unimi.it/splitmix64.c
// Independent seed per index; no distribution-library dependency.
struct Random {
    std::uint64_t state;
    double operator()() {
        std::uint64_t z=(state+=0x9e3779b97f4a7c15ULL);
        z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;
        z=(z^(z>>27))*0x94d049bb133111ebULL;
        return ((z^(z>>31))>>11)*0x1.0p-53;
    }
};
X start(int index) {
    Random rng{20261226ULL+std::uint64_t(index)};
    X x{};
    bool tall=index%2;
    x[0]=tall?.9+.35*rng():1.05+.8*rng();
    x[2]=tall?.78+.37*rng():1.05+.8*rng();
    x[5]=tall?2.4+1.2*rng():1.05+.8*rng();
    x[1]=(rng()-.5)*x[0]; x[3]=(rng()-.5)*x[0]; x[4]=(rng()-.5)*x[2];
    M B=lattice(x);
    for (int i=1;i<4;++i) {
        int attempts=0;
        bool ok;
        do {
            if (++attempts>100000) throw std::runtime_error("initial placement");
            for (int k=0;k<3;++k) x[3+3*i+k]=fs*rng();
            ok=true;
            for (int j=0;j<i;++j) {
                V a=site(x,i), b=site(x,j);
                for (int l=-1;l<=1;++l) for (int n=-2;n<=2;++n) for (int m=-2;m<=2;++m) {
                    V v=row({m+a[0]-b[0],n+a[1]-b[1],l+a[2]-b[2]},B);
                    if (dot(v,v)<.45*.45) ok=false;
                }
            }
        } while (!ok);
    }
    return x;
}

// Inverse BFGS with a displacement cap and Armijo backtracking.
int relax(X& x, double cut, int steps, double tol) {
    array<X,15> H{};
    for (int i=0;i<15;++i) H[i][i]=.01;
    X g;
    double e=energy(x,g,cut);
    for (int it=0;it<steps;++it) {
        if (dot(g,g)<tol*tol) return it;
        X d,b,p;
        for (int i=0;i<15;++i) d[i]=-dot(H[i],g);
        double step=std::min(1.,.32/sqrt(dot(d,d)));
        double slope=dot(d,g);
        if (!(slope<0)) return -1;
        double e1;
        for (int k=0;;++k) {
            for (int i=0;i<15;++i) p[i]=x[i]+step*d[i];
            e1=energy(p,b,cut);
            if (e1<=e+1e-4*step*slope+2e-13) break;
            if (k==26) return -2;
            step*=.5;
        }
        X s,y,hy;
        for (int i=0;i<15;++i) {s[i]=p[i]-x[i]; y[i]=b[i]-g[i];}
        double sy=dot(s,y);
        if (sy>1e-20) {
            for (int i=0;i<15;++i) hy[i]=dot(H[i],y);
            double beta=1+dot(y,hy)/sy;
            for (int i=0;i<15;++i) for (int j=0;j<15;++j)
                H[i][j]+=(beta*s[i]*s[j]-s[i]*hy[j]-hy[i]*s[j])/sy;
        }
        x=p; g=b; e=e1;
    }
    return -3;
}

void test() {
    double err=0, gap=0, shift=0;
    for (int i=0;i<16;++i) {
        X x=start(i),g,tmp;
        double e=energy(x,g,48), h=1.e-5;
        for (int k=0;k<15;++k) {
            auto val=[&](int j) {X y=x; y[k]+=h*j; return energy(y,tmp,48);};
            double d=(val(-2)-8*val(-1)+8*val(1)-val(2))/(12*h);
            err=std::max(err,std::abs(d-g[k])/(1+std::abs(g[k])));
        }
        gap=std::max(gap,std::abs(e-energy(x,tmp,62))/(1+std::abs(e)));
        x[8]+=fs;
        shift=std::max(shift,std::abs(energy(x,tmp,48)-e)/(1+std::abs(e)));
    }
    std::cout<<"gradient "<<err<<" cut "<<gap<<" image "<<shift<<"\n";
    if (!(err<1.e-5 && gap<1.e-10 && shift<1.e-10)) throw std::runtime_error("test");
}

int main(int argc,char** argv) {
    std::cout<<std::setprecision(17);
    if (argc==2 && std::string(argv[1])=="test") {test(); return 0;}
    if (argc!=3) return 1;
    int first=std::stoi(argv[1]), count=std::stoi(argv[2]);
    for (int i=first;i<first+count;++i) {
        X x=start(i),g;
        int a=relax(x,16,180,2.e-4), b=relax(x,48,180,1.e-8);
        double e=energy(x,g,48);
        std::cout<<i<<','<<a<<','<<b<<','<<e<<','<<sqrt(dot(g,g));
        for (int k=0;k<15;++k) std::cout<<','<<(k<6 ? x[k] : x[k]/fs);
        std::cout<<'\n';
    }
}
