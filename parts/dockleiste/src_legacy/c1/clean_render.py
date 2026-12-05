import sys; sys.path.insert(0,'/home/claude/dock'); sys.path.insert(0,'/home/claude/alu'); sys.path.insert(0,'.')
from geo import *
from alu import rd, mv
from render import Scene
L=lambda k: rd(f'brep2/{k}.brep')
XC=[21,99,177,255,333]
light=fuse(*[slotY(xc,417.0,-40.6,2.6,1.5,11.0) for xc in XC])
S=Scene(1400,900)
for k in ('holm','senkrecht_links','senkrecht_rechts','seitenholm_links','seitenholm_rechts'): S.add(L(k),(0.78,0.80,0.84))
S.add(L('leiste'),(0.15,0.15,0.17)); S.add(L('beschriftung'),(0.82,0.83,0.85),edges=False); S.add(light,(0.8,0.92,1.0),edges=False)
S.add(L('pad'),(0.86,0.36,0.12)); S.add(L('schrauben'),(0.08,0.08,0.09)); S.add(L('pad_schrauben'),(0.08,0.08,0.09))
for k in ('fb_strip','fb_clamp','fb_adj_screw','fb_clamp_screws','stifte'): S.add(L(k),(0.62,0.64,0.68))
S.cam((177,-20,410),(177-430,-760,600),(0,0,1),255); S.save('_clean_front.png'); print('ok')
