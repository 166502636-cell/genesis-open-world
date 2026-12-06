import graded
"""Exact coupled vertical conduction for horizontal means; lateral modes stay in water."""
import numpy as np
from cap_column import propagator

def activate(w,start=None):
    from thermal_cap import air_K
    if hasattr(w,'layers') or (start is not None and w.tick!=start):raise ValueError('Bad activation')
    w.layers=dict(start=w.tick,temperature=[air_K(w)]*8)
    validate(w)

def validate(w):
    from thermal_cap import air_K
    s=w.layers;t=np.asarray(s['temperature'])
    f=np.asarray(s.get('fractions',[.125]*8))
    if (f.ndim!=1 or not np.all(f>0) or abs(f.sum()-1)>1e-12 or not 0<=s['start']<=w.tick or t.shape!=f.shape or not np.all((t>250)&(t<350))
        or abs(t@f-air_K(w))>1e-8):raise ValueError('Invalid air profile or ledger')

def diffuse(w,T):
    import thermal_cap
    c=w.c;p=w.cap;n=c.n
    wc=w.w['rho_kg_m3']*w.w['cp_J_kg_K'];ac=p['rho']*p['cv']
    f=w.layers.get("fractions")
    P,C=(graded.matrix if f else propagator)(n,tuple(f) if f else 8,c.dx,p['depth'],wc,ac,w.w['k_W_m_K'],p['k'],w.ds)
    mean=T.mean(axis=(1,2))
    host=mean if isinstance(mean,np.ndarray) else mean.get()
    old=np.r_[host,w.layers['temperature']]-c.reference_K
    new=P@old
    heat=float(C[n:]@(old[n:]-new[n:]))*(n*c.dx)**2
    # Preserve total energy down to round-off by tracking heat leaving the gas.
    w.ledger['air_to_water_J']=w.ledger.get('air_to_water_J',0.)+heat
    w.layers=dict(w.layers,temperature=(new[n:]+c.reference_K).tolist())
    validate(w)
    residual=thermal_cap.diffuse(w,T-mean[:,None,None])
    # Horizontally mixed gas: damp zero-mean surface variations without changing net exchange.
    h=1/(.5*c.dx/w.w['k_W_m_K']+.5*p['depth']*(f[0] if f else .125)/p['k'])
    residual[-1]*=float(np.exp(-w.ds*h/C[0]))
    residual-=residual.mean(axis=(1,2))[:,None,None]
    if not isinstance(mean,np.ndarray):
        import cupy
        new=cupy.asarray(new)
    return residual+(new[:n]+c.reference_K)[:,None,None]

