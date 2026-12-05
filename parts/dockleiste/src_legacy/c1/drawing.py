import sys; sys.path.insert(0,'/home/claude/alu'); sys.path.insert(0,'.')
import numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP, Rectangle
from shapely.geometry import Polygon
from alu import sheet_path
import flat2 as F
from PIL import Image
mm=1/25.4
fig=plt.figure(figsize=(420*mm,297*mm)); ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,420); ax.set_ylim(0,297); ax.axis('off')
LW=0.35
ax.add_patch(Rectangle((10,10),400,277,fill=False,lw=0.7))
def txt(x,y,s,fs=7,**kw): ax.text(x,y,s,fontsize=fs,**kw)
def dimh(x0,x1,y,s,fs=6.5,ext0=None,ext1=None):
    ax.annotate('',xy=(x0,y),xytext=(x1,y),arrowprops=dict(arrowstyle='<|-|>',lw=0.3,color='k',mutation_scale=5))
    if ext0 is not None: ax.plot([x0,x0],[ext0,y],lw=0.2,color='k')
    if ext1 is not None: ax.plot([x1,x1],[ext1,y],lw=0.2,color='k')
    ax.text((x0+x1)/2,y+0.8,s,fontsize=fs,ha='center',va='bottom')
def dimv(x,y0,y1,s,fs=6.5,ext0=None,ext1=None,side='l'):
    ax.annotate('',xy=(x,y0),xytext=(x,y1),arrowprops=dict(arrowstyle='<|-|>',lw=0.3,color='k',mutation_scale=5))
    if ext0 is not None: ax.plot([ext0,x],[y0,y0],lw=0.2,color='k')
    if ext1 is not None: ax.plot([ext1,x],[y1,y1],lw=0.2,color='k')
    ax.text(x+(-0.8 if side=='l' else 0.8),(y0+y1)/2,s,fontsize=fs,ha='right' if side=='l' else 'left',va='center',rotation=90)
# ---------------- flat pattern 1:2
S=0.5; OX,OY=22-F.XL*S,272          # paper x = OX + X*S, paper y = OY - v*S
P=lambda x,v:(OX+x*S,OY-v*S)
def ring(coords,**kw): ax.add_patch(MP(np.array([P(x,v) for x,v in coords]),closed=True,**kw))
ring(F.blank.exterior.coords,fc=(0.93,0.94,0.96),ec='k',lw=LW)
for h in F.HL:
    g=F.shp(h); ring(g.exterior.coords,fc='white',ec='k',lw=0.25)
for n,tx,(v0,v1),xa,xb in F.bends:
    vm=(v0+v1)/2; (a,b),(c,d)=P(xa,vm),P(xb,vm); ax.plot([a,c],[b,d],ls=(0,(6,2,1,2)),lw=0.35,color=(0.75,0,0))
for nm,lab in (('S1','S1  90° ab'),('S2','S2  90° auf')):
    x,y=P(F.X1,sum(F.M[nm])/2); txt(x+1.5,y,lab,6.5,va='center',color=(0.7,0,0))
x,y=P(F.XC[-1]+16,sum(F.M['S3'])/2); txt(x+1.5,y,'S3  90° ab (5×)',6.5,va='center',color=(0.7,0,0))
for i,xc in enumerate(F.XC):
    x,y=P(xc,F.vz_fp(444.0)); txt(x,y,f'T{i}',6.5,ha='center',va='center',color='0.45',style='italic')
a,_=P(F.XL,0); b,_=P(F.XR,0); _,yb=P(0,F.TOT)
dimh(a,b,yb-7,'510,0',ext0=yb,ext1=yb)
xr,_=P(F.XR,0); _,yt=P(0,0)
dimv(xr+18,yb,yt,'200,8',side='r',ext0=xr+1,ext1=xr+1)
for nm,dx in (('S1',8),('S2',13)):
    _,ym=P(0,sum(F.M[nm])/2); dimv(xr+dx,ym,yt,'%.2f'%(sum(F.M[nm])/2).replace('.',',') if False else ('%.2f'%(sum(F.M[nm])/2)).replace('.',','),fs=5.5,side='r',ext1=xr+1)
_,y3=P(0,sum(F.M['S3'])/2); xa3,_=P(F.XC[-1]+16,0)
xa,_=P(F.XL,0); xw,_=P(F.X0,0); _,yw=P(0,F.M['Front'][1]); dimh(xa,xw,yw-4,'69,0',fs=5.5,ext0=yw)
x1,_=P(F.XC[0],0); x2,_=P(F.XC[1],0); dimh(x1,x2,yb-2.5,'78 (Teilung)',fs=5.5,ext0=yb,ext1=yb)
xa,_=P(F.XL,0); dimh(xa,x1,yb-2.5,'99,0',fs=5.5,ext1=yb)
txt(22,280,'Abwicklung (Ansicht Sichtseite = Vorderseite Frontplatte)   M 1:2   –   Referenz, maßgeblich ist die STEP-Datei',8,fontweight='bold')
# ---------------- section 1:1 at a head
SX,SY=355+41,0        # paper x = SX + Y ; paper y = Z - 240
Q=lambda y,z:(SX+y,z-238)
sec=Polygon(sheet_path([(-39.5,491.904),(-39.5,402.5),(-15.553,402.5),(-15.553,333.0),(9.0,333.0)],3.0,3.0,n=24))
ax.add_patch(MP(np.array([Q(y,z) for y,z in sec.exterior.coords]),closed=True,fc=(0.25,0.25,0.28),ec='k',lw=0.3))
txt(305,272,'Schnitt durch einen Platz   M 1:1',8,fontweight='bold')
# dims section
xa,ya=Q(-38,491.904); xb,_=Q(-14.053,491.904); dimh(xa,xb,ya+6,'23,95 ±0,2 *',fs=6,ext0=ya,ext1=Q(0,404)[1])
xa,_=Q(-41,0); dimh(xa,xb,ya+12,'26,95',fs=6,ext0=ya,ext1=Q(0,404)[1])
xc_,yc_=Q(9.0,331.5); dimh(xb,xc_,yc_-6,'23,05',fs=6,ext0=Q(0,337)[1],ext1=yc_)
x0_,y0_=Q(-41,491.904); _,y1_=Q(0,401.0); dimv(x0_-6,y1_,y0_,'90,90',ext0=x0_,ext1=x0_)
_,y2_=Q(0,331.5); dimv(x0_-6,y2_,y1_,'69,50',ext0=Q(-17,0)[0],ext1=None)
dimv(x0_-13,y2_,y0_,'160,40',ext0=Q(-17,0)[0])
for (y,z),lab in (((-39.5,402.5),'S1'),((-15.553,402.5),'S2'),((-15.553,333.0),'S3')):
    x,yy=Q(y,z); ax.plot(x,yy,'o',ms=7,mfc=(1,0.85,0.3),mec='k',mew=0.4); txt(x,yy,lab,5,ha='center',va='center',fontweight='bold')
txt(Q(-12,452)[0],Q(0,452)[1],'t = 3,0\nalle Biegungen 90°\nr innen = 3',6.5,va='center')
txt(Q(-12,372)[0],Q(0,372)[1],'Steg: 1× Ø25 (Lüfter)\n3× Ø3,4 je Platz',6,va='center')
txt(Q(-12,345)[0],Q(0,346)[1],'Arm: 3× M3',6,va='center')
txt(Q(-36,470)[0],Q(0,470)[1],'Frontplatte',6,rotation=90,va='center',ha='center',color='w')
txt(305,96,'* Funktionsmaß: Rückseite Frontplatte → Rückseite Steg\n  (bestimmt die Dock-Position)',6)
# ---------------- 3D inset
im=Image.open('_clean_front.png').convert('RGB'); w,h=im.size; im=im.crop((int(w*0.12),int(h*0.18),int(w*0.88),int(h*0.82)))
ax.imshow(np.asarray(im),extent=(232,302,72,118),aspect='auto',zorder=1)
txt(232,119.5,'Einbaulage (Vorderansicht)',6.5)
# ---------------- notes
notes=['Anmerkungen',
'1  Werkstoff: EN AW-5754 (AlMg3) H22/H111, alternativ EN AW-5052 H32.  Blechdicke 3,0 mm.',
'2  Alle Biegungen 90°, Innenradius 3 mm. Werkstatt-Standardradius 2,5–4 mm zulässig;',
'    Abwicklung dann aus STEP mit eigenem K-Faktor neu rechnen (hier K 0,44, BA 6,79).',
'3  Maßgeblich: Dockleiste_Biegeteil.step. DXF-Abwicklung nur Referenz; Biegelinien ab',
'    Oberkante (Mitte Biegezone): S1 88,30 · S2 110,03 · S3 177,32.',
'4  Funktionsmaß 23,95 ±0,2. Lochbilder im Steg je Platz zueinander ±0,1; Teilung 78,0.',
'5  Bohrungen: 5× Ø25 (Fenster 2510-Lüfter) · 15× Ø3,4 · 15× Gewinde M3 in den Armen',
'    (Kernloch Ø2,5; bei Gewindeformen anpassen) · 10× Langloch 5,5×9,5 · 5× Schlitz 25×3.',
'6  Allgemeintoleranzen ISO 2768-mK, Biegewinkel ±1°, Schnittqualität DIN EN ISO 9013.',
'7  Oberfläche: schwarz eloxiert (E6/C35) oder pulverbeschichtet schwarz matt;',
'    Gewinde M3 maskieren. Sichtseite = Vorderseite Frontplatte (kratzfrei).',
'8  Optional: Lasergravur „T0“ … „T4“ auf Sichtseite, Schrifthöhe 9,4 mm (DXF-Layer GRAVUR).',
'9  Kantfolge (Vorschlag): S3 (5 Arme, ein Hub) → S2 → S1. S1 = Z-Kantung, 21 mm Innen-',
'    abstand zum Steg, Steg hängt 65 mm: schmale Matrize nötig – Machbarkeit bitte bestätigen.',
'10 Entgraten, Kanten gebrochen.']
for i,l in enumerate(notes): txt(16,154-i*5.6,l,7.2 if i else 8.5,fontweight='bold' if i==0 else 'normal',family='DejaVu Sans')
# ---------------- title block
tb=[(230,60,410,60),(230,10,230,60)]
ax.add_patch(Rectangle((230,10),180,50,fill=False,lw=0.6))
rows=[('Benennung','Dockleiste T0–T4 (Biegeteil)  Rev. C'),('Projekt','Voron 2.4 350 – Toolchanger, Docks'),('Werkstoff','EN AW-5754 (AlMg3), t = 3,0 mm'),
      ('Zuschnitt / Masse','510,0 × 200,8 mm  /  ≈ 0,62 kg'),('Stückzahl','1'),('Maßstab','Abwicklung 1:2 · Schnitt 1:1'),('Dateien','Dockleiste_Biegeteil.step, Dockleiste_Abwicklung.dxf'),
      ('Datum / Name','29.11.2026 / Tim    Rev. C: Stifte nur im Pad, Lüfterfenster Ø25')]
for i,(k,v_) in enumerate(rows):
    y=60-(i+1)*6.25; ax.plot([230,410],[y,y],lw=0.25,color='k'); txt(232,y+2,k,6.2,color='0.35'); txt(268,y+2,v_,7)
ax.plot([266,266],[10,60],lw=0.25,color='k')
fig.savefig('Dockleiste_Zeichnung.pdf'); fig.savefig('_zeichnung.png',dpi=110); print('ok')
