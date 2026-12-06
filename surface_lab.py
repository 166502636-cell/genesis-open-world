"""Read-only surface diagnostics. No ambient humidity inferred."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from functools import lru_cache
from CoolProp.CoolProp import PropsSI
from scipy.optimize import brentq

names='rho_w cp_w k_w mu_w beta_w rho_a cv_a cp_a k_a mu_a p_sat latent sigma rho_v cp_v'.split()
def direct(T,P):
    def get(key,fluid='Water',q=None):
        return PropsSI(key,'T',T,'P' if q is None else 'Q',P if q is None else q,fluid)
    return [get(k) for k in ('D','C','L','V','ISOBARIC_EXPANSION_COEFFICIENT')]+[
        get(k,'Air') for k in ('D','CVMASS','C','L','V')]+[
        get('P',q=0),get('H',q=1)-get('H',q=0),get('I',q=0),get('D',q=1),get('C',q=1)]

def activate(w):
    if hasattr(w,'surface_lab'):raise ValueError('Already enabled')
    grid=np.linspace(w.c.reference_K-5,w.c.reference_K+5,41)
    w.surface_lab=dict(start=w.tick,pressure=w.c.reference_Pa,keys=names,
        T=grid.tolist(),table=[direct(float(t),w.c.reference_Pa) for t in grid])
    validate(w)
def validate(w):
    p=w.surface_lab;v=np.array(p['table'])
    if (p['keys']!=names or p['pressure']!=w.c.reference_Pa or not 0<=p['start']<=w.tick
        or v.shape!=(41,15) or not np.all(np.isfinite(v)&(v>0))
        or not np.array_equal(p['T'],np.linspace(w.c.reference_K-5,w.c.reference_K+5,41))
        or not np.all(np.diff(v[:,10])>0)):raise ValueError('Invalid material data')

@lru_cache(4)
def curve(t,rows):return PchipInterpolator(t,np.array(rows),axis=0,extrapolate=False)
def at(p,T):
    v=curve(tuple(p['T']),tuple(map(tuple,p['table'])))(T)
    if not np.isfinite(v).all():raise ValueError('Outside surface calibration')
    return dict(zip(names,np.moveaxis(v,-1,0)))
R=461.52
def vapor(p,T,rh):
    if rh<0:raise ValueError('Negative humidity')
    pv=rh*at(p,T)['p_sat']
    if pv>=p['pressure']:raise ValueError('Outside dilute gas model')
    return pv/(R*T)
def dew(p,pv):
    lo,hi=p['T'][0],p['T'][-1]
    if not at(p,lo)['p_sat']<=pv<=at(p,hi)['p_sat']:return None
    return brentq(lambda t:at(p,t)['p_sat']-pv,lo,hi)
def transfer(p,T,Ta,mass,H,liquid,dt,rate):
    # Lumped hypothetical exchange per m². Constant thermal capacity in a step.
    if min(H,liquid,dt)<=0 or min(mass,rate)<0:raise ValueError('Bad state')
    a=at(p,T);target=a['p_sat']*H/(R*Ta)
    dm=(target-mass)*(-np.expm1(-dt*rate/H))
    dm=np.clip(dm,-mass,liquid)
    energy=dm*a['latent']
    return np.array([T-energy/(liquid*a['cp_w']),mass+dm,liquid-dm,energy])
def flags(x):
    return dict(nonfinite=not np.isfinite(list(x.values())).all(),
        material_range=x['min_K']<x['lo'] or x['max_K']>x['hi'],
        heat_drift=abs(x['energy_error_K'])>1e-9,
        air_drift=abs(x['air_residual_K'])>1e-8,
        optical_drift=abs(x['optical_residual_J'])>max(1e-20,abs(x['incident_J'])*1e-10))
def summary(w,err):
    from thermal_cap import air_K
    p=w.surface_lab;t=float(w.T[-1].mean());a=at(p,t);l=w.ledger
    x=dict(min_K=float(w.T.min()),max_K=float(w.T.max()),lo=p['T'][0],hi=p['T'][-1],
           energy_error_K=float(err),air_residual_K=float(np.dot(w.layers['fractions'],w.layers['temperature'])-air_K(w)),
           optical_residual_J=l['incident_J']-l['exit_J']-l['light_J']-l.get('reflected_J',0.),incident_J=l['incident_J'])
    return dict(properties=a,flags=flags(x),checks=x,ambient_RH=None,
        saturation_kg_m3=float(vapor(p,t,1)),thermal_diffusivity=a['k_w']/a['cp_w']/a['rho_w'],
        air_diffusivity=a['k_a']/a['cv_a']/a['rho_a'])


