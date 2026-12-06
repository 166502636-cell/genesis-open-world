"""A finite bath in thermal contact with a separate, sealed v10 chamber."""
from pathlib import Path
import sys, json, os, hashlib, argparse, tempfile
import numpy as np
from scipy.ndimage import laplace
from scipy.fft import dctn, idctn
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from coupled import Unified
from events import Pulse
from surface_lab import at, R
from thermal_cap import capacities

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

class Bath:
    def __init__(self, micro, length=.01, n=50, rh=.65, offset=.2, contact=250., peak=100.):
        self.micro = micro
        self.options = dict(length=length,n=n,rh=rh,offset=offset,contact=contact,peak=peak)
        self.start = micro.tick
        self.dx = length/n
        self.dt = micro.ds
        self.ref = micro.c.reference_K
        self.prop = at(micro.surface_lab,self.ref)
        a = self.prop
        self.water_capacity = a['rho_w']*a['cp_w']*self.dx**3
        self.micro_capacity = capacities(micro)[0]*micro.c.dx**2
        self.air_volume = length**2*.002
        self.air_capacity = self.air_volume*a['rho_a']*a['cv_a']
        self.air = self.ref
        self.water = np.full((n,n,n),self.ref+offset)
        self.velocity = np.zeros((3,n,n,n))
        k = 4*np.sin(np.pi*np.arange(n)/(2*n))**2
        eigen = k[:,None,None]+k[None,:,None]+k[None,None,:]
        self.inverse = np.divide(1.,eigen,out=np.zeros_like(eigen),where=eigen>0)
        self.liquid = a['rho_w']*length**3
        self.vapor = rh*a['p_sat']*self.air_volume/(R*self.air)
        self.initial_mass = self.liquid+self.vapor
        self.tracer = np.zeros_like(self.water)
        self.tracer[n//4:n//2,n//4:n//2,n//4:n//2] = 1.
        self.initial_tracer = self.tracer.sum()
        self.energy = dict(contact=0.,latent=0.,sensible=0.,absorbed=0.,reflected=0.,transmitted=0.,incident=0.)
        self.flash = Pulse('bath-light','uniform',.002,.006,peak)
        self.initial_water = self.water.sum()*self.water_capacity
        self.initial_micro = micro.T.mean()
        self.initial_ledger = micro.ledger.copy()
        self.initial_vapor = self.vapor
        self.history = []
        if min(length,contact,rh,peak)<0 or n<4 or n%2 or self.dx*2 < micro.c.n*micro.c.dx-1e-15:
            raise ValueError('Contact footprint exceeds four central surface cells')
        if max(a['mu_w']/a['rho_w']/self.dx**2,a['k_w']*self.dx/self.water_capacity,micro.c.diffusivity/self.dx**2)*self.dt>1/6:
            raise ValueError('Explicit diffusion stability')
        self.observe()

    def flow(self):
        """Linear unsteady Boussinesq flow, free slip and impermeable walls."""
        a = self.prop
        nu = a['mu_w']/a['rho_w']
        d = self.dx
        def divergence(faces):
            return sum(v-np.roll(v,1,i) for i,v in enumerate(faces))
        for i,v in enumerate(self.velocity):
            face = np.moveaxis(v,i,0)
            diffusion = laplace(v,mode='reflect')
            np.moveaxis(diffusion,i,0)[0] -= face[0]
            v += nu*self.dt/d**2*diffusion
            face[-1] = 0
        buoyancy = self.micro.c.gravity*a['beta_w']*(self.water-self.ref)
        self.velocity[0,:-1] += .5*self.dt*(buoyancy[:-1]+buoyancy[1:])
        potential = -idctn(dctn(divergence(self.velocity),norm='ortho')*self.inverse,norm='ortho')
        for i,v in enumerate(self.velocity):
            np.moveaxis(v,i,0)[:-1] -= np.diff(np.moveaxis(potential,i,0),axis=0)
        self.divergence_s = abs(divergence(self.velocity)).max()/d
        self.re = abs(self.velocity).max()*self.options['length']/nu
        if self.re>.1 or self.divergence_s>1e-8:
            raise ArithmeticError('Outside linear-flow assumptions')
        for field in (self.water,self.tracer):
            flux = [v*np.where(v>=0,field,np.roll(field,-1,i)) for i,v in enumerate(self.velocity)]
            field -= self.dt/d*divergence(flux)

    def step(self):
        w,a,d,dt = self.micro,self.prop,self.dx,self.dt
        t = (w.tick-self.start)*dt
        self.flow()
        self.water += dt*a['k_w']*d/self.water_capacity*laplace(self.water,mode='reflect')
        self.tracer += dt*w.c.diffusivity/d**2*laplace(self.tracer,mode='reflect')
        # Light enters the bath only. The small chamber has its own air lid.
        power = self.flash.average(t,dt)
        incident = power*dt*self.options['length']**2
        reflected = incident*w.micro['reflectance']
        depth = np.arange(len(self.water)-1,-1,-1)*d
        alpha = w.ex.optical_m_inv
        absorbed = (incident-reflected)*np.exp(-alpha*depth)*(-np.expm1(-alpha*d))
        self.water += absorbed[:,None,None]/(self.water_capacity*len(depth)**2)
        self.energy['incident'] += incident
        self.energy['reflected'] += reflected
        self.energy['absorbed'] += absorbed.sum()
        self.energy['transmitted'] += (incident-reflected)*np.exp(-alpha*self.options['length'])
        # Fixed geometry, dilute vapour, constant heat capacities and latent heat.
        top = self.water[-1]
        h = 1/(.5*d/a['k_w']+.001/a['k_a'])
        heat = dt*d*d*h*(top-self.air)
        pressure = self.vapor*R*self.air/self.air_volume
        dm = .002*dt*d*d*(at(w.surface_lab,top)['p_sat']-pressure)/(R*self.air)
        latent = dm*a['latent']
        top -= (heat+latent)/self.water_capacity
        self.air += heat.sum()/self.air_capacity
        self.liquid -= dm.sum()
        self.vapor += dm.sum()
        self.energy['latent'] += latent.sum()
        self.energy['sensible'] += heat.sum()
        if self.vapor<0 or abs(self.vapor-self.initial_vapor)>.001*self.initial_mass:
            raise ArithmeticError('Outside fixed-volume approximation')
        # Four bath cells face four equal quarters of the chamber bottom.
        w.step()
        mid = len(self.water)//2
        patch = self.water[0,mid-1:mid+1,mid-1:mid+1]
        m = w.c.n//2
        bottom = w.T[0].reshape(2,m,2,m)
        exchange = self.options['contact']*dt*w.c.dx**2*(patch[:,None,:,None]-bottom)
        bottom += exchange/self.micro_capacity
        patch -= exchange.sum(axis=(1,3))/self.water_capacity
        self.energy['contact'] += exchange.sum()
        w.ledger['bath_contact_J'] = w.ledger.get('bath_contact_J',0.)+exchange.sum()
        w.check()
        self.observe()

    def observe(self):
        w = self.micro
        e = self.energy
        storage = self.water.sum()*self.water_capacity-self.initial_water
        storage += self.air_capacity*(self.air-self.ref)+(self.vapor-self.initial_vapor)*self.prop['latent']
        delta = sum(w.ledger.get(k,0)-self.initial_ledger.get(k,0)
                    for k in ('air_to_water_J','light_J','reaction_J','electric_J'))
        micro_error = (w.T.mean()-self.initial_micro)*w.T.size*self.micro_capacity-delta-e['contact']
        values = dict(t_s=(w.tick-self.start)*self.dt, tick=w.tick, bath_mean_K=self.water.mean(),
            surface_K=self.water[-1].mean(), micro_mean_K=w.T.mean(),air_K=self.air,
            RH=self.vapor*R*self.air/self.air_volume/at(w.surface_lab,self.air)['p_sat'],
            vapor_kg=self.vapor,liquid_kg=self.liquid, mass_error_kg=self.liquid+self.vapor-self.initial_mass,
            tracer_error_mol=(self.tracer.sum()-self.initial_tracer)*self.dx**3,
            optical_error_J=e['incident']-e['absorbed']-e['transmitted']-e['reflected'],
            bath_error_J=storage+e['contact']-e['absorbed'],micro_error_J=micro_error,
            Re_component=getattr(self,'re',0.),divergence_s=getattr(self,'divergence_s',0.),**e)
        if not np.isfinite(list(values.values())).all() or self.tracer.min()<0:
            raise ArithmeticError('Invalid state')
        self.history.append(values)

    def save(self,path):
        path=Path(path)
        path.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=path.parent) as folder:
            inner = Path(folder)/'micro.npz'
            self.micro.save(inner)
            extras = {k:v for k,v in vars(self).items() if k not in
                      ('water','micro','tracer','flash','prop','velocity','inverse')}
            tmp = Path(folder)/'state.npz'
            with tmp.open('wb') as f:
                np.savez(f,inner=np.frombuffer(inner.read_bytes(),dtype=np.uint8),
                         meta=json.dumps(extras,default=float,allow_nan=False),
                         water=self.water,tracer=self.tracer,velocity=self.velocity)
            os.replace(tmp,path)

    @classmethod
    def load(cls,path):
        with np.load(path,allow_pickle=False) as f, tempfile.TemporaryDirectory(dir=Path(path).parent) as folder:
            inner=Path(folder)/'micro.npz'
            inner.write_bytes(f['inner'].tobytes())
            d=json.loads(str(f['meta']))
            obj=cls(Unified.load(inner),**d['options'])
            vars(obj).update(d,water=f['water'],tracer=f['tracer'],velocity=f['velocity'])
            return obj

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--steps',type=int,default=10)
    path=Path(__file__).with_name('candidate.npz')
    parser.add_argument('--state',type=Path,default=path)
    args=parser.parse_args()
    if args.state.resolve().parent!=path.parent.resolve() or args.steps<0:
        parser.error('Candidate directory only, nonnegative steps')
    state=Bath.load(args.state) if args.state.exists() else Bath(Unified.load(ROOT/'current.npz'))
    for _ in range(args.steps):
        state.step()
    state.save(args.state)
    print(json.dumps(state.history[-1],default=float))
