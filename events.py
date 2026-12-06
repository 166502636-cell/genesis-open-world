"""Deterministic finite-duration events. Times use scenario seconds."""
from dataclasses import dataclass,asdict
import math
import numpy as np
@dataclass(frozen=True)
class Pulse:
    name:str
    kind:str
    start:float
    duration:float
    peak:float
    center:tuple=(.5,.5)
    width:float=.1
    mode:int=4
    def __post_init__(self):
        object.__setattr__(self,'center',tuple(self.center))
        if not self.name or self.kind not in ('spot','uniform','shear') or self.duration<=0 or self.peak<0 or self.start<0 or self.mode not in range(1,10) or not .025<=self.width<=.5 or len(self.center)!=2 or not all(0<=v<1 for v in self.center) or not np.isfinite([self.start,self.duration,self.peak]).all():raise ValueError('Invalid event')
    def average(self,t,dt):
        if dt<=0:raise ValueError('Nonpositive time step')
        a=max(0.,(t-self.start)/self.duration);b=min(1.,(t+dt-self.start)/self.duration)
        if a>=b:return 0.
        x=2*math.pi
        return max(0.,.5*self.peak*self.duration/dt*((b-a)-(math.sin(x*b)-math.sin(x*a))/x))
def add(w,events):
    events=tuple(events)
    if any(p.start<w.tick*w.ds for p in events):raise ValueError('Cannot schedule in past')
    if len({p.name for p in (*w.events,*events)})!=len(w.events)+len(events):raise ValueError('Duplicate event')
    w.events=(*w.events,*events)
def drives(w):
    n=w.c.n;t=w.tick*w.ds
    light=np.zeros((n,n));force=np.zeros((1,n,1))
    for p in w.events:
        amp=p.average(t,w.ds)
        if not amp:continue
        y=np.arange(n)/n
        if p.kind=='shear':
            a=np.sin(2*np.pi*p.mode*y)
            force+=amp*(a-a.mean())[None,:,None]
        elif p.kind=='uniform':light+=amp
        else:
            r=[((y-c+.5)%1-.5)**2 for c in p.center]
            spot=np.exp(-.5*(r[0][:,None]+r[1][None,:])/p.width**2)
            light+=amp*spot/spot.mean()
    return light,force
def plan(w,group):
    if group not in ('control','shear','spot','uniform'):raise ValueError(group)
    rng=np.random.default_rng(870)
    def at(k):return (w.tick+k)*w.ds
    if group!='control':add(w,[Pulse('shear-1','shear',at(4.25),24.5*w.ds,8.)])
    if group in ('spot','uniform'):
        add(w,[Pulse('light-'+str(i),group,at(k),width*w.ds,peak,tuple(rng.random(2))) for i,(k,width,peak) in enumerate([(8.2,.45,100.),(16.4,7.3,60.)])])

