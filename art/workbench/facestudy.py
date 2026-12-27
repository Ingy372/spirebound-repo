#!/usr/bin/env python3
"""The face study behind art/FACE_RULES.md: Tibia's human looks with everything but the face taken away, all four
sides. Each look is coloured twice; what changes is hair or cloth, what stays warm is skin.
Prints a letter grid of a few heads and writes .local/review/face_study/faces_only.png (Tibia's sprites: local only).
  python art/workbench/facestudy.py
"""
import sys;sys.path[:0]=['art/workbench','tools']
import numpy as np, construct as C
from PIL import Image, ImageDraw
import pickle
LOOKS=dict([(128,'citizen m'),(129,'hunter m'),(130,'mage m'),(131,'knight m'),(132,'noble m'),(133,'summoner m'),(134,'warrior m'),(143,'barbarian m'),(144,'druid m'),(145,'wizard m'),(146,'oriental m'),(151,'pirate m'),(152,'assassin m'),(153,'beggar m'),(154,'shaman m'),(136,'citizen f'),(137,'hunter f'),(138,'mage f'),(139,'knight f'),(140,'noble f'),(141,'summoner f'),(142,'warrior f'),(147,'barbarian f'),(148,'druid f'),(149,'wizard f'),(150,'oriental f'),(155,'pirate f'),(158,'shaman f'),(157,'beggar f')])
base=(95,69,114,114); 
def fr(i,c,v,f=0): 
    t=C.tibia_look(i,colours=c); return np.asarray(t.frames[v][f]).astype(int)
out={}
for i,n in LOOKS.items():
    try:
        for v in 'ESNW':
            a=fr(i,base,v); h=fr(i,(0,)+base[1:],v); h2=fr(i,(94,)+base[1:],v); b=fr(i,(95,10,10,10),v)
            k=np.full(a.shape[:2],'.')
            op=a[...,3]>0; L=.299*a[...,0]+.587*a[...,1]+.114*a[...,2]
            hd=((a!=h).any(-1)|(a!=h2).any(-1))&op; bd=(a!=b).any(-1)&op
            r,g,bl=a[...,0],a[...,1],a[...,2]
            sk=op&~hd&~bd&(r>g)&(g>bl)&(L>45)&(r-bl>20)
            k[op]='x'; k[op&(L<=45)]='#'; k[sk]='s'; k[bd]='b'; k[hd]='h'
            out[i,v]=(a.astype(np.uint8),k)
    except Exception as e: print(i,n,repr(e)[:100])
pickle.dump((LOOKS,out),open('.local/review/face_study/facelab.pkl','wb'))
def grid(i,v):
    a,k=out[i,v]; ys,xs=np.nonzero(k!='.'); y0=ys.min()
    tones=sorted({tuple(p[:3]) for p in a[k=='s']},key=lambda c:sum(c))
    s=[]
    for y in range(y0,min(y0+15,k.shape[0])):
        s.append(''.join(str(min(9,tones.index(tuple(a[y,x,:3])))) if k[y,x]=='s' else k[y,x] for x in range(xs.min(),xs.max()+1)))
    return s
for i in (128,131,134,136,142,132):
    print('==',i,LOOKS[i])
    gs=[grid(i,v) for v in 'ESNW']
    for r in range(15): print('   '.join((g[r] if r<len(g) else '').ljust(26) for g in gs))
Z=8
have=[i for i in LOOKS if (i,'S') in out]
W=Image.new('RGB',(4*2*170+60,len(have)*180),(128,128,128)); d=ImageDraw.Draw(W)
for r,i in enumerate(have):
    d.text((2,r*180+4),f'{i}\n{LOOKS[i]}',fill='white')
    for c,v in enumerate('ESNW'):
        a,k=out[i,v]; ys,xs=np.nonzero(k!='.')
        hy,hx=np.nonzero(k=='h'); 
        cx=int(np.median(hx)) if len(hx) else int(xs.mean()); y0=max(0,ys.min()-1); x0=max(0,min(a.shape[1]-20,cx-10))
        im=Image.new('RGBA',(a.shape[1],a.shape[0]),(128,128,128,255)); im.alpha_composite(Image.fromarray(a))
        W.paste(im.crop((x0,y0,x0+20,y0+20)).resize((160,160),0).convert('RGB'),(60+c*340,r*180+10))
        f=np.full(a.shape,128,np.uint8); f[k=='s']=a[k=='s']; f[k=='#']=a[k=='#']
        near=np.zeros(k.shape,bool)
        W.paste(Image.fromarray(f[...,:3]).crop((x0,y0,x0+20,y0+20)).resize((160,160),0),(60+c*340+165,r*180+10))
W.save('.local/review/face_study/faces_only.png'); print(W.size,len(have))
