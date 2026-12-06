"""Read-only paired tracers. State is replaced, never mutated across GPU snapshots."""
import numpy as np
from particle_motion import ParticleMotion
import microphysics

def initialise(w, seed=895, count=128):
    x=np.random.default_rng(seed).uniform(0,w.c.n,(count,3)).tolist()
    return dict(model='drift-v1',start=w.tick,tick=w.tick,seed=seed,count=count,
                shape_si=[9.2e-6,6.7e-6,1038.],neutral=x,settling=x)

def validate(state,tick):
    if (state['model']!='drift-v1' or state['tick']!=tick or state['start']>tick
        or state['count']<=0 or state['shape_si']!=[9.2e-6,6.7e-6,1038.]):
        raise ValueError('Invalid reference particle checkpoint')
    for key in ('neutral','settling'):
        x=np.asarray(state[key])
        if x.shape!=(state['count'],3) or not np.isfinite(x).all():
            raise ValueError('Invalid reference position')

def advance(w,faces):
    s=w.reference_particles
    validate(s,w.tick)
    motion=ParticleMotion(w,*s['shape_si'])
    host=[v if isinstance(v,np.ndarray) else v.get() for v in faces]
    noise=np.random.default_rng([s['seed'],w.tick,1]).standard_normal((s['count'],3))
    out=dict(s,tick=w.tick+1)
    if hasattr(w,'micro'):
        temp=w.T if isinstance(w.T,np.ndarray) else w.T.get()
    for key in ('neutral','settling'):
        x=np.asarray(s[key])
        if hasattr(w,'micro'):
            y=microphysics.move(w,x,host,temp,noise,key=='settling',motion.radius,s['shape_si'][2])
        else:
            y=motion.advance(x,host,noise,key=='settling')
        out[key]=y.tolist()
    validate(out,w.tick+1)
    return out

def summary(w):
    s=w.reference_particles
    validate(s,w.tick)
    z=np.asarray(s['neutral'])[:,0]-np.asarray(s['settling'])[:,0]
    return dict(model=s['model'],start=s['start'],pairs=s['count'],
                relative_descent_um=float(z.mean()*w.c.dx*1e6))
