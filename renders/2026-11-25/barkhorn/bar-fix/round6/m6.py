# usage: m6.py IMG [diffout.png]  (crop images are 1100x250 from (0,650); full frames 1600x900)
import sys,numpy as np; from PIL import Image
REF=sys.argv[3] if len(sys.argv)>3 else "/home/user/earf/renders/2026-11-25/barkhorn/bar-fix/fixed9.png"
def L(a):
    c=a/255.0; c=np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4); Y=c@[0.2126,0.7152,0.0722]; return np.where(Y>0.008856,116*np.cbrt(Y)-16,903.3*Y)
a=np.asarray(Image.open(sys.argv[1]).convert('RGB'),float); ox,oy=(0,650) if a.shape[1]<1600 else (0,0)
r=np.asarray(Image.open(REF).convert("RGB"),float); r=r if r.shape==a.shape else r[oy:oy+a.shape[0],ox:ox+a.shape[1]]
La,Lr=L(a),L(r)
def box(M,x0,y0,x1,y1): v=M[y0-oy:y1-oy,x0-ox:x1-ox]; return f'{np.median(v):.1f} / p95 {np.percentile(v,95):.0f}'
P=[(452,714,492,729),(585,719,620,729),(515,733,585,740)]
vin=np.median(np.concatenate([La[y0-oy:y1-oy,x0-ox:x1-ox].ravel() for x0,y0,x1,y1 in P]))
print('throw-left box (106,767,222,850): ref',box(Lr,106,767,222,850),'| new',box(La,106,767,222,850))
print('zinc right (700,820,1000,900): ref',box(Lr,700,820,1000,900),'| new',box(La,700,820,1000,900))
print(f'record {vin:.1f} | plinth top {np.median(La[735-oy:765-oy,680-ox:780-ox]):.1f} | label255 {int((a[708-oy:728-oy,500-ox:570-ox].max(-1)>=255).sum())} | red {a[760-oy:800-oy,560-ox:760-ox].reshape(-1,3).mean(0).round(1)} ref {r[760-oy:800-oy,560-ox:760-ox].reshape(-1,3).mean(0).round(1)}')
d=np.abs(La-Lr); allow=np.zeros(d.shape,bool)
for x0,y0,x1,y1 in [(330,755,445,900),(940,690,1075,900),(420,680,800,800)]:   # removed 45 mm glass, moved 30 mm drink (old and new), record/plinth
    allow[max(0,y0-oy):y1-oy,max(0,x0-ox):x1-ox]=True
from scipy.ndimage import label
for t in (3,10):
    m=(d>t)&~allow; lab,n=label(m); sz=np.bincount(lab.ravel())[1:]; big=sz[sz>=25]
    print(f'outside allowed: |dL*|>{t}: {int(m.sum())} px; in blobs >=25 px: {int(big.sum())} px ({len(big)} blobs, largest {int(sz.max()) if len(sz) else 0})')
if len(sys.argv)>2:
    g=(Lr/100*255*0.35)[...,None].repeat(3,-1); g[d>3]=[255,200,0]; g[d>10]=[255,40,40]
    import PIL.ImageDraw as D; im=Image.fromarray(g.astype(np.uint8)); dr=D.Draw(im)
    for x0,y0,x1,y1 in [(330,755,445,900),(940,690,1075,900),(420,680,800,800)]: dr.rectangle([x0-ox,y0-oy,x1-ox,y1-oy],outline=(0,200,255))
    im.save(sys.argv[2])
