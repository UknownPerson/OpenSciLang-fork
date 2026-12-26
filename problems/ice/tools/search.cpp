// Search for water clusters of low energy: basin hopping with moves for surface molecules and hydrogen bonds.
// 搜索能量较低的水团簇。水模型和冰的判断方法与 water.py 相同。
//
//   g++ -O3 -march=native -ffast-math -std=c++17 -o search search.cpp
//   ./search --n 90 --minutes 20 --seed 1 --out best.xyz [--start FILE | --ice Ih | --ice Ic] [--core yes|no|any] [--model tip4p|tip4p-2005|tip4p-ice] [--temperature 3]
//
// Without --start or --ice, the search starts from a random cluster. If FILE has another number of molecules, molecules
// are added to or removed from its surface. --core yes accepts only structures with an ice core of at least 10
// molecules, and --core no only structures without one. The energy printed by water.py is the one that counts.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <random>
#include <string>
#include <vector>
using std::vector;
struct V { double x = 0, y = 0, z = 0; };
static V operator+(V a, V b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
static V operator-(V a, V b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
static V operator*(V a, double s) { return {a.x * s, a.y * s, a.z * s}; }
static double dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static V cross(V a, V b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
static double len(V a) { return std::sqrt(dot(a, a)); }
static V unit(V a) { double n = len(a); return n > 1e-12 ? a * (1 / n) : V{1, 0, 0}; }

const double PI = 3.14159265358979323846;
const double OH = 0.9572, HALF = 52.26 * PI / 180, COULOMB = 1389.3526;
double Q = 0.52, OM = 0.15, LJA = 2510400, LJC = 2552.24;  // TIP4P; changed by --model
const double HZ = OH * std::cos(HALF), HX = OH * std::sin(HALF);
const int CORE = 10;
std::mt19937_64 rng;
double uniform() { return std::uniform_real_distribution<double>(0, 1)(rng); }
double normal() { return std::normal_distribution<double>(0, 1)(rng); }
int below(int n) { return int(rng() % n); }
V direction() { return unit({normal(), normal(), normal()}); }

// A molecule: position of O, z towards the hydrogens, x from one hydrogen to the other.
struct Mol { V o, z, x; };
V hydrogen(const Mol& m, int h) { return m.o + m.z * HZ + m.x * (h ? -HX : HX); }
Mol aimed(V o, V a, V b) {  // hydrogens towards the directions a and b
    V z = a + b;
    if (len(z) < 0.2) z = z + cross(a, direction());
    z = unit(z);
    V x = a - b;
    x = x - z * dot(x, z);
    if (len(x) < 1e-6) x = cross(z, direction());
    return {o, z, unit(x)};
}
V turned(V v, V w) {
    double a = len(w);
    if (a < 1e-14) return v;
    V n = w * (1 / a);
    return v * std::cos(a) + cross(n, v) * std::sin(a) + n * (dot(n, v) * (1 - std::cos(a)));
}
typedef vector<Mol> Cluster;

// ---------- energy ----------
struct Sites {  // coordinates of O, H, H, M in separate arrays, so that the compiler can use vector instructions
    int n;
    vector<double> c[4][3];
    explicit Sites(const Cluster& m) : n(int(m.size())) {
        for (auto& s : c) for (auto& k : s) k.resize(n);
        for (int i = 0; i < n; i++) set(i, m[i]);
    }
    void set(int i, const Mol& m) {
        V p[4] = {m.o, hydrogen(m, 0), hydrogen(m, 1), m.o + m.z * OM};
        for (int s = 0; s < 4; s++) c[s][0][i] = p[s].x, c[s][1][i] = p[s].y, c[s][2][i] = p[s].z;
    }
    // energy of one molecule with all others
    double one(int skip, const Mol& m) const {
        V p[4] = {m.o, hydrogen(m, 0), hydrogen(m, 1), m.o + m.z * OM};
        double total = 0;
        for (int part = 0; part < 2; part++) {
            int lo = part ? skip + 1 : 0, hi = part ? n : skip;
            const double *X = c[0][0].data(), *Y = c[0][1].data(), *Z = c[0][2].data();
            double e = 0;
            for (int j = lo; j < hi; j++) {
                double a = p[0].x - X[j], b = p[0].y - Y[j], d = p[0].z - Z[j], r = 1 / (a * a + b * b + d * d + 1e-3), r6 = r * r * r;
                e += r6 * (LJA * r6 - LJC);
            }
            for (int s = 1; s < 4; s++) for (int t = 1; t < 4; t++) {
                double q = COULOMB * Q * Q * (s == 3 ? -2 : 1) * (t == 3 ? -2 : 1), f = 0;
                const double *X = c[t][0].data(), *Y = c[t][1].data(), *Z = c[t][2].data();
                for (int j = lo; j < hi; j++) {
                    double a = p[s].x - X[j], b = p[s].y - Y[j], d = p[s].z - Z[j];
                    f += 1 / std::sqrt(a * a + b * b + d * d + 1e-3);
                }
                e += q * f;
            }
            total += e;
        }
        return total;
    }
};

// Energy and derivative with respect to a shift and a rotation about O of each molecule
double gradient(const Cluster& m, vector<double>& g) {
    const int n = int(m.size());
    static vector<double> f[4][3];
    Sites s(m);
    for (auto& a : f) for (auto& k : a) k.assign(n, 0);
    double total = 0;
    for (int a = 0; a < 4; a++) for (int b = 0; b < 4; b++) {
        if ((a == 0) != (b == 0)) continue;
        const double q = COULOMB * Q * Q * (a == 3 ? -2 : 1) * (b == 3 ? -2 : 1);
        const double *X = s.c[b][0].data(), *Y = s.c[b][1].data(), *Z = s.c[b][2].data();
        double *FX = f[b][0].data(), *FY = f[b][1].data(), *FZ = f[b][2].data();
        for (int i = 1; i < n; i++) {
            const double x = s.c[a][0][i], y = s.c[a][1][i], z = s.c[a][2][i];
            double e = 0, fx = 0, fy = 0, fz = 0;
            #pragma GCC ivdep
            for (int j = 0; j < i; j++) {
                double u = x - X[j], v = y - Y[j], w = z - Z[j], r = 1 / (u * u + v * v + w * w), k;
                if (a == 0) {
                    double r6 = r * r * r;
                    e += r6 * (LJA * r6 - LJC);
                    k = r * r6 * (12 * LJA * r6 - 6 * LJC);
                } else {
                    double c = q * std::sqrt(r);
                    e += c;
                    k = c * r;
                }
                fx += k * u; fy += k * v; fz += k * w;
                FX[j] -= k * u; FY[j] -= k * v; FZ[j] -= k * w;
            }
            total += e;
            f[a][0][i] += fx; f[a][1][i] += fy; f[a][2][i] += fz;
        }
    }
    g.resize(6 * n);
    for (int i = 0; i < n; i++) {
        V force, turn;
        for (int a = 0; a < 4; a++) {
            V h{f[a][0][i], f[a][1][i], f[a][2][i]}, arm{s.c[a][0][i] - m[i].o.x, s.c[a][1][i] - m[i].o.y, s.c[a][2][i] - m[i].o.z};
            force = force + h;
            turn = turn + cross(arm, h);
        }
        double v[6] = {-force.x, -force.y, -force.z, -turn.x, -turn.y, -turn.z};
        std::copy(v, v + 6, &g[6 * i]);
    }
    return total;
}

double relax(Cluster& m, int limit, double tolerance) {
    const int N = 6 * int(m.size()), KEEP = 12;
    vector<double> g, g2, d(N);
    vector<vector<double>> S(KEEP), Y(KEEP);
    vector<double> R(KEEP), al(KEEP);
    int stored = 0;
    auto product = [&](const vector<double>& a, const vector<double>& b) { double s = 0; for (int i = 0; i < N; i++) s += a[i] * b[i]; return s; };
    double e = gradient(m, g);
    Cluster next(m.size());
    for (int it = 0; it < limit; it++) {
        double top = 0;
        for (double x : g) top = std::max(top, std::fabs(x));
        if (top < tolerance) break;
        for (int i = 0; i < N; i++) d[i] = -g[i];
        int first = std::max(0, stored - KEEP);
        for (int k = stored - 1; k >= first; k--) {
            auto &s = S[k % KEEP], &y = Y[k % KEEP];
            double a = al[k % KEEP] = R[k % KEEP] * product(s, d);
            for (int i = 0; i < N; i++) d[i] -= a * y[i];
        }
        if (stored) {
            int k = (stored - 1) % KEEP;
            double c = 1 / (R[k] * product(Y[k], Y[k]));
            for (double& x : d) x *= c;
        }
        for (int k = first; k < stored; k++) {
            auto &s = S[k % KEEP], &y = Y[k % KEEP];
            double b = al[k % KEEP] - R[k % KEEP] * product(y, d);
            for (int i = 0; i < N; i++) d[i] += b * s[i];
        }
        double slope = product(d, g);
        if (slope >= 0) { stored = 0; for (int i = 0; i < N; i++) d[i] = -g[i]; slope = -product(g, g); }
        double big = 0;
        for (double x : d) big = std::max(big, std::fabs(x));
        double size = std::min(1.0, 0.25 / big), e2 = 0;
        bool good = false;
        for (int t = 0; t < 25; t++, size *= 0.4) {
            for (size_t i = 0; i < m.size(); i++) {
                const double* q = &d[6 * i];
                V w{q[3] * size, q[4] * size, q[5] * size};
                next[i] = {m[i].o + V{q[0], q[1], q[2]} * size, unit(turned(m[i].z, w)), turned(m[i].x, w)};
                next[i].x = unit(next[i].x - next[i].z * dot(next[i].x, next[i].z));
            }
            e2 = gradient(next, g2);
            if (e2 <= e + 1e-4 * size * slope + 1e-9) { good = true; break; }
        }
        if (!good) { if (!stored) break; stored = 0; continue; }
        auto &s = S[stored % KEEP], &y = Y[stored % KEEP];
        s.resize(N); y.resize(N);
        for (int i = 0; i < N; i++) s[i] = d[i] * size, y[i] = g2[i] - g[i];
        double sy = product(s, y);
        if (sy > 1e-12) R[stored % KEEP] = 1 / sy, stored++;
        m.swap(next); g.swap(g2); e = e2;
    }
    return e;
}

// ---------- ice (the same definition as in water.py) ----------
int core(const Cluster& m, vector<char>* member = nullptr) {
    const int n = int(m.size());
    vector<vector<int>> near(n);
    vector<vector<V>> way(n);
    for (int i = 0; i < n; i++) {
        vector<std::pair<double, int>> d;
        for (int j = 0; j < n; j++) if (j != i) { double r = len(m[j].o - m[i].o); if (r < 3.5) d.push_back({r, j}); }
        std::sort(d.begin(), d.end());
        for (size_t k = 0; k < d.size() && k < 4; k++) near[i].push_back(d[k].second), way[i].push_back(unit(m[d[k].second].o - m[i].o));
    }
    auto total = [](const vector<V>& a, const vector<V>& b) { double s = 0; for (V p : a) for (V q : b) { double x = dot(p, q); s += (5 * x * x * x - 3 * x) / 2; } return s; };
    vector<double> self(n);
    vector<char> is(n), seen(n);
    for (int i = 0; i < n; i++) self[i] = total(way[i], way[i]);
    for (int i = 0; i < n; i++) {
        if (near[i].size() < 4) continue;
        int st = 0, ec = 0;
        for (int j : near[i]) {
            double c = self[i] * self[j] > 1e-12 ? total(way[i], way[j]) / std::sqrt(self[i] * self[j]) : 0;
            st += c <= -0.8; ec += c >= -0.35 && c <= 0.25;
        }
        is[i] = st == 4 || (st == 3 && ec == 1);
    }
    auto joined = [&](int a, int b) { return std::count(near[a].begin(), near[a].end(), b) || std::count(near[b].begin(), near[b].end(), a); };
    vector<int> best;
    for (int i = 0; i < n; i++) if (is[i] && !seen[i]) {
        vector<int> group{i};
        seen[i] = 1;
        for (size_t k = 0; k < group.size(); k++) for (int b = 0; b < n; b++) if (is[b] && !seen[b] && joined(group[k], b)) seen[b] = 1, group.push_back(b);
        if (group.size() > best.size()) best = group;
    }
    if (member) { member->assign(n, 0); for (int i : best) (*member)[i] = 1; }
    return int(best.size());
}

// ---------- rearrangement of hydrogen bonds with fixed oxygens ----------
struct Network {
    Cluster m;
    int n;
    vector<vector<int>> near;           // possible partners
    vector<std::array<int, 2>> gives;   // partner of each hydrogen, or -1
    vector<std::array<V, 2>> way;       // direction of each hydrogen
    Sites s;
    double energy = 0;

    explicit Network(const Cluster& c) : m(c), n(int(c.size())), near(n), gives(n), way(n), s(c) {
        for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) if (i != j && len(m[i].o - m[j].o) < 3.3) near[i].push_back(j);
        vector<int> links(n);
        for (int i = 0; i < n; i++) for (int h = 0; h < 2; h++) {
            V d = unit(hydrogen(m[i], h) - m[i].o);
            int to = -1;
            double best = 0.8;
            for (int j : near[i]) { double x = dot(d, unit(m[j].o - m[i].o)); if (x > best) best = x, to = j; }
            if (to >= 0 && gives_to(to, i, i)) to = -1;
            gives[i][h] = to;
            way[i][h] = to >= 0 ? unit(m[to].o - m[i].o) : d;
        }
        for (int i = 0; i < n; i++) place(i, aimed(m[i].o, way[i][0], way[i][1]));
        for (int i = 0; i < n; i++) energy += s.one(i, m[i]) / 2;
    }
    bool gives_to(int i, int j, int before = 1 << 30) const { return i < before && (gives[i][0] == j || gives[i][1] == j); }
    bool linked(int i, int j) const { return gives_to(i, j) || gives_to(j, i); }
    int degree(int i) const { int d = (gives[i][0] >= 0) + (gives[i][1] >= 0); for (int j : near[i]) d += gives_to(j, i); return d; }
    void place(int i, const Mol& c) { m[i] = c; s.set(i, c); }
    V open(int i, int h) const {  // a free direction for hydrogen h of molecule i
        vector<V> d;
        for (int j : near[i]) if (gives_to(j, i)) d.push_back(unit(m[j].o - m[i].o));
        if (gives[i][1 - h] >= 0) d.push_back(way[i][1 - h]);
        V sum;
        for (V v : d) sum = sum + v;
        if (d.size() >= 3) return unit(sum * -1);
        if (d.size() == 2) return unit(unit(sum * -1) + unit(cross(d[0], d[1])) * (uniform() < 0.5 ? 1.4 : -1.4));
        V side = unit(cross(d.empty() ? direction() : d[0], direction()));
        return d.empty() ? side : unit(side - d[0] * 0.35);
    }
    // Try one change. Return false if it was rejected.
    bool step(double T) {
        vector<int> path;           // molecules in the order of donation
        vector<int> which;          // hydrogen that points to the next molecule
        vector<std::array<int, 2>> old_gives;
        vector<std::array<V, 2>> old_way;
        vector<Mol> old_mol;
        auto keep = [&]() { for (int i : path) old_gives.push_back(gives[i]), old_way.push_back(way[i]), old_mol.push_back(m[i]); };
        if (uniform() < 0.25) {     // turn a free hydrogen
            int i = below(n), h = below(2);
            if (gives[i][h] >= 0) return false;
            path = {i};
            keep();
            vector<int> free;
            for (int j : near[i]) if (!linked(i, j) && degree(j) < 4) free.push_back(j);
            if (!free.empty() && uniform() < 0.7) {
                gives[i][h] = free[below(int(free.size()))];
                way[i][h] = unit(m[gives[i][h]].o - m[i].o);
            } else way[i][h] = open(i, h);
        } else {                    // reverse a ring or a chain of hydrogen bonds
            int at = below(n), start = -1;
            vector<int> pos(n, -1);
            while (true) {
                pos[at] = int(path.size());
                path.push_back(at);
                int h = below(2);
                which.push_back(h);
                int to = gives[at][h];
                if (to < 0) break;
                if (pos[to] >= 0) { start = pos[to]; break; }
                at = to;
            }
            bool ring = start >= 0;
            if (ring) path.erase(path.begin(), path.begin() + start), which.erase(which.begin(), which.begin() + start);
            else if (path.size() < 2 || degree(path[0]) > 3) return false;
            keep();
            int k = int(path.size());
            for (int a = 0; a < k; a++) {
                int i = path[a], to = a ? path[a - 1] : ring ? path[k - 1] : -1;
                gives[i][which[a]] = to;
                if (to >= 0) way[i][which[a]] = unit(m[to].o - m[i].o);
            }
            if (!ring) way[path[0]][which[0]] = open(path[0], which[0]);
        }
        double change = 0;
        for (int i : path) {
            Mol c = aimed(m[i].o, way[i][0], way[i][1]);
            change += s.one(i, c) - s.one(i, m[i]);
            place(i, c);
        }
        if (change <= 0 || uniform() < std::exp(-change / T)) { energy += change; return true; }
        for (size_t a = 0; a < path.size(); a++) gives[path[a]] = old_gives[a], way[path[a]] = old_way[a], place(path[a], old_mol[a]);
        return false;
    }
    Cluster anneal(int steps, double hot, double cold) {
        Cluster best = m;
        double low = energy;
        for (int t = 0; t < steps; t++) {
            if (step(hot * std::pow(cold / hot, double(t) / steps)) && energy < low - 1e-9) low = energy, best = m;
        }
        return best;
    }
};

// ---------- moves ----------
void insert(Cluster& m, double T) {  // add one molecule at a good place on the surface
    Sites s(m);
    vector<std::pair<double, Mol>> found;
    for (int t = 0; t < 400; t++) {
        const Mol& a = m[below(int(m.size()))];
        V out;
        double r = uniform();
        if (r < 0.4) out = unit(hydrogen(a, below(2)) - a.o);
        else if (r < 0.8) out = unit(a.z * -0.6 + cross(a.z, a.x) * (uniform() < 0.5 ? 0.8 : -0.8));
        else out = direction();
        Mol c = {a.o + unit(out + direction() * 0.25) * 2.8, {}, {}};
        vector<V> next;
        bool clash = false;
        for (const Mol& b : m) { double d = len(b.o - c.o); clash |= d < 2.45; if (d < 3.4) next.push_back(unit(b.o - c.o)); }
        if (clash) continue;
        for (int k = 0; k < 6; k++) {
            V p = next[below(int(next.size()))], q = next[below(int(next.size()))];
            if (dot(p, q) > 0.8 || uniform() < 0.3) q = unit(cross(p, direction()) - p * 0.3);
            Mol d = aimed(c.o, p, q);
            found.push_back({s.one(int(m.size()), d), d});
        }
    }
    if (found.empty()) { m.push_back({m[0].o + direction() * 30, direction(), {}}); m.back().x = unit(cross(m.back().z, direction())); return; }
    double low = 1e300, sum = 0;
    for (auto& f : found) low = std::min(low, f.first);
    for (auto& f : found) sum += std::exp(-(f.first - low) / T);
    double pick = uniform() * sum;
    for (auto& f : found) if ((pick -= std::exp(-(f.first - low) / T)) <= 0) { m.push_back(f.second); return; }
    m.push_back(found.back().second);
}
void removal(Cluster& m, double T) {  // take away one weakly bound molecule
    Sites s(m);
    vector<double> e(m.size());
    for (size_t i = 0; i < m.size(); i++) e[i] = s.one(int(i), m[i]);
    double high = *std::max_element(e.begin(), e.end()), sum = 0;
    for (double& x : e) sum += x = std::exp((x - high) / T);
    double pick = uniform() * sum;
    size_t i = 0;
    while (i + 1 < m.size() && (pick -= e[i]) > 0) i++;
    m.erase(m.begin() + i);
}
void shake(Cluster& m, double radius, double shift, double turn) {
    V c = m[below(int(m.size()))].o;
    for (Mol& a : m) if (len(a.o - c) < radius) {
        a.o = a.o + V{normal(), normal(), normal()} * shift;
        V w = V{normal(), normal(), normal()} * turn;
        a.z = turned(a.z, w); a.x = turned(a.x, w);
    }
    // move overlapping molecules apart
    for (int t = 0; t < 50; t++) for (Mol& a : m) for (Mol& b : m) if (&a < &b) {
        V d = b.o - a.o; double r = len(d);
        if (r < 2.5) d = r > 1e-6 ? d * ((2.55 - r) / 2 / r) : direction(), a.o = a.o - d, b.o = b.o + d;
    }
}

// ---------- starting structures ----------
Cluster random_start(int n) {
    double R = std::cbrt(n * 30.0 * 3 / (4 * PI));
    Cluster m;
    while (int(m.size()) < n) {
        V o = direction() * (R * std::cbrt(uniform()));
        bool ok = true;
        for (const Mol& a : m) ok &= len(a.o - o) > 2.5;
        if (ok) { V z = direction(); m.push_back({o, z, unit(cross(z, direction()))}); } else R *= 1.0002;
    }
    return m;
}
Cluster ice_start(int n, bool hexagonal) {  // a compact piece of ice with random hydrogen positions
    const double b = 2.75;
    vector<V> lattice;
    const double a = b * std::sqrt(8.0 / 3), c = b * 8 / 3;
    int k = int(std::cbrt(n * 30.0) / a) + 3;
    if (hexagonal) {
        for (int i = -k; i <= k; i++) for (int j = -k; j <= k; j++) for (int l = -k; l <= k; l++) for (int t = 0; t < 2; t++) for (int u = 0; u < 4; u++) {
            const double y[4] = {0, 0, 1.0 / 3, 1.0 / 3}, z[4] = {1.0 / 16, 7.0 / 16, -1.0 / 16, 9.0 / 16};
            lattice.push_back({(i + t * 0.5) * a, (j + t * 0.5 + y[u]) * a * std::sqrt(3.0), (l + z[u]) * c});
        }
    } else {
        const double L = 4 * b / std::sqrt(3.0), f[4][3] = {{0, 0, 0}, {0, .5, .5}, {.5, 0, .5}, {.5, .5, 0}};
        for (int i = -k; i <= k; i++) for (int j = -k; j <= k; j++) for (int l = -k; l <= k; l++) for (auto& p : f) for (double u : {0.0, 0.25})
            lattice.push_back({(i + p[0] + u) * L, (j + p[1] + u) * L, (l + p[2] + u) * L});
    }
    vector<V> best;
    int most = -1;
    for (int t = 0; t < 40; t++) {
        V mid{uniform() * a, uniform() * a * 1.7, uniform() * c}, axis = direction();
        double flat = 0.8 + 0.4 * uniform();
        vector<std::pair<double, V>> d;
        for (V p : lattice) { V q = p - mid; q = q + axis * (dot(q, axis) * (flat - 1)); d.push_back({len(q), p}); }
        std::sort(d.begin(), d.end(), [](auto& x, auto& y) { return x.first < y.first; });
        vector<V> p;
        for (int i = 0; i < n * 5 / 4; i++) p.push_back(d[i].second);
        auto degree = [&](V o) { int c = 0; for (V q : p) { double r = len(q - o); c += r > 0.1 && r < b * 1.1; } return c; };
        while (int(p.size()) > n) {  // remove the molecule with the fewest neighbours
            int w = 0; double low = 1e9;
            for (int i = 0; i < int(p.size()); i++) { double x = degree(p[i]) + 0.3 * uniform() - 0.02 * len(p[i] - mid); if (x < low) low = x, w = i; }
            p.erase(p.begin() + w);
        }
        int total = 0;
        for (V o : p) total += degree(o);
        if (total > most) most = total, best = p;
    }
    vector<std::pair<int, int>> edge;
    vector<vector<int>> at(n);
    for (int i = 0; i < n; i++) for (int j = 0; j < i; j++) if (len(best[i] - best[j]) < b * 1.1) { at[i].push_back(int(edge.size())); at[j].push_back(int(edge.size())); edge.push_back(uniform() < 0.5 ? std::make_pair(i, j) : std::make_pair(j, i)); }
    vector<int> out(n);
    for (auto& e : edge) out[e.first]++;
    // each molecule gives at most two bonds and accepts at most two
    auto wrong = [&](int i) { int g = out[i], r = int(at[i].size()) - g; return std::max(0, g - 2) * std::max(0, g - 2) + std::max(0, r - 2) * std::max(0, r - 2); };
    for (long t = 0; t < 20000000 && !edge.empty(); t++) {
        auto& e = edge[below(int(edge.size()))];
        int before = wrong(e.first) + wrong(e.second);
        out[e.first]--; out[e.second]++;
        int d = wrong(e.first) + wrong(e.second) - before;
        if (d > 0 && uniform() > std::exp(-d / 0.3)) out[e.first]++, out[e.second]--; else std::swap(e.first, e.second);
        if (t % 1000 == 0) { int sum = 0; for (int i = 0; i < n; i++) sum += wrong(i); if (!sum) break; }
    }
    Cluster m;
    for (int i = 0; i < n; i++) {
        vector<V> d, all;
        for (int e : at[i]) { V v = unit(best[edge[e].first == i ? edge[e].second : edge[e].first] - best[i]); all.push_back(v); if (edge[e].first == i) d.push_back(v); }
        while (d.size() < 2) {
            V v, sum;
            double low = 1e9;
            for (int t = 0; t < 200; t++) { V w = direction(); double x = 0; for (V q : all) x = std::max(x, dot(q, w)); for (V q : d) x += 0.3 * std::fabs(dot(q, w) + 0.25); if (x < low) low = x, v = w; }
            d.push_back(v); all.push_back(v);
        }
        m.push_back(aimed(best[i], d[0], d[1]));
    }
    return m;
}
Cluster load(const std::string& path) {
    std::ifstream in(path);
    int n = 0;
    std::string text;
    if (!(in >> n) || n < 3) { std::cerr << "cannot read " << path << "\n"; std::exit(1); }
    std::getline(in, text); std::getline(in, text);
    Cluster m;
    for (int i = 0; i < n / 3; i++) {
        V p[3];
        for (V& v : p) if (!(in >> text >> v.x >> v.y >> v.z)) { std::cerr << "cannot read " << path << "\n"; std::exit(1); }
        m.push_back(aimed(p[0], unit(p[1] - p[0]), unit(p[2] - p[0])));
    }
    return m;
}
void save(const std::string& path, const Cluster& m, double e, const std::string& note) {
    V c;
    for (const Mol& a : m) c = c + a.o * (1.0 / m.size());
    std::string part = path + ".part";
    FILE* f = std::fopen(part.c_str(), "w");
    if (!f) { std::cerr << "cannot write " << path << "\n"; std::exit(1); }
    std::fprintf(f, "%d\n%s n=%d E=%.6f kJ/mol\n", int(3 * m.size()), note.c_str(), int(m.size()), e);
    for (const Mol& a : m) {
        V p[3] = {a.o - c, hydrogen(a, 0) - c, hydrogen(a, 1) - c};
        for (int k = 0; k < 3; k++) std::fprintf(f, "%c %.8f %.8f %.8f\n", k ? 'H' : 'O', p[k].x, p[k].y, p[k].z);
    }
    std::fclose(f);
    std::filesystem::rename(part, path);  // std::rename does not replace an existing file on Windows
}

bool choose(const std::string& model) {
    double kelvin, sigma;
    if (model == "tip4p") return true;
    if (model == "tip4p-2005") Q = 0.5564, OM = 0.1546, kelvin = 93.2, sigma = 3.1589;
    else if (model == "tip4p-ice") Q = 0.5897, OM = 0.1577, kelvin = 106.1, sigma = 3.1668;
    else return false;
    LJC = 4 * kelvin * 0.00831446262 * std::pow(sigma, 6);
    LJA = LJC * std::pow(sigma, 6);
    return true;
}

int main(int argc, char** argv) {
    int n = 0;
    double minutes = 10, T = 3;
    unsigned long seed = 1;
    std::string start, ice, out = "best.xyz", rule = "any", model = "tip4p";
    for (int i = 1; i + 1 < argc; i += 2) {
        std::string k = argv[i], v = argv[i + 1];
        if (k == "--n") n = std::stoi(v);
        else if (k == "--minutes") minutes = std::stod(v);
        else if (k == "--seed") seed = std::stoul(v);
        else if (k == "--start") start = v;
        else if (k == "--ice") ice = v;
        else if (k == "--core") rule = v;
        else if (k == "--model") model = v;
        else if (k == "--temperature") T = std::stod(v);
        else if (k == "--out") out = v;
        else { std::cerr << "unknown option " << k << "\n"; return 1; }
    }
    if (!choose(model) || n < 2 || argc % 2 == 0 || (rule != "any" && rule != "yes" && rule != "no") || (!ice.empty() && ice != "Ih" && ice != "Ic")) { std::cerr << "see the first lines of search.cpp for the options\n"; return 1; }
    rng.seed(seed);
    auto allowed = [&](const Cluster& m) { return rule == "any" || (core(m) >= CORE) == (rule == "yes"); };
    auto cpu = [] { return double(std::clock()) / CLOCKS_PER_SEC; };
    std::string note = "model=" + model + " start=" + (start.empty() ? ice.empty() ? "random" : ice : "file") + " core=" + rule + " seed=" + std::to_string(seed);

    Cluster now;
    double e = 0;
    auto begin = [&]() {  // a new starting structure; false if none is allowed
        for (int t = 0; t < 200; t++) {
            now = !start.empty() ? load(start) : !ice.empty() ? ice_start(n, ice == "Ih") : random_start(n);
            while (int(now.size()) > n) removal(now, 5);
            while (int(now.size()) < n) insert(now, 5);
            if (ice.empty()) relax(now, 300, 0.5);
            if (start.empty()) now = Network(now).anneal(200 * n, 20, 1);
            e = relax(now, 3000, 1e-3);
            if (allowed(now)) return true;
        }
        return false;
    };
    if (!begin()) { std::cerr << "no allowed starting structure found\n"; return 1; }
    Cluster best = now;
    double low = e;
    long tries = 0;
    std::printf("%.1f %.4f core %d start\n", cpu(), low, core(best));
    std::fflush(stdout);
    save(out, best, low, note);
    const int NAMES = 4;
    const char* names[NAMES] = {"surface", "shake", "bonds", "surface+bonds"};
    double part = e;                 // lowest energy since the last restart
    long last = 0, hold = 100L * n;  // steps without progress before a restart
    while (cpu() < minutes * 60) {
        Cluster m = now;
        double r = uniform();
        int kind = r < 0.25 ? 0 : r < 0.45 ? 1 : r < 0.65 ? 2 : 3;
        if (kind == 0 || kind == 3) {
            int k = 1;
            while (k < 8 && k < n / 3 && uniform() < 0.6) k++;
            double heat = uniform() < 0.5 ? 5 : 15;
            for (int i = 0; i < k; i++) removal(m, heat);
            for (int i = 0; i < k; i++) insert(m, 4);
        }
        if (kind == 1) { if (uniform() < 0.5) shake(m, 4.5, 0.6, 1.0); else shake(m, 1e9, 0.25, 0.3); }
        if (kind != 2) relax(m, kind == 3 ? 60 : 200, 0.5);
        if (kind != 0) {
            Network net(m);
            if (kind == 2 && uniform() < 0.6) {  // a few random changes, without optimizing
                for (int k = 1 + below(3), t = 0; k > 0 && t < 200; t++) k -= net.step(25);
                m = net.m;
            } else {
                const double hot[4] = {1.5, 3, 6, 15};
                m = net.anneal(20 * n, hot[below(4)], 1);
            }
        }
        double f = relax(m, 250, 0.05);
        tries++;
        if (tries - last > hold) {  // continue from the best structure or from a new one
            last = tries;
            if (uniform() < 0.5 || !begin()) now = best, e = low;
            part = e;
            continue;
        }
        if (!(f < e + 12 * T) || !std::isfinite(f)) continue;
        f = relax(m, 1500, 2e-3);
        if (f > e && uniform() > std::exp((e - f) / T)) continue;
        if (!allowed(m)) continue;
        now = m; e = f;
        if (e < part - 1e-4) part = e, last = tries;
        if (e < low - 1e-4) {
            Cluster fine = now;
            double g = relax(fine, 3000, 1e-5);
            if (!allowed(fine)) continue;
            low = g; best = fine;
            std::printf("%.1f %.4f core %d %s %ld\n", cpu(), low, core(best), names[kind], tries);
            std::fflush(stdout);
            save(out, best, low, note);
        }
    }
    std::printf("%.1f %.4f core %d end, %ld steps\n", cpu(), low, core(best), tries);
}
