"""El Paso field points & inventory geometry. Python 3.9+, standard library.
Original calculations for OpenSciLang. Data credits and license in RUN.md.
Reads local files only. No map server or GIS package required.
"""
from pathlib import Path
import csv
from decimal import Decimal
from hashlib import sha256
import io
import math
import struct
import zipfile

ROOT = Path(__file__).resolve().parent
CSV_HASH = "4a962133098abac45bc3b98b2e9f2eba8562fb1f4d2a2d510b8b008e2fd8bc9b"
ZIP_HASH = "bfb3776c6f56a7b6bf39713d58031d59b21833966679720f7297bbf0218a127b"
DBF_KM2 = 0.327059713084

def check(ok, message):
    if not ok:
        raise ValueError(message)

def input_bytes(source, expected):
    blob = Path(source).read_bytes()
    check(sha256(blob).hexdigest() == expected, "Different version of "+Path(source).name)
    return blob

def extract(csv_file, zip_file):
    """Return two minimal data tables from the archived CSV and ZIP, in memory."""
    raw = input_bytes(csv_file, CSV_HASH)
    table = list(csv.reader(io.StringIO(raw.decode("utf-8-sig"))))
    check(table[0][5:9]==["Name_New","X23","Y23","Z23"] and
          table[0][10:]==["Name_New","X24","Y24","Z24"],"coordinate columns")
    points = [["id","x23_m","y23_m","z23_m","x24_m","y24_m","z24_m"]]
    for i,row in enumerate(table[44:80],1):
        check(row[0]==row[5]==row[10]=="EP"+str(i),"station blocks")
        check(row[1:4]==["99999"]*3 and "99999" not in row[6:9]+row[11:14],"sentinel")
        points.append(row[5:9]+row[11:14])
    with zipfile.ZipFile(io.BytesIO(input_bytes(zip_file,ZIP_HASH))) as z:
        def read(ext):
            path, = [n for n in z.namelist() if n.endswith(ext)]
            return z.read(path)
        b,s = read(".dbf"),read(".shp")
        check(b"WGS_1984" in read(".prj"),"projection")
    n,h,w = struct.unpack_from("<IHH",b,4)
    fields = {}
    j = 1
    for p in range(32,h-1,32):
        key = b[p:p+11].rstrip(b"\0").decode()
        fields[key] = slice(j,j+b[p+16])
        j += b[p+16]
    check(n==81 and j==w,"DBF layout")
    ring = [["longitude_deg","latitude_deg"]]
    pos = 100
    for k in range(n):
        record = b[h+k*w:h+(k+1)*w]
        number,words = struct.unpack_from(">ii",s,pos)
        pos += 8
        check(number==k+1 and record[0]==32,"SHP-DBF alignment")
        if float(record[fields["OBJECTID_1"]])==5:
            check(len(ring)==1 and float(record[fields["Area_km2"]])==DBF_KM2,"ID 5")
            check(record[fields["Type"]].strip()==b"RG_active","type")
            typ,nparts,nv,first = struct.unpack_from("<i32xiii",s,pos)
            check((typ,nparts,nv,first)==(5,1,176,0) and 2*words==48+16*nv,"ring layout")
            for a in range(nv):
                lon,lat = struct.unpack_from("<dd",s,pos+48+16*a)
                ring.append([repr(lon),repr(lat)])
        pos += 2*words
    check(pos==len(s) and len(ring)==177 and ring[1]==ring[-1],"full SHP")
    return points,ring

def load(sources=None):
    tables = []
    for name in ("ep.csv","outline.csv"):
        with (ROOT/name).open(encoding="utf8",newline="") as f:
            tables.append(list(csv.reader(f)))
    if sources is not None:
        check(tuple(tables)==extract(*sources),"derived files differ from originals")
    points,outline = tables
    check(len(points)==37 and len(outline)==177 and outline[1]==outline[-1],"input lengths")
    coords = {}
    for i,row in enumerate(points[1:],1):
        check(row[0]=="EP"+str(i) and len(row)==7,"station order")
        # Keep decimal subtraction exact at the published millimetre resolution.
        xyz=[Decimal(x)*1000 for x in row[1:]]
        check(all(x==int(x) and x!=99999000 for x in xyz),"invalid coordinate")
        coords[i]=tuple(map(int,xyz))
    return coords,[tuple(map(float,p)) for p in outline[1:]]

def utm(lon,lat):
    """Krueger series through n^4, WGS84 UTM 19S. For this local inventory."""
    f=1/298.257223563
    n=f/(2-f)
    e=math.sqrt(f*(2-f))
    a=6378137/(1+n)*(1+n*n/4+n**4/64)
    p=math.radians(lat)
    l=math.radians(lon+69)
    check(abs(l)<.025 and -.56<p<=0,"outside working domain")
    t=math.sinh(math.asinh(math.tan(p))-e*math.atanh(e*math.sin(p)))
    xi=math.atan2(t,math.cos(l))
    eta=math.asinh(math.sin(l)/math.hypot(t,math.cos(l)))
    A=(n/2-2*n**2/3+5*n**3/16+41*n**4/180,
       13*n**2/48-3*n**3/5+557*n**4/1440,
       61*n**3/240-103*n**4/140,49561*n**4/161280)
    north=xi+sum(v*math.sin(2*j*xi)*math.cosh(2*j*eta) for j,v in enumerate(A,1))
    east=eta+sum(v*math.cos(2*j*xi)*math.sinh(2*j*eta) for j,v in enumerate(A,1))
    return 500000+.9996*a*east,10000000+.9996*a*north

def signed_distance(x,y,ring):
    """Winding number and distance to closest projected edge, positive inside."""
    wind=0
    best=(math.inf,-1)
    for k,((a,b),(c,d)) in enumerate(zip(ring,ring[1:])):
        u,v=c-a,d-b
        cross=u*(y-b)-v*(x-a)
        if b<=y<d and cross>0:
            wind+=1
        elif d<=y<b and cross<0:
            wind-=1
        length2=u*u+v*v
        t=max(0,min(1,((x-a)*u+(y-b)*v)/length2)) if length2 else 0
        best=min(best,(math.hypot(x-a-t*u,y-b-t*v),k))
    return (best[0] if wind else -best[0]),best[1]

def geometry(coords,outline):
    check(utm(-69,0)==(500000.,10000000.),"central meridian")
    box=[(0,0),(10,0),(10,10),(0,10),(0,0)]
    for loop in (box,box[::-1]):
        check([signed_distance(x,y,loop)[0] for x,y in ((3,6),(10,5),(13,14))]==[3,0,-5],
              "inside / edge / outside")
    ring=[utm(*p) for p in outline]
    a,b=ring[0]
    area=abs(math.fsum((x-a)*(v-b)-(u-a)*(y-b)
                       for (x,y),(u,v) in zip(ring,ring[1:])))/2e6
    check(abs(area-DBF_KM2)<1e-7,"area (square km)")
    distances={i:[signed_distance(row[k]/1000,row[k+1]/1000,ring) for k in (0,3)]
               for i,row in coords.items()}
    check(all(a*b>0 for (a,_),(b,_) in distances.values()),"edge or crossing")
    outside={i for i,v in distances.items() if v[0][0]<0}
    return outside,distances,area,ring

def components(coords):
    return {i:(z2-z1,math.hypot(x2-x1,y2-y1)) for i,(x1,y1,z1,x2,y2,z2) in coords.items()}
