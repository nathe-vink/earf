import sys, numpy as np
from scipy.ndimage import gaussian_filter as G
Y=lambda a:a@[.2126,.7152,.0722]
sl=(slice(130,320),slice(30,170))     # W2's plain wall below the rail, in the crop
for n in sys.argv[1:]:
    y=Y(np.load(n+'.npy').astype(float)); r=G(y,6)/G(y,60)
    print(n,'blotch std %.3f'%r[sl].std(),'mean level %.3g'%y[sl].mean())
