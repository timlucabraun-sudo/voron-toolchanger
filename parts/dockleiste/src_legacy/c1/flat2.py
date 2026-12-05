import numpy as np
from shapely.geometry import Polygon, box as B, Point, LineString
from shapely.ops import unary_union
import ezdxf
t=3.0; r=3.0; K=0.44; BA=np.pi/2*(r+K*t); rc=r+t/2
YW=-9.053-5.0-t/2
XC=[21.0,99.0,177.0,255.0,333.0]; XL,XR,X0,X1=-78.0,432.0,-9.0,363.0
PADSCR=[(-12.0,348.0),(12.0,348.0),(0.0,393.0)]
L_fp=491.904-(402.5+rc); L_st=(YW-rc)-(-39.5+rc); L_web=(402.5-rc)-(333.0+rc); L_arm=9.0-(YW+rc)
v=0.0; M={}
for n,Lg in (('Front',L_fp),('S1',BA),('Stufe',L_st),('S2',BA),('Steg',L_web),('S3',BA),('Arm',L_arm)): M[n]=(v,v+Lg); v+=Lg
TOT=v
vz_fp=lambda z: 491.904-z
vz_web=lambda z: M['Steg'][0]+((402.5-rc)-z)
vy_arm=lambda y: M['Arm'][0]+(y-(YW+rc))
blank=unary_union([B(XL,0,XR,M['Front'][1]),B(X0,M['Front'][1],X1,M['Steg'][1])]+[B(xc-16,M['Steg'][1],xc+16,M['Arm'][1]) for xc in XC])
cuts=[B(X0-3,M['Front'][1]-3,X0,M['Front'][1]),B(X1,M['Front'][1]-3,X1+3,M['Front'][1])]
for xc in XC: cuts+=[B(xc+16,M['Steg'][1]-3,xc+17.5,M['Steg'][1]),B(xc-17.5,M['Steg'][1]-3,xc-16,M['Steg'][1])]
blank=blank.difference(unary_union(cuts))
# hole list: (kind, x, v, params)
HL=[]
for xb in (-40.0,57.0,137.0,217.0,297.0,394.0): HL.append(('slot',xb,vz_fp(481.904),2.0,2.75))
for xb in (-68.0,422.0):
    for zb in (425.0,460.0): HL.append(('slot',xb,vz_fp(zb),2.0,2.75))
for xc in XC:
    HL.append(('slot',xc,vz_fp(417.0),11.0,1.5))
    HL.append(('circ',xc,vz_web(372.0),12.5))                # 2510 intake window D25
    for dx,zz in PADSCR: HL.append(('circ',xc+dx,vz_web(zz),1.7))
    for dx,yy in ((-9,-4.0),(9,-4.0),(0,4.0)): HL.append(('circ',xc+dx,vy_arm(yy),1.25))
def shp(h):
    if h[0]=='slot': return LineString([(h[1]-h[3],h[2]),(h[1]+h[3],h[2])]).buffer(h[4],64)
    return Point(h[1],h[2]).buffer(h[3],64)
part=blank.difference(unary_union([shp(h) for h in HL]))
bends=[('S1','90° ab',M['S1'],X0,X1),('S2','90° auf',M['S2'],X0,X1)]+[('S3','90° ab',M['S3'],xc-16,xc+16) for xc in XC]
def dxf(fn,with_bends):
    doc=ezdxf.new('R2010'); doc.units=ezdxf.units.MM; msp=doc.modelspace()
    doc.layers.add('KONTUR',color=7)
    if with_bends: doc.layers.add('BIEGELINIEN',color=1); doc.layers.add('GRAVUR',color=3)
    msp.add_lwpolyline([(x,-y) for x,y in blank.exterior.coords],close=True,dxfattribs={'layer':'KONTUR'})
    for h in HL:
        if h[0]=='slot':
            xc,vc,half,rr=h[1],h[2],h[3],h[4]
            msp.add_lwpolyline([(xc-half,-vc+rr,0,0,1),(xc-half,-vc-rr,0,0,0),(xc+half,-vc-rr,0,0,1),(xc+half,-vc+rr,0,0,0)],format='xyseb',close=True,dxfattribs={'layer':'KONTUR'})
        else: msp.add_circle((h[1],-h[2]),h[3],dxfattribs={'layer':'KONTUR'})
    if with_bends:
        for n,txt,(v0,v1),xa,xb in bends: msp.add_line((xa,-(v0+v1)/2),(xb,-(v0+v1)/2),dxfattribs={'layer':'BIEGELINIEN'})
        for i,xc in enumerate(XC): msp.add_text(f'T{i}',height=9.4,dxfattribs={'layer':'GRAVUR'}).set_placement((xc,-vz_fp(444.0)),align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
    doc.saveas(fn)
if __name__=='__main__':
    print('Abwicklung: Front %.3f S1 %.3f Stufe %.3f S2 %.3f Steg %.3f S3 %.3f Arm %.3f -> %.3f'%(L_fp,BA,L_st,BA,L_web,BA,L_arm,TOT))
    print('Biegelinien (Mitte) ab Oberkante: S1 %.2f  S2 %.2f  S3 %.2f'%tuple(sum(M[k])/2 for k in ('S1','S2','S3')))
    print('Zuschnitt %.1f x %.2f, Teilfläche %.0f cm2'%(XR-XL,TOT,part.area/100))
    dxf('Dockleiste_Abwicklung.dxf',False); dxf('Dockleiste_Abwicklung_mit_Biegelinien.dxf',True)
    # clamp plate flow blocker, 2 mm
    doc=ezdxf.new('R2010'); doc.units=ezdxf.units.MM; msp=doc.modelspace(); doc.layers.add('KONTUR',color=7)
    w,h,rr=26.0,10.0,1.0
    msp.add_lwpolyline([(rr,0,0,0,0),(w-rr,0,0,0,0.41421356),(w,rr,0,0,0),(w,h-rr,0,0,0.41421356),(w-rr,h,0,0,0),(rr,h,0,0,0.41421356),(0,h-rr,0,0,0),(0,rr,0,0,0.41421356)],format='xyseb',close=True,dxfattribs={'layer':'KONTUR'})
    for x in (4.0,22.0): msp.add_circle((x,5.0),1.7,dxfattribs={'layer':'KONTUR'})
    doc.saveas('Klemmplatte_FlowBlocker_2mm.dxf'); print('ok')
