from bath import *
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def fresh(**kw):
    return Bath(Unified.load(ROOT/'current.npz'),**kw)

out=Path(__file__).resolve().parent
before=digest(ROOT/'current.npz')
if not __debug__ or before != '9b6ed87f799c9acd23788d6edbfd3f9708985550bec8adc181c8762caa88b2b1':
    raise RuntimeError('Use the reference snapshot and enable assertions')
b=fresh()
for i in range(40):
    b.step()
    if i==15:
        b.save(out/'restart.npz')
r=Bath.load(out/'restart.npz')
for i in range(24):
    r.step()
for name in ('water','velocity','tracer'):
    np.testing.assert_array_equal(getattr(b,name),getattr(r,name))
for name in ('T','p','s','na','cl','ct','q'):
    np.testing.assert_array_equal(getattr(b.micro,name),getattr(r.micro,name))
assert r.history==b.history
cold=fresh(offset=-.2,rh=1.,peak=0.)
isolated=fresh(contact=0.,peak=0.)
for i in range(4):
    cold.step()
    isolated.step()
assert cold.energy['contact']<0<b.energy['contact'] and cold.vapor<cold.initial_vapor
assert isolated.energy['contact']==0 and isolated.energy['incident']==0
assert b.vapor>b.initial_vapor
maxima={key:max(abs(row[key]) for row in b.history) for key in
        ('mass_error_kg','bath_error_J','micro_error_J','optical_error_J','tracer_error_mol','divergence_s','Re_component')}
for key,limit in zip(maxima,[1e-15,1e-10,1e-13,1e-15,1e-18,1e-8,.1]):
    assert maxima[key]<limit
assert abs(b.energy['incident']-3e-5)<1e-15
assert before==digest(ROOT/'current.npz')
b.save(out/'trial.npz')
import platform, scipy, CoolProp
report=dict(platform=platform.system(),architecture=platform.machine(),python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,coolprop=CoolProp.__version__,source_sha256=before,config=b.options,max_abs=maxima,final=b.history[-1],cold_control=cold.history[-1],
            disconnected=isolated.history[-1],restart_equal=True)
(out/'checks.json').write_text(json.dumps(report,default=float,indent=2))
print(json.dumps(maxima,default=float))
fig,axes=plt.subplots(2,2,figsize=(10,6),layout='constrained')
for ax,(key,label,factor) in zip(axes.flat,[('micro_mean_K','Chamber warming (mK)',1000),('vapor_kg','Water transferred to air (ng)',1e12),('contact','Heat to chamber (nJ)',1e9),('air_K','Air warming (mK)',1000)]):
    ax.plot([row['t_s']*1000 for row in b.history],[(row[key]-b.history[0][key])*factor for row in b.history],color='#136b81',lw=2)
    ax.set(xlabel='Elapsed time (ms)',ylabel=label)
    ax.grid(alpha=.2)
fig.suptitle('Genesis  |  10 mm bath and 0.4 mm chamber  ·  numerical trial')
fig.savefig(out/'trial.png',dpi=145)
