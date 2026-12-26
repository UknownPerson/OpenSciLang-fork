# Independent recheck of Wang et al. (2026), HESS 30, 2973-2994, doi:10.5194/hess-30-2973-2026.
# Table values below were transcribed from the article's JATS XML (oasis tables); bold = "*" in the XML.
# Pure standard library. Usage: python recheck.py [path/to/case1_1.0day.csv]
import math, statistics as st, sys, csv

print("== Table 1: texture sums, Monahans longitude ==")
tex = [(85,10,5),(83,6,11),(83,11,6),(79,10,11),(73,21,6),(54,38,8),(53,22,25),(53,22,25),(49,27,24),(49,27,24),
       (49,27,24),(47,30,23),(43,35,22),(41,39,20),(39,38,23),(36,41,23),(36,41,23),(35,41,24),(34,45,21),(32,38,30)]
print("rows not summing to 100:", [i+1 for i,t in enumerate(tex) if sum(t)!=100])
def gc(la1,lo1,la2,lo2,R=6371.0):
    p1,p2=math.radians(la1),math.radians(la2); dl=math.radians(lo2-lo1)
    return R*math.acos(math.sin(p1)*math.sin(p2)+math.cos(p1)*math.cos(p2)*math.cos(dl))
print("Monahans (31.62,+102.81) vs (31.62,-102.81): %.1f km" % gc(31.62,102.81,31.62,-102.81))

print("\n== Table 2 (MAE %, 1/3/7 d) ==")
T2 = {  # depth: KG, SA, LSTM_T, LSTM_I, each (1d,3d,7d)
 0.05:[(0.391,0.600,0.893),(0.440,0.666,0.979),(0.737,1.074,1.515),(0.808,1.203,1.713)],
 0.10:[(0.392,0.603,0.900),(0.431,0.659,0.972),(0.498,0.726,1.027),(0.506,0.771,1.113)],
 0.20:[(0.397,0.607,0.900),(0.431,0.648,0.947),(0.356,0.558,0.844),(0.357,0.547,0.787)],
 0.50:[(0.392,0.601,0.896),(0.432,0.648,0.962),(0.405,0.632,0.955),(0.403,0.620,0.909)],
 1.00:[(0.394,0.602,0.885),(0.422,0.641,0.943),(0.245,0.386,0.597),(0.243,0.385,0.592)]}
names=["KG-NLNN","SA-NLNN","LSTM_T","LSTM_I"]
r=T2[0.20]; gaps=[]
for h in range(3):
    worst_lstm=max(r[2][h],r[3][h]); best_nl=min(r[0][h],r[1][h])
    gaps += [(r[n][h]-r[l][h])/r[l][h]*100 for n in (0,1) for l in (2,3)]
    print("0.20 m %dd: max LSTM %.3f < min NLNN %.3f -> %s" % ([1,3,7][h],worst_lstm,best_nl,worst_lstm<best_nl))
print("0.20 m NLNN excess over LSTM: %.1f%% .. %.1f%%" % (min(gaps),max(gaps)))
for m in range(4):
    cv=[st.pstdev([T2[d][m][h] for d in T2])/st.mean([T2[d][m][h] for d in T2])*100 for h in range(3)]
    print("%-8s depth CV (pop.) 1/3/7d: %s" % (names[m], " ".join("%.2f%%"%c for c in cv)))

print("\n== Fig. 9 RMSE (pixel reading of the 1836x679 full-size PNG, 194 px per 1 %%) vs Table 2 MAE ==")
# Values read from line centres. 1.00 m (SA-NLNN partly hidden under KG-NLNN) is measured by fig9_unmix.py.
F9 = {0.05:[(1.253,1.653,2.145),(1.343,1.736,2.247),(1.284,1.698,2.222),(1.427,1.930,2.526)],
      0.10:[(0.790,1.070,1.433),(0.814,1.098,1.474),(0.835,1.134,1.505),(0.909,1.254,1.662)],
      0.20:[(0.590,0.833,1.168),(0.603,0.861,1.214),(0.629,0.918,1.284),(0.659,0.897,1.191)],
      0.50:[(0.589,0.844,1.206),(0.629,0.899,1.271),(0.716,1.052,1.482),(0.739,1.029,1.387)]}
for d in F9:
    for h in range(3):
        print("%.2f m %dd RMSE/MAE: %s" % (d,[1,3,7][h]," ".join("%s=%.2f"%(names[m],F9[d][m][h]/T2[d][m][h]) for m in range(4))))
print("1.00 m: see fig9_unmix.py (SA-NLNN centre ~0.405 / 0.614 at 1 / 3 d vs Table 2 MAE 0.422 / 0.641)")

print("\n== Table C1 (MAE %, synthetic, 80 cells) ==")
C1 = {
"KG":[[0.235,0.327,0.433,0.539,0.259,0.372,0.510,0.652,0.449,0.680,0.945,1.170,0.528,0.747,0.996,1.224],
      [0.313,0.451,0.627,0.788,0.306,0.431,0.593,0.749,0.521,0.745,0.995,1.191,0.409,0.544,0.685,0.825],
      [0.342,0.533,0.776,1.016,0.305,0.488,0.736,0.971,0.433,0.649,0.901,1.179,0.623,0.852,1.056,1.212],
      [0.235,0.357,0.545,0.782,0.253,0.399,0.630,0.952,0.334,0.518,0.774,1.098,0.375,0.598,0.870,1.182],
      [0.203,0.312,0.445,0.647,0.244,0.397,0.618,0.934,0.368,0.625,0.969,1.329,0.278,0.455,0.749,1.120]],
"SA":[[0.328,0.470,0.686,1.039,0.363,0.524,0.750,1.840,0.327,0.505,0.836,2.210,0.536,0.918,2.150,6.702],
      [0.249,0.375,0.580,0.957,0.220,0.314,0.477,0.851,0.390,0.569,0.808,1.465,0.322,0.447,0.675,1.480],
      [0.262,0.366,0.519,0.820,0.292,0.389,0.482,0.648,0.487,0.696,0.945,1.350,0.379,0.546,0.775,1.861],
      [0.209,0.291,0.414,0.566,0.265,0.337,0.431,0.623,0.327,0.483,0.708,1.018,0.344,0.485,0.687,1.502],
      [0.245,0.376,0.575,0.807,0.282,0.430,0.640,0.941,0.336,0.530,0.810,1.250,0.297,0.482,0.820,1.748]],
"LT":[[0.009,1.503,2.791,3.874,0.010,1.520,2.829,3.936,0.015,1.422,2.795,4.106,0.020,1.649,3.187,4.641],
      [0.007,1.176,2.237,3.184,0.007,1.202,2.282,3.240,0.015,1.479,2.879,4.179,0.014,1.255,2.449,3.584],
      [0.008,0.786,1.630,2.380,0.010,0.782,1.628,2.384,0.012,0.836,1.735,2.561,0.013,0.801,1.671,2.479],
      [0.006,0.406,0.942,1.483,0.008,0.373,0.872,1.375,0.008,0.400,0.933,1.476,0.009,0.403,0.939,1.482],
      [0.008,0.266,0.662,1.116,0.007,0.266,0.664,1.121,0.006,0.258,0.644,1.103,0.006,0.267,0.667,1.136]],
"LI":[[0.318,0.440,0.590,0.845,0.346,0.484,0.656,0.948,0.264,0.451,0.771,1.313,0.343,0.462,0.600,0.804],
      [0.135,0.202,0.319,0.528,0.149,0.249,0.408,0.699,0.359,0.542,0.863,1.436,0.274,0.365,0.491,0.707],
      [0.120,0.174,0.262,0.444,0.138,0.217,0.359,0.669,0.218,0.320,0.545,1.072,0.159,0.238,0.366,0.594],
      [0.128,0.177,0.274,0.494,0.142,0.207,0.341,0.640,0.179,0.293,0.542,1.090,0.173,0.276,0.443,0.742],
      [0.214,0.350,0.594,1.075,0.188,0.288,0.465,0.865,0.180,0.293,0.578,1.343,0.242,0.393,0.672,1.203]]}
BOLD = {  # (model,depth_row,col) bold in XML
 "KG":{(0,1),(0,2),(0,3),(0,4),(0,5),(0,6),(0,7),(0,11),(1,11),(2,11),(4,1),(4,2),(4,3),(4,15)},
 "SA":{(1,10),(2,7),(3,7),(3,11),(4,11)},
 "LT":{(d,c) for d in range(5) for c in (0,4,8,12)},
 "LI":{(0,9),(0,10),(0,13),(0,14),(0,15),(1,1),(1,2),(1,3),(1,5),(1,6),(1,7),(1,9),(1,13),(1,14),(1,15),
       (2,1),(2,2),(2,3),(2,5),(2,6),(2,9),(2,10),(2,13),(2,14),(2,15),(3,1),(3,2),(3,3),(3,5),(3,6),(3,9),(3,10),
       (3,13),(3,14),(3,15),(4,5),(4,6),(4,7),(4,9),(4,10),(4,13),(4,14)}}
wins={k:0 for k in C1}; li_long=0; mis=[]
for d in range(5):
    for c in range(16):
        vals={k:C1[k][d][c] for k in C1}; w=min(vals,key=vals.get); wins[w]+=1
        if w=="LI" and c%4!=0: li_long+=1
        bolded=[k for k in C1 if (d,c) in BOLD[k]]
        if bolded!=[w]: mis.append((["0.05","0.10","0.20","0.50","1.00"][d],["hom","het","two","root"][c//4],[1,3,7,15][c%4],"bold:"+",".join(bolded),"min:%s=%.3f"%(w,vals[w])))
print("cell winners:",wins,"| LSTM_I wins among 3/7/15 d cells: %d/60" % li_long)
print("bold != row minimum (%d):" % len(mis)); [print("  ",m) for m in mis]

print("\n== Table 3 vs Table C1 (KG-NLNN, homogeneous, 0.05 m) ==")
t3=[0.327,0.470,0.645,0.817]; c1=C1["KG"][0][0:4]
print(" ".join("%+.1f%%"%((a-b)/b*100) for a,b in zip(t3,c1)))

print("\n== Table A1 van Genuchten loam: alpha 3.6 cm^-1 (as printed) vs 0.036 cm^-1 ==")
tr,ts,n=0.078,0.43,1.56; m=1-1/n
def Se(h,a): return (1+(a*abs(h))**n)**(-m)
for h in (100,330):
    s1,s2=Se(h,3.6),Se(h,0.036)
    print("h=-%d cm: Se(3.6)=%.4f Se(0.036)=%.4f -> storage above theta_r reduced by %.2f%%"%(h,s1,s2,(1-s1/s2)*100))
h50=((2**(1/m)-1)**(1/n)); print("Se=0.5 at |h| = %.3f cm (alpha=3.6) / %.1f cm (alpha=0.036)"%(h50/3.6,h50/0.036))
def K(se,Ks): return Ks*se**0.5*(1-(1-se**(1/m))**m)**2

if len(sys.argv)>1:
    print("\n== Archived Ross output (Zenodo 10408929 data.zip, homogeneous/case1_1.0day.csv) ==")
    # columns: index, theta at nodes 0..100 cm (1 cm spacing), et [mm/d], P [mm/d]
    rows=list(csv.reader(open(sys.argv[1],newline='')))
    D=[[float(x) for x in r[1:]] for r in rows[1:]]
    th=[r[:101] for r in D]; et=[r[101] for r in D]; P=[r[102] for r in D]
    S=[(sum(r)-0.5*(r[0]+r[100]))*10 for r in th]   # profile storage, mm (trapezoid)
    print("days %d, P total %.0f mm, P max %.2f mm/d" % (len(D),sum(P),max(P)))
    k=max(range(1,len(S)),key=lambda i:S[i]-S[i-1])
    print("largest daily storage gain: day %d, dS=%.2f mm (P=%.2f mm, et=%.2f mm); printed Ks=2.50 mm/d -> %.1fx"
          % (k,S[k]-S[k-1],P[k],et[k],(S[k]-S[k-1])/2.5))
    # Assumes unit-gradient drainage q_bot = K(theta_bottom). Two conditional estimates of the daily mean K:
    # (a) K at end-of-day theta (lowest theta on a drying day -> largest implied Ks);
    # (b) K averaged over a linear theta decline from the previous day's to this day's value.
    def Kbar(t0,t1,n=200): return sum(K((t0+(t1-t0)*(k+0.5)/n-tr)/(ts-tr),1.0) for k in range(n))/n
    best=[]
    for i in range(1,len(S)):
        if P[i]==0:
            q=-(S[i]-S[i-1])-et[i]        # lower bound on bottom drainage, actual ET <= et
            if q<=0: continue
            ke=K((th[i][100]-tr)/(ts-tr),1.0); ka=Kbar(th[i-1][100],th[i][100])
            best.append((q/(10*ke),q/(10*ka),i,q,ke,P[i-1]==0 and th[i][100]>0.25))
    print("all days with P=0 and q_bot>0: max implied Ks (a) %.1f cm/d (day %d), (b) %.1f cm/d (day %d)"
          % (max(best)[0],max(best)[2],max(b[1] for b in best),max(best,key=lambda b:b[1])[2]))
    sub=[b for b in best if b[5]]
    print("subset with also P(previous day)=0 and theta_bottom>0.25: max (a) %.1f, (b) %.1f cm/d"
          % (max(b[0] for b in sub),max(b[1] for b in sub)))
    for ks,ksa,i,q,ke,_ in [b for b in best if b[2] in (138,283)]:
        print("day %d: theta_bottom %.4f -> %.4f, q_bot >= %.2f mm/d; Mualem K(Ks=0.25 cm/d, end-of-day)=%.4f mm/d (%.1fx); implied Ks >= %.1f (a) / %.1f (b) cm/d"
              % (i,th[i-1][100],th[i][100],q,2.5*ke,q/(2.5*ke),ks,ksa))
    print("Carsel & Parrish (1988) loam: Ks = 24.96 cm/d = 0.2496 m/d, alpha = 0.036 cm^-1")

if len(sys.argv)>2:
    # Chronological 6:2:2 split over rows, all five depths pooled.
    # (i) Original audit's criterion: test-segment (last 20 %) extrema outside the training (first 60 %) range.
    # (ii) Stricter criterion: test extrema strictly outside the training+validation range, i.e. dropping the test
    #      segment would change the full-series min-max scaler.
    import glob, os
    print("\n== Station CSVs (data.zip data/stations/): test extrema vs training range (i) and train+val range (ii), depths pooled ==")
    cnt=cnt2=0; fs=sorted(glob.glob(os.path.join(sys.argv[2],"*.csv")))
    for fn in fs:
        rows=list(csv.reader(open(fn,newline=''))); idx=[i for i,h in enumerate(rows[0]) if h.startswith("sm_")]
        X=[[float(r[i]) for i in idx if r[i] not in ("","nan")] for r in rows[1:]]
        a,b=int(len(X)*0.6),int(len(X)*0.8)
        trn=[v for r in X[:a] for v in r]; tv=[v for r in X[:b] for v in r]; tst=[v for r in X[b:] for v in r]
        out=max(tst)>max(trn) or min(tst)<min(trn); cnt+=out
        out2=max(tst)>max(tv) or min(tst)<min(tv); cnt2+=out2
        if out: print("%-18s train [%.2f, %.2f]%%  train+val [%.2f, %.2f]%%  test [%.2f, %.2f]%%  (ii) %s"
                      % (os.path.basename(fn)[:-4],min(trn)*100,max(trn)*100,min(tv)*100,max(tv)*100,min(tst)*100,max(tst)*100,out2))
    print("stations: (i) %d/%d, (ii) %d/%d" % (cnt,len(fs),cnt2,len(fs)))
