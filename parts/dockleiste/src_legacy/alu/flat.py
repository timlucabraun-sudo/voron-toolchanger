import numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import Polygon, box as B, Point
from shapely.ops import unary_union
t=3.0; r=3.0; K=0.44; BA=np.pi/2*(r+K*t)
rc=r+t/2
# straight lengths (tangent to tangent) from the 3D centre-line
L_tab=30.05-(-16.5+rc)          # tab
L_webN=343-(329.5+rc)           # narrow web below taper
L_webT=358-343                  # taper
L_web=(491.904+t/2-rc)-358      # full web up to top bend tangent
L_top=abs(-39.5-(-16.5))-2*rc   # top flange
L_front=(491.904+t/2-rc)-474.0  # front flange
v=0.0; marks={}
def seg(n,L):
    global v; marks[n]=(v,v+L); v+=L
seg('Lasche',L_tab); seg('B1',BA); seg('StegN',L_webN); seg('StegT',L_webT); seg('Steg',L_web); seg('B2',BA); seg('Oben',L_top); seg('B3',BA); seg('Front',L_front)
TOT=v
z2v=lambda z: marks['StegT'][0]+(z-343.0)      # web Z -> flat v
parts=[B(-13,marks['Lasche'][0],13,marks['StegN'][1])]
parts.append(Polygon([(-13,marks['StegT'][0]),(13,marks['StegT'][0]),(28,marks['StegT'][1]),(-28,marks['StegT'][1])]))
parts.append(B(-28,marks['Steg'][0],28,marks['Front'][1]))
# side flanges unfolded (Z 396..466), depth 10 -> 20.5
fz0,fz1=z2v(396.0),z2v(466.0); w0=22.0
for s in (-1,1):
    x0=s*w0; x1=s*(w0+BA); xa=s*(w0+BA+10.0); xb=s*(w0+BA+20.5)
    parts.append(Polygon([(x0,fz0),(xa,fz0),(xb,fz1),(x0,fz1)]))
blank=unary_union(parts)
# bend reliefs (width t) at both ends of the flange zone, from x=22 to the outside
rel=[]
for s in (-1,1):
    for zz in (fz0-t,fz1):
        rel.append(B(min(s*w0,s*(28+1)),zz,max(s*w0,s*(28+1)),zz+t))
blank=blank.difference(unary_union(rel))
holes=[B(dx-5.05,z2v(363)-0.05,dx+5.05,z2v(383)+0.05) for dx in (-20,20)]
holes+=[Point(dx,z2v(390)).buffer(2.0,64) for dx in (-19,19)]
holes+=[Point(0,z2v(481.904)).buffer(2.75,64)]
v_front_bolt=marks['Front'][1]-(491.904+t/2-rc-481.904)
holes+=[Point(0,marks['Front'][1]-((491.904+1.5-rc)-481.904)).buffer(2.75,64)]
vtop=marks['Oben'][0]+(-28-(-16.5+rc))*-1
vt=marks['Oben'][0]+abs(-28.0-(-16.5+rc))
holes+=[unary_union([Point(-3,vt).buffer(2.75,64),Point(3,vt).buffer(2.75,64),B(-3,vt-2.75,3,vt+2.75)])]
# tab holes: adjust screw (M3 PEM nut, hole 4.25) and clamp screws (M3 PEM nuts)
holes+=[Point(0,marks['Lasche'][1]-(5.0-(-16.5+rc))).buffer(2.125,48)]
for dx in (-10.3,10.3): holes+=[Point(dx,marks['Lasche'][1]-(-4.0-(-16.5+rc))).buffer(2.125,48)]
for h in holes: blank=blank.difference(h)
fig,ax=plt.subplots(figsize=(9,13),dpi=130); ax.set_aspect('equal'); ax.axis('off')
def draw(g,fc,ec='k',lw=1.0):
    gs=[g] if g.geom_type=='Polygon' else list(g.geoms)
    for p in gs:
        ax.fill(*p.exterior.xy,fc=fc,ec=ec,lw=lw)
        for i in p.interiors: ax.fill(*i.xy,fc='white',ec=ec,lw=lw)
draw(blank,'#d7dbe0')
def bend(vv,x0,x1,txt,side='r'):
    ax.plot([x0,x1],[vv,vv],ls=(0,(6,4)),color='#1f5fbf',lw=1.2)
    ax.text(x0-3,vv,txt,fontsize=8.5,color='#1f5fbf',va='center',ha='right')
bend(np.mean(marks['B1']),-13,13,'B1  90° zur Werkzeugseite')
bend(np.mean(marks['B2']),-28,28,'B4  90° nach vorn (über den Holm)')
bend(np.mean(marks['B3']),-28,28,'B5  90° nach unten (vor den Holm)')
xb=w0+BA+20.5
for s,txt in ((1,'B2  90° nach vorn'),(-1,'B3  90° nach vorn')):
    xm=s*(w0+BA/2); ax.plot([xm,xm],[fz0,fz1],ls=(0,(6,4)),color='#1f5fbf',lw=1.2)
    ax.text(s*(xb-6),fz0-6,txt,fontsize=8.5,color='#1f5fbf',ha='left' if s>0 else 'right',va='top')
def dim(p0,p1,txt,off,vert=False):
    if vert:
        x=p0[0]+off; ax.annotate('',xy=(x,p0[1]),xytext=(x,p1[1]),arrowprops=dict(arrowstyle='<->',lw=0.8)); ax.text(x+2,(p0[1]+p1[1])/2,txt,fontsize=8.5,va='center')
        ax.plot([p0[0],x],[p0[1],p0[1]],lw=0.4,color='#666'); ax.plot([p1[0],x],[p1[1],p1[1]],lw=0.4,color='#666')
    else:
        y=p0[1]+off; ax.annotate('',xy=(p0[0],y),xytext=(p1[0],y),arrowprops=dict(arrowstyle='<->',lw=0.8)); ax.text((p0[0]+p1[0])/2,y-6,txt,fontsize=8.5,ha='center',va='top')
        ax.plot([p0[0],p0[0]],[p0[1],y],lw=0.4,color='#666'); ax.plot([p1[0],p1[0]],[p1[1],y],lw=0.4,color='#666')
dim((-xb,fz1),(xb,fz1),f'{2*xb:.1f}'.replace('.',','),14)
dim((-28,TOT),(28,TOT),'56',8)
dim((-104,0),(-104,TOT),f'{TOT:.1f}'.replace('.',','),-6,vert=True)
dim((13,0),(13,0),'',0)
ax.text(0,z2v(373),'Magnetfenster\n10,1 × 20,1',fontsize=7.5,ha='center',va='center')
ax.text(0,z2v(390)+8,'Ø4 Einpress-Zentrierstifte',fontsize=7.5,ha='center')
ax.annotate('Ø5,5: M5 in hintere Nut',xy=(2.5,z2v(481.904)),xytext=(34,z2v(481.904)),fontsize=7.5,va='center',arrowprops=dict(arrowstyle='-',lw=0.6))
ax.annotate('Langloch: M5 in obere Nut',xy=(5.5,vt),xytext=(34,vt),fontsize=7.5,va='center',arrowprops=dict(arrowstyle='-',lw=0.6))
ax.annotate('Ø5,5: M5 in vordere Nut',xy=(2.5,marks['Front'][1]-((491.904+1.5-rc)-481.904)),xytext=(34,marks['Front'][1]-4),fontsize=7.5,va='center',arrowprops=dict(arrowstyle='-',lw=0.6))
ax.text(18,marks['Lasche'][1]-14,'3× M3-Einpressmutter',fontsize=7.5,ha='left')
ax.text(0,TOT+30,f'Zuschnitt Variante B: AlMg2,5 (5052-H32) 3 mm, Laser\nBiegeradius innen 3 mm, K-Faktor 0,44, Biegezugabe '+f'{BA:.2f}'.replace('.',',')+' mm',fontsize=10,ha='center',va='bottom')
ax.text(0,-25,'Biegereihenfolge: B2/B3 (Flansche) → B1 (Lasche) → B4 → B5 (Haken)\nFreischnitte 3 mm an den Flanschenden',fontsize=9,ha='center',va='top')
ax.set_xlim(-150,125); ax.set_ylim(-45,TOT+55)
fig.savefig('Alu_Halter_B_Zuschnitt.png',facecolor='white',bbox_inches='tight'); print('ok',round(TOT,1),round(2*xb,1),round(BA,2))
