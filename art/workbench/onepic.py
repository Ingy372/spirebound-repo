#!/usr/bin/env python3
"""The one-picture check (2026-12-26, after Jay asked "are we sticking to the art rule guidelines?"): runs the angle
check and the construction study on a single east picture, and measures how far the figure leans, beside Tibia's looks.

  python art/workbench/onepic.py <east picture> <tibia look id> [<id> ...]

Prints the findings and writes .local/review/tools/onepic/<name>.png. Tibia's upright figures lean about 45 degrees
(axis 130 to 150 here); 90 is straight up, which reads as another game. Information for the artist, never a pass mark.
"""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/"art/workbench"),str(ROOT/"tools")]
import numpy as np, construct as C
from PIL import Image,ImageDraw,ImageFont
if len(sys.argv)<3: raise SystemExit(__doc__)
P=Path(sys.argv[1]); NAME=P.parent.name+"_"+P.stem
J=[(NAME,P,[int(x) for x in sys.argv[2:]])]
def one(label,im): return C.Look(label,{d:[im]*9 for d in C.DIRS},(0,0),label,False)
def axis(a):
    ys,xs=np.nonzero(a[...,3]>0); c=np.cov(np.stack([xs,ys])); w,v=np.linalg.eigh(c); x,y=v[:,1]
    t=np.degrees(np.arctan2(-y,x))%180
    return round(t), round((w[1]/w[0])**.5,2)
cells=[]
for n,p,refs in J:
    try: im=np.array(Image.open(p).convert("RGBA"))
    except Exception as e: print("MISSING",n,e); continue
    im=C._canvas([im],64)[0]; o=one(n,im); so=C.study(o); ao=C.angle_study(o)
    print(f"\n### {n}  axis {axis(im)} (90 upright, 0 level; stretch)"); row=[(n,im)]
    for r in refs:
        t=C.tibia_look(r); ti=t.frames["E"][0]; tl=one(f"tibia{r}",ti); st=C.study(tl); at=C.angle_study(tl); row.append((f"Tibia {r}",ti))
        print(f"-- Tibia {r} axis {axis(ti)}")
        for w,x in sorted(C.angle_differences(ao,at),key=lambda q:-q[0]):
            if "facing E" in x or "facing" not in x: print(f"  angle [{w:.1f}] {x[:190]}")
        for w,x in [q for q in C.differences(so,st) if "facing E" in q[1]][:5]: print(f"  compare [{w:.1f}] {x[:190]}")
    cells.append(row)
F=ImageFont.truetype("arial.ttf",14); row=cells[0]; W=Image.new("RGB",(200*len(row),220),(40,40,46)); d=ImageDraw.Draw(W)
for j,(n,a) in enumerate(row):
    g=Image.new("RGBA",(a.shape[1],a.shape[0]),(128,128,128,255)); g.alpha_composite(Image.fromarray(a)); W.paste(g.convert("RGB").resize((192,192),0),(j*200,24)); d.text((j*200+3,4),n[-26:],font=F,fill="white")
O=ROOT/".local/review/tools/onepic"; O.mkdir(parents=True,exist_ok=True); W.save(O/(NAME+".png")); print("wrote",O/(NAME+".png"))
