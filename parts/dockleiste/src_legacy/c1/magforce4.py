import numpy as np
mu0=4e-7*np.pi; Br=1.33; M=Br/mu0
W,H=10e-3,20e-3
def Hy_sheet(x,y,z,sig,x0,x1,z0,z1):
    out=0.0
    for xi,si in ((x0,-1),(x1,1)):
        for zj,sj in ((z0,-1),(z1,1)):
            X=x-xi; Z=z-zj; R=np.sqrt(X*X+y*y+Z*Z)
            out=out+si*sj*np.arctan2(X*Z,y*R)
    return sig/(4*np.pi)*out
def force(g,TA,TB,nx=200,nz=400):
    xs=(np.arange(nx)+0.5)/nx*W-W/2; zs=(np.arange(nz)+0.5)/nz*H-H/2
    X,Z=np.meshgrid(xs,zs); dA=W*H/(nx*nz); F=0.0
    for yB,sB in ((g,-M),(g+TB,M)):
        Hy=0.0
        for yA,sA in ((0.0,M),(-TA,-M)):
            d=yB-yA; Hy=Hy+np.sign(d)*Hy_sheet(X,abs(d),Z,sA,-W/2,W/2,-H/2,H/2)
        F+=np.sum(mu0*sB*Hy)*dA
    return -F
for TA,TB in ((2,2),(2,1),(3,1),(3,2),(5,1)):
    print(f'Dock {TA} mm / Werkzeug {TB} mm:', ' '.join(f'{g}mm:{force(g*1e-3,TA*1e-3,TB*1e-3):.1f}N' for g in (0.4,0.6,1.0)))
