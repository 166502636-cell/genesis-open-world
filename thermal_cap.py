"""Finite, well-mixed air cap. Heat only; no free surface or mass flux."""
from math import exp,expm1,isfinite
from CoolProp.CoolProp import PropsSI
import numpy as np

def activate(w,profile=None):
    if hasattr(w,'cap') or not hasattr(w,'micro'):raise ValueError('Expected V6')
    if profile is None:
        T=w.c.reference_K
        def air(k):return PropsSI(k,'T',T,'P',w.c.reference_Pa,'Air')
        profile=dict(model='thermal-cap-1',start=w.tick,depth=w.c.n*w.c.dx,
                     T0=T,rho=air('D'),cv=air('CVMASS'),k=air('L'))
    if w.tick!=profile['start']:raise ValueError('Bad activation tick')
    w.cap=profile
    validate(w)

def capacities(w):
    p=w.cap;dx=w.c.dx
    return (dx*w.w['rho_kg_m3']*w.w['cp_J_kg_K'],p['depth']*p['rho']*p['cv'],
            1/(.5*dx/w.w['k_W_m_K']+.5*p['depth']/p['k']))

def air_K(w):
    return w.cap['T0']-w.ledger.get('air_to_water_J',0.)/(capacities(w)[1]*(w.c.n*w.c.dx)**2)

def validate(w):
    p=w.cap
    if (p['model']!='thermal-cap-1' or not 0<=p['start']<=w.tick
        or not all(isfinite(p[k]) and p[k]>0 for k in ('depth','T0','rho','cv','k'))
        or not 250<air_K(w)<350):raise ValueError('Invalid air cap')

def exchange(w,top,dt):
    # Exact star network, capacities and conductance per square metre.
    cw,ca,h=capacities(w)
    air=air_K(w);delta=float((air-top).mean());mean=air-delta
    q=delta*(-expm1(-dt*h*(1/ca+1/cw)))/(1/ca+1/cw)
    updated=mean+q/cw+(top-mean)*exp(-dt*h/cw)
    return updated,q*(w.c.n*w.c.dx)**2

def diffuse(w,T):
    # Cell-centred even extension, periodic lateral directions.
    if isinstance(T,np.ndarray):lib=np
    else:import cupy as lib
    n=w.c.n
    vertical=4*lib.sin(lib.pi*lib.fft.fftfreq(2*n))**2
    op=vertical[:,None,None]+w.L[0][None,:,:]
    kernel=lib.exp(-w.w['alpha_m2_s']*w.ds*op/w.c.dx**2)
    return w.spectral(lib.concatenate((T,T[::-1]),axis=0),kernel)[:n].copy()

def summary(w):
    return dict(**w.cap,air_K=air_K(w),water_top_K=float(w.T[-1].mean()),
                transfer_W_m2_K=capacities(w)[2],air_to_water_J=w.ledger.get('air_to_water_J',0.))


