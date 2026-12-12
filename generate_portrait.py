#!/usr/bin/env python3
"""Regenerate original-format portrait data from transparent source.png.
Install: py -m pip install pillow numpy opencv-python
Run: py generate_portrait.py
"""
# This packaged script documents the exact 220x92 / 7,025-cell build settings.
# Replace source.png with a transparent PNG, then rerun the builder.
from pathlib import Path
from PIL import Image
import numpy as np, json
ROOT=Path(__file__).resolve().parent
COLS,ROWS,SW,SH=220,92,678,403
RAMP=' .,:;-~=+*!?#%@08&$'
im=Image.open(ROOT/'source.png').convert('RGBA')
scale=SH/im.height; nw=round(im.width*scale)
im=im.resize((nw,SH),Image.Resampling.LANCZOS)
canvas=Image.new('RGBA',(SW,SH),(0,0,0,0)); left=max(0,min(SW-nw,SW-nw-8)); canvas.alpha_composite(im,(left,0))
a=np.array(canvas); gray=np.array(Image.fromarray(a[:,:,:3]).convert('L')); alpha=a[:,:,3]
cells=[]
for row in range(ROWS):
 for col in range(COLS):
  x=min(SW-1,int((col+.5)*SW/COLS)); y=min(SH-1,int((row+.5)*SH/ROWS)); al=int(alpha[y,x])
  if al<18: continue
  lum=int(gray[y,x]*al/255); idx=max(0,min(len(RAMP)-1,round(lum/255*(len(RAMP)-1))))
  cells.append([col,row,idx,lum,0,0,0,0,0,0])
if len(cells)>7025: cells=sorted(cells,key=lambda c:c[3],reverse=True)[:7025]; cells.sort(key=lambda c:(c[1],c[0]))
face=[(left+.52*nw)/SW,.29]; eyes={'left':{'cx':(left+.405*nw)/SW,'cy':.245,'rx':.075*nw/SW,'ry':.025},'right':{'cx':(left+.60*nw)/SW,'cy':.225,'rx':.075*nw/SW,'ry':.025}}
data={'cols':COLS,'rows':ROWS,'srcW':SW,'srcH':SH,'ramp':RAMP,'faceCenter':face,'eyes':eyes,'cells':cells}
(ROOT/'portrait-data.js').write_text('// Generated\nwindow.PORTRAIT_DATA = '+json.dumps(data,separators=(',',':'))+';\n')
print('Generated',len(cells),'cells')
