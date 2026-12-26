// Independent check: there are no 11 unit vectors in R^3 whose pairwise
// angles all lie in [57,63] ("near") or [96,180] ("far") degrees.
//
// Reduction (proved in the accompanying record, independent of this code):
//  (a) some vector P has the maximum near-degree d, and d is 4 or 5;
//  (b) around any vector v, two near neighbours of v differ in azimuth (about v)
//      by more than 64 deg, by (64,78) if near to each other, by >111 if far.
//      Hence a near neighbour of v is near to at most 2 other near neighbours
//      of v ("link rule"), and every vector has near-degree <= d.
// Put P at the north pole and one near neighbour N1 at azimuth exactly 0.
// The d near neighbours have polar angle in [57,63]; they are listed in
// increasing azimuth, so N2..Nd lie in columns 1..119 strictly increasing.
// The 10-d other vectors have polar angle >= 96 and are an unordered set.
//
// Geometry: a box is [t0,t1] x [p0,p1] in (polar, azimuth). For x in box A and
// y in box B, x.y = cos(ta-tb) - 2 sin(ta) sin(tb) sin^2((pa-pb)/2), and each
// factor is enclosed by its exact range over the box (monotone pieces), so
// [dmin,dmax] encloses all inner products. Near is kept as possible when
// dmax >= cos63 - e and dmin <= cos57 + e; far kept when dmin <= cos96 + e
// (a necessary test only: it may keep infeasible pairs, never drop feasible ones),
// e = 1e-12 (doubles err by < 1e-15 here). Box edges in polar angle are
// widened outward by 1e-12 rad at 57, 63 and 96 deg.
//
// Search: coarse cells (band 6x3 deg, cap rows 3x3 deg), clique search with
// bitsets and a colouring bound, arc consistency on 0.75 deg subtiles after
// every placement, degree/link rule on relations that are certain, then for
// each surviving candidate a continuous box search (slice contraction and
// bisection) until every box family is excluded.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
using namespace std;

static const double PI = 3.14159265358979323846, DEG = PI/180, E = 1e-12;
static double NLO = 57, NHI = 63, FAR = 96;
static double cNLO, cNHI, cFAR;

struct Box { double t0, t1, p0, p1; };

static void sin_range(double a, double b, double& lo, double& hi) {   // a<=b in [0,pi]
    double sa = sin(a), sb = sin(b);
    lo = min(sa, sb);
    hi = (a <= PI/2 && PI/2 <= b) ? 1.0 : max(sa, sb);
    lo = max(0.0, lo - 1e-15); hi = min(1.0, hi + 1e-15);
}
static void cos_diff_range(double a, double b, double& lo, double& hi) {  // cos on [a,b], |a|,|b|<=pi
    double ca = cos(a), cb = cos(b);
    lo = min(ca, cb);
    hi = (a <= 0 && 0 <= b) ? 1.0 : max(ca, cb);
    lo -= 1e-15; hi += 1e-15;
}
static void sin2half_range(double a, double b, double& lo, double& hi) {  // sin^2(x/2) on [a,b]
    if (b - a >= 2*PI) { lo = 0; hi = 1; return; }
    double fa = sin(a/2)*sin(a/2), fb = sin(b/2)*sin(b/2);
    lo = min(fa, fb); hi = max(fa, fb);
    // zeros at 2 pi k, maxima at pi + 2 pi k
    double k0 = ceil(a/(2*PI)); if (k0*2*PI <= b) lo = 0;
    double k1 = ceil((a-PI)/(2*PI)); if (PI + k1*2*PI <= b) hi = 1;
    lo = max(0.0, lo - 1e-15); hi = min(1.0, hi + 1e-15);
}
struct Iv { double lo, hi; };
static Iv imul(Iv a, Iv b) {
    double p[4] = {a.lo*b.lo, a.lo*b.hi, a.hi*b.lo, a.hi*b.hi};
    double lo = *min_element(p, p+4), hi = *max_element(p, p+4);
    double e = 1e-15*(fabs(lo) + fabs(hi)) + 1e-300;
    return {lo - e, hi + e};
}
static Iv isub(Iv a, Iv b) { return {a.lo - b.hi - 1e-15, a.hi - b.lo + 1e-15}; }
static double imag(Iv a) { return max(fabs(a.lo), fabs(a.hi)); }
static Iv icos(double a, double b) {          // range of cos on [a,b]
    if (b - a >= 2*PI) return {-1, 1};
    double ca = cos(a), cb = cos(b), lo = min(ca, cb), hi = max(ca, cb);
    if (ceil(a/(2*PI))*2*PI <= b) hi = 1;
    if (PI + ceil((a-PI)/(2*PI))*2*PI <= b) lo = -1;
    return {lo - 1e-15, hi + 1e-15};
}
// bit 1: near possible, bit 2: far possible
static int relation(const Box& A, const Box& B) {
    double cl, ch, sal, sah, sbl, sbh, dl, dh;
    cos_diff_range(A.t0 - B.t1, A.t1 - B.t0, cl, ch);
    sin_range(A.t0, A.t1, sal, sah);
    sin_range(B.t0, B.t1, sbl, sbh);
    sin2half_range(A.p0 - B.p1, A.p1 - B.p0, dl, dh);
    double dmin = cl - 2*sah*sbh*dh, dmax = ch - 2*sal*sbl*dl;
    // Mean-value form: f(x) in f(c) +- sum_i sup|df/dx_i| h_i over the box,
    // x = (ta, tb, D = pa - pb); derivative ranges by interval arithmetic.
    {
        double ta = 0.5*(A.t0+A.t1), tb = 0.5*(B.t0+B.t1);
        double Dl = A.p0 - B.p1, Dh = A.p1 - B.p0, Dc = 0.5*(Dl+Dh);
        double ha = 0.5*(A.t1-A.t0), hb = 0.5*(B.t1-B.t0), hd = 0.5*(Dh-Dl);
        double fc = cos(ta)*cos(tb) + sin(ta)*sin(tb)*cos(Dc);
        Iv sa{sal, sah}, sb{sbl, sbh};
        Iv ca{cos(A.t1) - 1e-15, cos(A.t0) + 1e-15}, cb{cos(B.t1) - 1e-15, cos(B.t0) + 1e-15};
        Iv cD = icos(Dl, Dh), sD = icos(Dl - PI/2, Dh - PI/2);
        Iv ga = isub(imul(ca, imul(sb, cD)), imul(sa, cb));       // d/dta
        Iv gb = isub(imul(sa, imul(cb, cD)), imul(ca, sb));       // d/dtb
        Iv gd = imul(imul(sa, sb), sD);                           // -d/dD (sign irrelevant)
        double rad = imag(ga)*ha + imag(gb)*hb + imag(gd)*hd + 1e-14;
        dmin = max(dmin, fc - rad); dmax = min(dmax, fc + rad);
    }
    int r = 0;
    if (dmax >= cNHI - E && dmin <= cNLO + E) r |= 1;
    if (dmin <= cFAR + E) r |= 2;
    return r;
}

// ---------------- coarse grid ----------------
const int COLS = 120;            // 3 degree azimuth columns, column c centred at 3c
const int CAPROWS = 28;          // [96+3k, 99+3k]
const int NT = 2 + CAPROWS;      // type 0: N1 (azimuth 0), 1: band, 2..: cap rows
static double row_t0(int type) {
    if (type <= 1) return NLO*DEG - 1e-12;
    int k = type - 2; return k == 0 ? FAR*DEG - 1e-12 : (FAR + (180 - FAR)*k/CAPROWS)*DEG;
}
static double row_t1(int type) {
    if (type <= 1) return NHI*DEG + 1e-12;
    int k = type - 2; return k == CAPROWS-1 ? PI : (FAR + (180 - FAR)*(k+1)/CAPROWS)*DEG;
}
static Box coarse(int type, int col) {
    if (type == 0) return {row_t0(0), row_t1(0), 3*col*DEG, 3*col*DEG};
    return {row_t0(type), row_t1(type), (3*col - 1.5)*DEG, (3*col + 1.5)*DEG};
}
static int nsub_t(int type) { return type <= 1 ? 8 : 4; }
static int nsub_p(int type) { return type == 0 ? 1 : 4; }
static int nsub(int type) { return nsub_t(type)*nsub_p(type); }
static Box sub(int type, int col, int k) {
    Box b = coarse(type, col);
    int nt = nsub_t(type), np = nsub_p(type);
    int it = k / np, ip = k % np;
    double t0 = b.t0 + (b.t1 - b.t0)*it/nt, t1 = it == nt-1 ? b.t1 : b.t0 + (b.t1 - b.t0)*(it+1)/nt;
    if (type == 0) return {t0, t1, b.p0, b.p0};
    double p0 = b.p0 + (b.p1 - b.p0)*ip/np, p1 = ip == np-1 ? b.p1 : b.p0 + (b.p1 - b.p0)*(ip+1)/np;
    return {t0, t1, p0, p1};
}

// cap cells indexed 0..CAPROWS*COLS-1 : (row k, col c) -> k*COLS + c
const int NC = CAPROWS*COLS;
const int W = (NC + 63)/64;
struct Set {
    uint64_t v[W];
    void clear() { memset(v, 0, sizeof v); }
    void put(int i) { v[i>>6] |= 1ULL << (i&63); }
    void del(int i) { v[i>>6] &= ~(1ULL << (i&63)); }
    bool has(int i) const { return v[i>>6] >> (i&63) & 1; }
    int first(int from = 0) const {
        for (int w = from>>6; w < W; ++w) {
            uint64_t x = v[w]; if (w == (from>>6)) x &= ~0ULL << (from&63);
            if (x) return (w<<6) + __builtin_ctzll(x);
        }
        return -1;
    }
    bool empty() const { for (int w = 0; w < W; ++w) if (v[w]) return false; return true; }
};
// coarse relation table rel[ta][tb][dc] and subtile rules
static uint8_t crel[NT][NT][COLS];
static vector<uint32_t> rules;       // index ((ta*NT+tb)*COLS+dc)*32 + subtile of a -> mask over b
static uint32_t& rule(int ta, int tb, int dc, int k) { return rules[(((size_t)ta*NT+tb)*COLS+dc)*32+k]; }
static vector<Set> cap_links;        // per cap cell: compatible cap cells
static Set band_ok[COLS][2];         // [col of a band vector][is N1?] -> compatible cap cells (by col shift)

static void build() {
    rules.assign((size_t)NT*NT*COLS*32, 0);
    for (int ta = 0; ta < NT; ++ta) for (int tb = 0; tb < NT; ++tb) for (int dc = 0; dc < COLS; ++dc) {
        Box a = coarse(ta, 0), b = coarse(tb, dc);
        crel[ta][tb][dc] = relation(a, b);
        if (!crel[ta][tb][dc]) continue;
        for (int i = 0; i < nsub(ta); ++i) for (int j = 0; j < nsub(tb); ++j)
            if (relation(sub(ta, 0, i), sub(tb, dc, j))) rule(ta, tb, dc, i) |= 1u << j;
    }
    cap_links.resize(NC);
    for (int x = 0; x < NC; ++x) {
        cap_links[x].clear();
        int kx = x / COLS, cx = x % COLS;
        for (int y = 0; y < NC; ++y) if (y != x) {
            int ky = y / COLS, cy = y % COLS;
            if (crel[2+kx][2+ky][(cy - cx + COLS) % COLS]) cap_links[x].put(y);
        }
    }
}

// ---------------- search state ----------------
static int D;                         // degree of P
const int R = 10;
static int type_[R], col_[R];
static uint32_t dom[R];
static uint64_t chains, calls, candidates, boxes_total, unresolved;
static int maxdepth;

static int dcol(int a, int b) { return (col_[b] - col_[a] + COLS) % COLS; }
static uint32_t full(int t) { return nsub(t) == 32 ? 0xffffffffu : ((1u << nsub(t)) - 1); }

static bool arc_consistent(int n) {   // slots 0..n-1 placed
    uint32_t todo = (1u << n) - 1;
    while (todo) {
        int a = __builtin_ctz(todo); todo &= todo - 1;
        for (int j = 0; j < n; ++j) if (j != a) {
            int dc = dcol(a, j);
            uint32_t m = 0;
            for (uint32_t b = dom[a]; b; b &= b - 1) {
                m |= rule(type_[a], type_[j], dc, __builtin_ctz(b));
                if ((m & dom[j]) == dom[j]) break;
            }
            m &= dom[j];
            if (!m) return false;
            if (m != dom[j]) { dom[j] = m; todo |= 1u << j; }
        }
    }
    return true;
}
static Box hull(int s) {
    Box h{1e9, -1e9, 1e9, -1e9};
    for (uint32_t b = dom[s]; b; b &= b - 1) {
        Box x = sub(type_[s], col_[s], __builtin_ctz(b));
        h.t0 = min(h.t0, x.t0); h.t1 = max(h.t1, x.t1); h.p0 = min(h.p0, x.p0); h.p1 = max(h.p1, x.p1);
    }
    return h;
}
// degree and link rule on certain relations; index n.. unused, P is index R
static bool combinatorial(const Box* bx, int n) {
    int rel[R+1][R+1];
    for (int s = 0; s < n; ++s) { rel[s][R] = rel[R][s] = type_[s] <= 1 ? 1 : 2; }
    for (int s = 0; s < n; ++s) for (int t = s+1; t < n; ++t) {
        int r = relation(bx[s], bx[t]);
        if (!r) return false;
        rel[s][t] = rel[t][s] = r == 1 ? 1 : r == 2 ? 2 : 0;
    }
    int ids[R+1], m = 0;
    for (int s = 0; s < n; ++s) ids[m++] = s;
    ids[m++] = R;
    for (int a = 0; a < m; ++a) {
        int v = ids[a], nb[R+1], k = 0;
        for (int b = 0; b < m; ++b) if (b != a && rel[v][ids[b]] == 1) nb[k++] = ids[b];
        if (k > D) return false;
        for (int i = 0; i < k; ++i) {
            int q = 0;
            for (int j = 0; j < k; ++j) if (j != i && rel[nb[i]][nb[j]] == 1) ++q;
            if (q > 2) return false;
        }
    }
    return true;
}
static bool placed_ok(int n) {
    if (!arc_consistent(n)) return false;
    Box bx[R];
    for (int s = 0; s < n; ++s) bx[s] = hull(s);
    return combinatorial(bx, n);
}

// ---------------- continuous stage ----------------
static double width(const Box& b) {
    double s = (b.t0 <= PI/2 && PI/2 <= b.t1) ? 1.0 : max(sin(b.t0), sin(b.t1));
    return max(b.t1 - b.t0, (b.p1 - b.p0)*s);
}
static bool contract(Box* bx) {     // false if some pair is impossible
    bool change = true;
    int rounds = 0;
    while (change && rounds++ < 50) {
        change = false;
        for (int i = 0; i < R; ++i) {
            for (int c = 0; c < 2; ++c) {
                double& lo = c ? bx[i].p0 : bx[i].t0;
                double& hi = c ? bx[i].p1 : bx[i].t1;
                if (hi - lo < 1e-9) continue;
                const int S = 8;
                double nl = hi, nh = lo; bool any = false;
                for (int k = 0; k < S; ++k) {
                    Box t = bx[i];
                    double a = lo + (hi - lo)*k/S, b = k == S-1 ? hi : lo + (hi - lo)*(k+1)/S;
                    if (c) { t.p0 = a; t.p1 = b; } else { t.t0 = a; t.t1 = b; }
                    bool ok = true;
                    for (int j = 0; j < R && ok; ++j) if (j != i && !relation(t, bx[j])) ok = false;
                    if (ok) { nl = min(nl, a); nh = max(nh, b); any = true; }
                }
                if (!any) return false;
                if (nl > lo || nh < hi) {
                    if ((nh - nl) < 0.999*(hi - lo)) change = true;
                    lo = nl; hi = nh;
                }
            }
        }
    }
    return true;
}
static double TINY = 1e-7;
// Witness: box centres (plus P) already satisfy every constraint.
static bool witness(const Box* bx) {
    double u[R+1][3];
    for (int i = 0; i < R; ++i) {
        double t = 0.5*(bx[i].t0+bx[i].t1), p = 0.5*(bx[i].p0+bx[i].p1);
        if (type_[i] <= 1 && (t < NLO*DEG || t > NHI*DEG)) return false;
        if (type_[i] >= 2 && t < FAR*DEG) return false;
        u[i][0] = sin(t)*cos(p); u[i][1] = sin(t)*sin(p); u[i][2] = cos(t);
    }
    u[R][0] = 0; u[R][1] = 0; u[R][2] = 1;
    double minslack = 1;
    for (int i = 0; i <= R; ++i) for (int j = i+1; j <= R; ++j) {
        double d = u[i][0]*u[j][0] + u[i][1]*u[j][1] + u[i][2]*u[j][2];
        double s = max(min(d - cNHI, cNLO - d), cFAR - d);
        if (s < 1e-9) return false;
        minslack = min(minslack, s);
    }
    ++unresolved;
    printf("WITNESS: 11 directions satisfy all constraints (min slack in cosine %.2e); polar, azimuth deg:\n", minslack);
    printf("   P: 0 0\n");
    for (int i = 0; i < R; ++i)
        printf("   %d: %.6f %.6f\n", i, acos(u[i][2])/DEG, atan2(u[i][1], u[i][0])/DEG);
    return true;
}
static bool exclude(Box* in, int level) {
    ++boxes_total; maxdepth = max(maxdepth, level);
    if (boxes_total % 100000 == 0) printf("  ... boxes=%llu level=%d candidates=%llu chains=%llu\n", (unsigned long long)boxes_total, level, (unsigned long long)candidates, (unsigned long long)chains);
    Box bx[R]; memcpy(bx, in, sizeof bx);
    if (!contract(bx)) return true;
    if (!combinatorial(bx, R)) return true;
    if (witness(bx)) return false;
    int best = 0; double bw = -1;
    for (int i = 0; i < R; ++i) { double w = width(bx[i]); if (w > bw) { bw = w; best = i; } }
    if (bw < TINY || level > 400) {
        ++unresolved;
        if (unresolved <= 3) {
            printf("UNRESOLVED box family (polar, azimuth in degrees), width %.2g rad:\n", bw);
            for (int i = 0; i < R; ++i)
                printf("   %d: %.6f %.6f\n", i, (bx[i].t0+bx[i].t1)/2/DEG, (bx[i].p0+bx[i].p1)/2/DEG);
        }
        return false;
    }
    Box& b = bx[best];
    double s = (b.t0 <= PI/2 && PI/2 <= b.t1) ? 1.0 : max(sin(b.t0), sin(b.t1));
    bool split_p = (b.p1 - b.p0)*s > (b.t1 - b.t0);
    Box l[R], r[R]; memcpy(l, bx, sizeof l); memcpy(r, bx, sizeof r);
    if (split_p) { double m = (b.p0 + b.p1)/2; l[best].p1 = m; r[best].p0 = m; }
    else { double m = (b.t0 + b.t1)/2; l[best].t1 = m; r[best].t0 = m; }
    bool a = exclude(l, level+1);
    if (!a && unresolved > 0) return false;
    return exclude(r, level+1) && a;
}
// Control: inject the 11 directions of an icosahedron minus one vertex
// (P = north pole, ring at polar arccos(1/sqrt5), lower ring at 180 minus that).
static bool exclude(Box* in, int level);
static int inject() {
    D = 5;
    double tr = acos(1/sqrt(5.0));
    double pt[R][2];
    for (int k = 0; k < 5; ++k) { pt[k][0] = tr; pt[k][1] = 72*k*DEG; pt[5+k][0] = PI - tr; pt[5+k][1] = (36 + 72*k)*DEG; }
    for (int s = 0; s < R; ++s) {
        int col = (int)lround(pt[s][1]/DEG/3) % COLS;
        int type = s == 0 ? 0 : s < 5 ? 1 : 2 + (int)floor((pt[s][0]/DEG - FAR)/((180 - FAR)/CAPROWS));
        type_[s] = type; col_[s] = col; dom[s] = full(type);
    }
    bool ac = arc_consistent(R);
    int lost = 0;
    for (int s = 0; s < R && ac; ++s) {
        bool cov = false;
        for (uint32_t b = dom[s]; b; b &= b-1) {
            Box x = sub(type_[s], col_[s], __builtin_ctz(b));
            double p = pt[s][1]; if (p > x.p1 + PI) p -= 2*PI;
            cov |= x.t0 <= pt[s][0] && pt[s][0] <= x.t1 && x.p0 <= p && p <= x.p1;
        }
        lost += !cov;
        if (!cov) printf("   lost slot %d type %d col %d dom %08x point %.4f %.4f\n", s, type_[s], col_[s], dom[s], pt[s][0]/DEG, pt[s][1]/DEG);
    }
    Box bx[R];
    for (int s = 0; s < R; ++s) {
        double p = pt[s][1]; if (p > (3*col_[s] + 1.5)*DEG + PI) p -= 2*PI;
        bx[s] = {pt[s][0] - 1e-5, pt[s][0] + 1e-5, type_[s] == 0 ? 0 : p - 1e-5, type_[s] == 0 ? 0 : p + 1e-5};
    }
    bool comb = combinatorial(bx, R);
    unresolved = 0;
    bool excl = exclude(bx, 0);
    printf("inject control: arc consistency %s, directions lost %d, degree/link %s, box search %s\n",
           ac ? "kept" : "REJECTED", lost, comb ? "ok" : "REJECTED", excl ? "EXCLUDED" : "not excluded");
    return 0;
}
static bool STOP_AT_FIRST = true, CHAINS_ONLY = false;
static int FORCE[8] = {-1};
static bool INJECT = false;
static void candidate() {
    ++candidates;
    Box bx[R];
    for (int s = 0; s < R; ++s) bx[s] = hull(s);
    exclude(bx, 0);
}

// ---------------- clique search over cap cells ----------------
static void far_search(Set p, int i) {
    if (STOP_AT_FIRST && unresolved) return;
    ++calls;
    if (calls % 1000000 == 0) printf("  ... calls=%llu chains=%llu candidates=%llu boxes=%llu\n", (unsigned long long)calls, (unsigned long long)chains, (unsigned long long)candidates, (unsigned long long)boxes_total);
    int need = R - i;
    Set rest = p;
    if (need > 1) {
        // remove need-1 maximal independent sets; any clique of size need keeps a vertex in rest
        for (int j = 0; j < need - 1; ++j) {
            if (rest.empty()) return;
            Set pool = rest;
            for (int v = pool.first(); v >= 0; v = pool.first(v)) {
                pool.del(v); rest.del(v);
                for (int w = 0; w < W; ++w) pool.v[w] &= ~cap_links[v].v[w];
            }
        }
    }
    uint32_t saved[R]; memcpy(saved, dom, sizeof saved);
    for (int v = rest.first(); v >= 0; v = rest.first(v)) {
        rest.del(v); p.del(v);
        type_[i] = 2 + v / COLS; col_[i] = v % COLS; dom[i] = full(type_[i]);
        memcpy(dom, saved, sizeof(uint32_t)*i);
        if (!placed_ok(i+1)) continue;
        if (need == 1) { candidate(); if (STOP_AT_FIRST && unresolved) return; continue; }
        Set child;
        for (int w = 0; w < W; ++w) child.v[w] = p.v[w] & cap_links[v].v[w];
        if (!child.empty()) far_search(child, i+1);
    }
    memcpy(dom, saved, sizeof saved);
}
static void close_search(int i) {
    if (STOP_AT_FIRST && unresolved) return;
    if (i == D) {
        // N1 follows a largest azimuth gap: prune if some gap is certainly larger
        double lastmax = 360 - (3*col_[D-1] - 1.5);
        for (int j = 0; j + 1 < D; ++j) {
            double gmin = 3*(col_[j+1] - col_[j]) - (j == 0 ? 1.5 : 3.0);
            if (gmin > lastmax) return;
        }
        if (FORCE[0] >= 0) for (int j = 1; j < D; ++j) if (col_[j] != FORCE[j-1]) return;
        ++chains;
        if (CHAINS_ONLY) return;
        // cap cells compatible (coarse) with every near neighbour
        Set p; p.clear();
        for (int x = 0; x < NC; ++x) {
            int k = x / COLS, c = x % COLS; bool ok = true;
            for (int s = 0; s < D && ok; ++s) {
                int dc = (c - col_[s] + COLS) % COLS;
                if (!crel[type_[s]][2+k][dc]) ok = false;
            }
            if (ok) p.put(x);
        }
        far_search(p, D);
        return;
    }
    uint32_t saved[R]; memcpy(saved, dom, sizeof saved);
    for (int c = col_[i-1] + 1; c < COLS; ++c) {
        bool ok = true;
        for (int s = 0; s < i && ok; ++s) if (!crel[type_[s]][1][(c - col_[s] + COLS) % COLS]) ok = false;
        if (!ok) continue;
        type_[i] = 1; col_[i] = c; dom[i] = full(1);
        memcpy(dom, saved, sizeof(uint32_t)*i);
        if (!placed_ok(i+1)) continue;
        close_search(i+1);
    }
    memcpy(dom, saved, sizeof saved);
}

int main(int argc, char** argv) {
    setvbuf(stdout, NULL, _IONBF, 0);
    vector<int> degrees = {4, 5};
    for (int k = 1; k < argc; ++k) {
        string s = argv[k];
        if (s == "--near-hi") NHI = atof(argv[++k]);
        else if (s == "--far") FAR = atof(argv[++k]);
        else if (s == "--degree") degrees = {atoi(argv[++k])};
        else if (s == "--all") STOP_AT_FIRST = false;
        else if (s == "--chains-only") CHAINS_ONLY = true;
        else if (s == "--inject") INJECT = true;
        else if (s == "--chain") { for (int j = 0; j < 4; ++j) FORCE[j] = atoi(argv[++k]); }
    }
    cNLO = cos(NLO*DEG); cNHI = cos(NHI*DEG); cFAR = cos(FAR*DEG);
    printf("near [%g,%g], far [%g,180] degrees\n", NLO, NHI, FAR);
    auto T = chrono::steady_clock::now();
    build();
    printf("tables built in %.1fs\n", chrono::duration<double>(chrono::steady_clock::now() - T).count());
    // control: icosahedron-like ring is classified as expected
    {
        Box a{60*DEG, 60*DEG, 0, 0}, b{60*DEG, 60*DEG, 72*DEG, 72*DEG}, c{60*DEG, 60*DEG, 144*DEG, 144*DEG};
        Box s{PI, PI, 0, 0};
        printf("controls: ring neighbours %d (expect 1), ring diagonal %d (expect 2), pole-ring %d (expect 2)\n",
               relation(a, b), relation(a, c), relation(a, s));
    }
    if (INJECT) return inject();
    for (int d : degrees) {
        D = d; chains = calls = candidates = boxes_total = unresolved = 0; maxdepth = 0;
        type_[0] = 0; col_[0] = 0; dom[0] = full(0);
        close_search(1);
        double sec = chrono::duration<double>(chrono::steady_clock::now() - T).count();
        printf("d=%d: %s chains=%llu calls=%llu candidates=%llu boxes=%llu depth=%d t=%.1fs\n", d,
               unresolved ? "NOT EXCLUDED" : "excluded", (unsigned long long)chains, (unsigned long long)calls,
               (unsigned long long)candidates, (unsigned long long)boxes_total, maxdepth, sec);
        fflush(stdout);
    }
}
