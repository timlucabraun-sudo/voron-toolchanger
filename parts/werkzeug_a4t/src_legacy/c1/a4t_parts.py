import sys; sys.path.insert(0,'/home/claude/dock'); sys.path.insert(0,'/home/claude/scripts')
from geo import *
import common
from flat import load
from mate import tshape
A='/home/claude/ext/A4T/CAD/'
R2='/home/claude/dl/a4t/repo/CAD/'
files={'cowl':A+'Cowlings/A4T Cowling - Revo-Voron - G2-Orbiter spacing [cw2-tap].step',
       'heduct':R2+'Hotend Fan Ducts/A4T HE Duct - Revo-Voron.step',
       'led':R2+'LED Holder + Filter/A4T LED Carrier.step',
       'filter':R2+'LED Holder + Filter/A4T LED Filter[opaque].step'}
for k,f in files.items():
    try:
        L=load(f)
        for p,s,c in L: print(k,p[-1][:50],'cad bbox',[round(v,1) for v in bbox(s)],' local',[round(v,1) for v in bbox(tshape(s,common.Rc,common.tc))])
    except Exception as e: print(k,'ERR',e)
