import sys,numpy as np
from PIL import Image
P=[(452,714,492,729),(585,719,620,729),(515,733,585,740)]   # left and right of the label, the front band; off label and rim
def L(a):
    c=a/255.0; c=np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4); Y=c@[0.2126,0.7152,0.0722]
    return np.where(Y>0.008856,116*np.cbrt(Y)-16,903.3*Y)
for n,p in zip(sys.argv[1].split(','),sys.argv[2:]):
    a=np.asarray(Image.open(p).convert('RGB'),float); ox,oy=(int(v) for v in (sys.argv[-1].split(',') if 0 else (0,0)))
    vals=[L(a[y0:y1,x0:x1].reshape(-1,3)) for x0,y0,x1,y1 in P]
    print(n,'pooled median L*',round(float(np.median(np.concatenate(vals))),1),'| patches',[round(float(np.median(v)),1) for v in vals])
