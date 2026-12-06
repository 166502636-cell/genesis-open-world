"""One periodic 3-D grid. Cell-centred scalars, positive-face velocities."""
from pathlib import Path
import sys,json,os,hashlib
import numpy as np
from scipy import fft
from scipy.ndimage import laplace
from dataclasses import dataclass,asdict
ROOT=Path(__file__).resolve().parent

from water import water,PropsSI
import CoolProp
VERSION=1
@dataclass(frozen=True)
class Config:
    n:int=40
    dx:float=1e-5
    dt:float=.01
    reference_K:float=298.15
    reference_Pa:float=100000.
    gravity:float=9.80665
    diffusivity:float=1e-9
    stress_Pa:float=.003
    adsorption:float=.45
    competition:float=.009
    gradient:float=.8
    entropy:float=.15
    mobility:float=4.
    amplitude_K:float=1.
    seed:int=8601
def properties(c):
    w=water(c.reference_K,c.reference_Pa)
    w['beta_1_K']=PropsSI('ISOBARIC_EXPANSION_COEFFICIENT','T',c.reference_K,'P',c.reference_Pa,'Water')
    w['CoolProp']=CoolProp.__version__
    return w
def xp(x):
    if isinstance(x,np.ndarray):return np
    import cupy
    return cupy
def periodic_lap(x):
    if isinstance(x,np.ndarray):return laplace(x,mode='wrap')
    from cupyx.scipy.ndimage import laplace as glap
    return glap(x,mode='wrap')
def shifted(x,move,k):
    if isinstance(x,np.ndarray):return np.roll(x,-move,k)
    return xp(x).roll(x,-move,k)
def grad(x,k):return shifted(x,1,k)-x
def face(x,k):return .5*(x+shifted(x,1,k))
def div(u):return sum(x-shifted(x,-1,k) for k,x in enumerate(u))
def adv(x,u):return div([face(x,k)*v for k,v in enumerate(u)])
class World:
    def __init__(self,c,fields,tick=0,props=None):
        self.c=c;self.w=properties(c) if props is None else props
        self.p,self.s,self.T=[np.array(x,dtype=float,copy=True) for x in fields]
        self.tick=tick
        self.scale=c.dx**2*c.mobility*c.entropy/c.diffusivity
        self.ds=c.dt*self.scale
        w=4*np.sin(np.pi*fft.fftfreq(c.n))**2
        self.L=w[:,None,None]+w[None,:,None]+w[None,None,:c.n//2+1]
        self.inv=np.divide(1.,self.L,out=np.zeros_like(self.L),where=self.L!=0)
        self.heat=np.exp(-self.w['alpha_m2_s']*self.ds*self.L/c.dx**2)
        self.check()
    def check(self):
        if not all(x.shape==(self.c.n,)*3 and xp(x).isfinite(x).all() for x in (self.p,self.s,self.T)):raise ValueError('Invalid grid')
        if self.s.min()<=0 or self.s.max()>=1 or abs(self.T-self.c.reference_K).max()>2:raise ValueError('Out of material envelope')
    def spectral(self,x,m):return fft.irfftn(fft.rfftn(x)*m,s=x.shape)
    def stokes(self,F):
        # Cancel uniform force in the zero-mean periodic rest frame.
        F=[f-f.mean() for f in F]
        pressure=-self.spectral(div(F),self.inv)
        u=[self.spectral(f-grad(pressure,k),self.inv) for k,f in enumerate(F)]
        return u,pressure
    def flow(self):
        p,s,T=self.p,self.s,self.T;c,w=self.c,self.w
        mu=p*(p*p-1+2*c.adsorption*s)-c.gradient*periodic_lap(p)
        full=mu+c.competition*self.spectral(p,self.inv)
        ms=c.entropy*xp(s).log(s/(1-s))+c.adsorption*p*p
        coeff=c.stress_Pa*self.scale/w['mu_Pa_s']
        F=[-coeff*(face(p,k)*grad(full,k)+face(s,k)*grad(ms,k)) for k in range(3)]
        B=w['rho_kg_m3']*c.gravity*w['beta_1_K']*c.dx*self.scale/w['mu_Pa_s']
        F[0]+=B*face(T-T.mean(),0)
        u,pressure=self.stokes(F)
        return u,pressure*w['mu_Pa_s']/self.scale,mu
    def solute_flux(self):
        s,p,c=self.s,self.p,self.c
        flux=[]
        for k in range(3):
            r=shifted(s,1,k)
            flux.append(c.entropy*(r-s)+.5*c.adsorption*(s+r-2*s*r)*grad(p*p,k))
        return flux
    def step(self,solved=None):
        p,s,T=self.p,self.s,self.T;c=self.c
        u,_,mu=self.flow() if solved is None else solved
        if c.dt*sum(abs(v).max() for v in u)>.25:raise ArithmeticError('Advection limit exceeded')
        flux=self.solute_flux()
        self.p=p+c.dt*(periodic_lap(mu)-c.competition*(p-p.mean())-adv(p,u))
        self.s=s+c.dt*(c.mobility*div(flux)-adv(s,u))
        if hasattr(self,'cap'):
            import thermal_cap
            # Remove the column's seam velocity only for thermal transport.
            # The subtracted vertical flux is constant in z, preserving divergence.
            ut=[u[0]-u[0][-1:],u[1],u[2]]
            if c.dt*sum(abs(v).max() for v in ut)>.25:raise ArithmeticError('Thermal CFL')
            import layered_air
            solve=layered_air.diffuse if hasattr(self,'layers') else thermal_cap.diffuse
            self.T=solve(self,T-c.dt*adv(T,ut))
        else:
            self.T=self.spectral(T-c.dt*adv(T,u),self.heat)
        self.tick+=1;self.check()
    def metrics(self):
        u,P,_=self.flow();c,w=self.c,self.w
        speed=np.sqrt(sum(v*v for v in u)).max()*c.dx/self.scale
        return dict(tick=self.tick,scenario_s=self.tick*self.ds,mean_phi=self.p.mean(),mean_solute=self.s.mean(),
            mean_K=self.T.mean(),span_K=np.ptp(self.T),solute_max=self.s.max(),enriched_fraction=(self.s>=.18).mean(),
            speed_m_s=speed,pressure_span_Pa=np.ptp(P),div_max=abs(div(u)).max(),Re_box=speed*c.dx*c.n*w['rho_kg_m3']/w['mu_Pa_s'])
    def save(self,path):
        self.check();path=Path(path)
        meta=json.dumps(dict(version=VERSION,tick=self.tick,config=asdict(self.c),properties=self.w),sort_keys=True)
        sha=hashlib.sha256(meta.encode()+b''.join(x.tobytes() for x in (self.p,self.s,self.T))).hexdigest()
        tmp=path.with_suffix('.part')
        with tmp.open('wb') as f:
            np.savez(f,meta=meta,sha=sha,p=self.p,s=self.s,T=self.T);f.flush();os.fsync(f.fileno())
        os.replace(tmp,path)
    @classmethod
    def load(cls,path):
        with np.load(path,allow_pickle=False) as z:
            meta=str(z['meta']);m=json.loads(meta);fields=[z[k] for k in ('p','s','T')]
            if m['version']!=VERSION or hashlib.sha256(meta.encode()+b''.join(x.tobytes() for x in fields)).hexdigest()!=str(z['sha']):raise ValueError('Checkpoint validation failed')
            return cls(Config(**m['config']),fields,m['tick'],m['properties'])
