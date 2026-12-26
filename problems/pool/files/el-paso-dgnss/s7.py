"""Optional direct PDF check. Poppler pdftoppm, no network, no saved page images."""
import sys
from statistics import median, mean
from math import dist
from itertools import product
from pathlib import Path
from hashlib import sha256
from subprocess import check_output
from ep_data import load, check, components

PDF_HASH = "e7007e3feadaaf938ccc8ca2e8751b2ed021ed47cd14b763e10a13597f27b9c1"
# Manual anchor centres in two panel crops, origin at top left, (x,y) pixels.
# EP2, EP3, EP5 are not used to fit the map.
ANCHORS = {
    "C": {25:(157,581),24:(201,584),30:(724,249),31:(710,221),33:(629,254),
          18:(616,423),23:(273,633),26:(261,557)},
    "H": {25:(149,627),24:(193,630),30:(716,295),31:(701,266),33:(621,299),
          18:(607,469),23:(265,679),26:(253,603)}}
# Coordinates inside legend crops, in ascending colour-class order.
KEYS = {"C":[(80,y) for y in (254,315,376,437,499)]+[(432,y) for y in (254,315)],
        "H":[(x,y) for x in (80,445) for y in (314,375,437,498,559)]}
# (vertical offset,height) of panel and key crops. All x=178,width=820 at 360 dpi.
CROPS = {"C":((865,760),(235,600)), "H":((2215,790),(1620,620))}

def crop(pdf,top,height):
    blob=check_output(["pdftoppm","-f","10","-l","10","-singlefile","-r","360",
                       "-x","178","-y",str(top),"-W","820","-H",str(height),str(pdf)])
    header,dims,maximum,pixels=blob.split(b"\n",3)
    check(header==b"P6" and maximum==b"255" and list(map(int,dims.split()))==[820,height]
          and len(pixels)==820*height*3,"PPM format")
    def color(x,y,rad=2):
        check(rad<=x<820-rad and rad<=y<height-rad,"outside crop")
        indices=[3*(820*(y+j)+x+i) for i,j in product(range(-rad,rad+1),repeat=2)]
        return tuple(median(pixels[k+c] for k in indices) for c in range(3))
    return color

def fit(ctrl,p,j):
    ab=[(p[i][j]/1000,pair[j]) for i,pair in ctrl.items()]
    x0=mean(x for x,y in ab)
    y0=mean(y for x,y in ab)
    slope=sum((x-x0)*(y-y0) for x,y in ab)/sum((x-x0)**2 for x,y in ab)
    return lambda x:y0+slope*(x/1000-x0)

def main(pdf):
    check(sha256(pdf.read_bytes()).hexdigest()==PDF_HASH,"supplement version")
    p,_=load()
    data=components(p)
    for panel in ("C","H"):
        loc,legend=CROPS[panel]
        color,key=crop(pdf,*loc),crop(pdf,*legend)
        palette=[key(x,y) for x,y in KEYS[panel]]
        fx,fy=[fit(ANCHORS[panel],p,j) for j in (0,1)]
        def point(i,epoch=0):
            return round(fx(p[i][epoch])),round(fy(p[i][epoch+1]))
        err=max(dist(point(i),xy) for i,xy in ANCHORS[panel].items())
        print(panel,"key",palette,"max anchor residual (px)",round(err,2))
        check(err<=2,"check anchor positions")
        def predict(x,y):
            rgb=color(x,y)
            (d,k),(d2,_) = sorted((dist(rgb,z),k) for k,z in enumerate(palette))[:2]
            return k,rgb,round(d,1),round(d2,1)
        for i in (2,3,5,26,34,36):
            x,y=point(i)
            k,rgb,d1,d2=predict(x,y)
            consistent=sum(predict(x+u,y+v)[0]==k for u,v in product((-2,0,2),repeat=2))
            alt=predict(*point(i,3))[0]
            bound=(-400 if panel=="C" else 200)+200*k
            value=data[i][0 if panel=="C" else 1]
            low,high=sorted((value*365/378,value*366/377))
            quality="supported" if d1<=30 and d2-d1>=30 and consistent>=8 and alt==k else "uncertain"
            print("EP",i,quality,(x,y),rgb,"key",k,"distances",d1,d2,
                  "same",consistent,"of 9; 2024 key",alt,
                  "class upper",bound,"raw %.6f annual [%.6f, %.6f]"%(value,low,high))
    print("EP2 relaxed upper (mm/year)",round((data[2][1]+2**.5)*366/376,6))
    x,y=1013,1489
    check(abs(data[5][1]**2-(x*x+y*y))<1e-6,"EP5 components")
    print("EP5 reducing each component by 0.8 mm",round(((x-.8)**2+(y-.8)**2)**.5,6))

if __name__=="__main__":
    main(Path(sys.argv[1]).resolve())
