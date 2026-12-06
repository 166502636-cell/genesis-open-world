import numpy as np
from functools import lru_cache
from scipy.linalg import eigh_tridiagonal
def activate(w,f):
    assert w.tick==w.layers['start'] and len(set(w.layers['temperature']))==1
    w.layers=dict(start=w.tick,temperature=[w.layers['temperature'][0]]*len(f),fractions=f)
@lru_cache(8)
def matrix(n,f,dx,h,wc,ac,kw,ka,dt):
    dz=np.r_[np.full(n,dx),np.array(f)*h]
    c=dz*np.repeat([wc,ac],[n,len(f)])
    r=dz/np.repeat([kw,ka],[n,len(f)])
    g=2/(r[1:]+r[:-1])
    l,v=eigh_tridiagonal(-(np.r_[0,g]+np.r_[g,0])/c,g/np.sqrt(c[1:]*c[:-1]))
    l[-1]=0
    p=((v*np.exp(l*dt))@v.T)*np.sqrt(c[None,:]/c[:,None])
    assert abs(p.sum(1)-1).max()<1e-9
    return p,c
