/* ice-charge-window, dainuofei, CC BY 4.0 */
#include <math.h>
/* For a rigid four-site water, sites O H H M, return LJ12, LJ6 (signed),
   Coulomb and Cartesian energy derivatives with respect to the four sites.
   Compensate the sums, in particular the cancellation between charges. */
static void add(double x, double *sum, double *err) {
    double y = x - *err;
    double t = *sum + y;
    *err = (t - *sum) - y;
    *sum = t;
}
void calc(int n, const double *p, double a, double c, double k,
          double *energies, double *grad) {
    const double z[] = {0, 1, 1, -2};
    double err[3] = {0};
    for(int i=0; i<n; i++) for(int j=0; j<i; j++) {
        for(int s=0; s<=3; s++) for(int t=(s?1:0); t<=(s?3:0); t++) {
            int x=12*i+3*s, y=12*j+3*t;
            double dx=p[x]-p[y], dy=p[x+1]-p[y+1], dz=p[x+2]-p[y+2];
            double h=1/(dx*dx+dy*dy+dz*dz), f;
            if(s==0) {
                double u=h*h*h, r=a*u*u, b=-c*u;
                add(r, energies, err);
                add(b, energies+1, err+1);
                f=-(12*r+6*b)*h;
            } else {
                double v=k*z[s]*z[t]*sqrt(h);
                add(v, energies+2, err+2);
                f=-v*h;
            }
            grad[x]+=f*dx; grad[x+1]+=f*dy; grad[x+2]+=f*dz;
            grad[y]-=f*dx; grad[y+1]-=f*dy; grad[y+2]-=f*dz;
        }
    }
}
