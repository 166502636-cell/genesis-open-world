"""U02. SI concentrations (mol/m3), charge (C/m3), potentials (V)."""
from world import *
import reference_particles as tracers
import water_reference
import microphysics
import thermal_cap
import layered_air
import surface_lab
from events import Pulse,drives
from scipy.constants import R,epsilon_0,mu_0,Stefan_Boltzmann,physical_constants
F=physical_constants['Faraday constant'][0]
Z=np.array([1.,-1.,1.,-1.,0.,-1.,-2.])
D=np.array([1.33,2.033,9.31,5.27,1.92,1.18,.955])*1e-9
SPECIES=['Na+','Cl-','H+','OH-','CO2*','HCO3-','CO3--']
@dataclass(frozen=True)
class Extra:
    eps_r:float=78.3
    background_T:float=50e-6
    irradiance:float=100.
    optical_m_inv:float=.0044
    wavelength_nm:float=418.
    light_steps:int=10
    rosseland_m_inv:float=1e6
    infrared_index:float=1.33
    activation:int=300
    salt_mol_m3:float=.5
    carbon_mol_m3:float=.25
    alk_mol_m3:float=.20
def constants(T):
    np=xp(T)
    # PHREEQC log10 K at 298.15 K and reaction enthalpy; ideal dilute solution.
    z=(1/298.15-1/T)/R
    return (1e-14*np.exp(56400*z),10**(-6.352)*np.exp(2.177*4184*z),10**(-10.329)*np.exp(3.561*4184*z))
def chemistry(na,cl,ct,q,T):
    np=xp(T)
    kw,k1,k2=constants(T)
    alk=(na-cl-q/F)*.001;tc=ct*.001
    ln=np.full_like(T,-7*np.log(10.))
    for _ in range(18):
        h=np.exp(ln);oh=kw/h
        co=tc/(1+k1/h*(1+k2/h));hc=co*k1/h;ca=hc*k2/h
        a=hc+2*ca
        res=a+oh-h-alk
        if np.max(abs(res))<2e-16:break
        ln+=np.clip(res/(hc+4*ca-a*a/np.maximum(tc,1e-30)+oh+h),-1.5,1.5)
    else:raise ArithmeticError('Acid-base equilibrium did not converge')
    return np.stack([na,cl,1000*h,1000*oh,1000*co,1000*hc,1000*ca])
def reaction_heat(raw,eq):
    # positive for net exothermic heat released per m3
    return -(56400*(eq[3]-raw[3])+4184*(2.177*((eq[5]+eq[6])-(raw[5]+raw[6]))+3.561*(eq[6]-raw[6])))
def centre(a,k):return .5*(a+shifted(a,-1,k))
def central(a,k):return .5*(shifted(a,1,k)-shifted(a,-1,k))
def curl(a):return xp(a[0]).stack([central(a[(i+2)%3],(i+1)%3)-central(a[(i+1)%3],(i+2)%3) for i in range(3)])
class Unified(World):
    def __init__(self,base,extra=None,ions=None,ledger=None,events=()):
        self.events=tuple(events)
        self.__dict__.update(base.__dict__)
        self.ex=extra or Extra(activation=self.tick)
        c,e=self.c,self.ex
        self.eps=e.eps_r*epsilon_0
        if ions is None:
            t=2*np.pi*np.arange(c.n)/c.n
            salt=e.salt_mol_m3*(1+.04*np.sin(t)[None,:,None])+np.zeros_like(self.T)
            carbon=e.carbon_mol_m3*(1+.05*np.cos(t)[None,None,:])+np.zeros_like(self.T)
            ions=(salt+e.alk_mol_m3,salt,carbon,np.zeros_like(self.T))
        self.na,self.cl,self.ct,self.q=ions
        self.ledger=ledger or dict(light_J=0.,incident_J=0.,exit_J=0.,electric_J=0.,reaction_J=0.,start_K=float(self.T.mean()))
        self.force=None;self.audit_ions()
    def audit_ions(self):
        for a in (self.na,self.cl,self.ct,self.q):
            if a.shape!=self.T.shape or not xp(a).isfinite(a).all():raise ValueError('Invalid charge/ion grid')
        if min(a.min() for a in (self.na,self.cl,self.ct))<=0 or abs(self.q.mean())>1e-10:raise ValueError('Ion range or net charge')
    def optics(self):
        e,c=self.ex,self.c
        t=2*np.pi*np.arange(c.n)/c.n
        top=e.irradiance*(1+.25*np.cos(t)[:,None]*np.cos(t)[None,:])*(0<=self.tick-e.activation<e.light_steps)
        if self.events:top+=drives(self)[0]
        incident=float(top.sum()*c.dx**2)
        if hasattr(self,'micro'):top*=1-self.micro['reflectance']
        tau=e.optical_m_inv*c.dx
        I=np.exp(-tau*np.arange(c.n-1,-1,-1))[:,None,None]*top
        absorbed=I*(-np.expm1(-tau))/c.dx
        return I,xp(self.T).asarray(absorbed),incident,float(top.sum()*c.dx**2*np.exp(-tau*c.n))
    def radiation(self):
        kr=16*Stefan_Boltzmann*self.ex.infrared_index**2*self.T**3/(3*self.ex.rosseland_m_inv)
        flux=[face(kr,k)*grad(self.T,k) for k in range(3)]
        if hasattr(self,'cap'):flux[0][-1]=0.
        return div(flux)/self.c.dx**2
    def stokes(self,forces):
        if self.force is not None:
            forces=[x+face(self.force[k],k)*self.c.dx*self.scale/self.w['mu_Pa_s'] for k,x in enumerate(forces)]
        if self.events:
            forces=list(forces)
            forces[0]=forces[0]+xp(self.T).asarray(drives(self)[1])*self.c.dx*self.scale/self.w['mu_Pa_s']
        return super().stokes(forces)
    def fields(self):
        np=xp(self.T)
        dx=self.c.dx;dt=self.ds
        species=chemistry(self.na,self.cl,self.ct,self.q,self.T)
        # current = diffusion current + sigma * E. Backward field handles fast dielectric relaxation.
        cond=sum(F*F*z*z*di*x for z,di,x in zip(Z,D,species))/(R*self.T)
        diff=sum(-F*z*di*x/dx for z,di,x in zip(Z,D,species))
        u0=self.flow()[0]
        j0=[grad(diff,k)+face(self.q,k)*u0[k]*dx/self.scale for k in range(3)]
        sig=[face(cond,k) for k in range(3)]
        coeff=[self.eps+dt*v for v in sig]
        scale=.5*(max(a.max() for a in coeff)+min(a.min() for a in coeff))
        rhs=dx**2*self.q-dt*dx*div(j0)
        phi=self.spectral(rhs,self.inv/scale)
        for _ in range(25):
            err=rhs+div([v*grad(phi,k) for k,v in enumerate(coeff)])
            if abs(err).max()<1e-23+1e-10*abs(rhs).max():break
            phi+=self.spectral(err,self.inv/scale)
        else:raise ArithmeticError('Electrostatic residual too large')
        E=[-grad(phi,k)/dx for k in range(3)]
        q1=self.eps*div(E)/dx
        J=[j0[k]+sig[k]*E[k] for k in range(3)]
        j=np.stack([centre(x,k) for k,x in enumerate(J)])
        B=mu_0*dx*curl([self.spectral(x,self.inv) for x in j])
        B[0]+=self.ex.background_T
        ec=np.stack([centre(x,k) for k,x in enumerate(E)])
        force=ec*q1+np.cross(j,B,axis=0)
        power=sum(centre(sig[k]*E[k]**2,k) for k in range(3))
        return species,phi,E,q1,J,B,force,power
    def ion_update(self,species,u,E):
        dx=self.c.dx;dt=self.ds
        raw=[]
        for z,di,x in zip(Z,D,species):
            flux=[di*(-grad(x,k)/dx+z*F/R*face(x/self.T,k)*E[k]) for k in range(3)]
            raw.append(x-self.c.dt*adv(x,u)-dt/dx*div(flux))
        raw=xp(self.T).stack(raw)
        return raw
    def step(self):
        species,phi,E,q1,J,B,self.force,power=self.fields()
        solved=self.flow();u=solved[0];dx=self.c.dx;dt=self.ds
        if self.events:
            ext=xp(self.T).asarray(drives(self)[1])
            work=float((ext*u[0]).sum()*dx**4/self.scale*dt)
            self.ledger['shear_J']=self.ledger.get('shear_J',0.)+work
        raw=self.ion_update(species,u,E)
        if raw.min()<=0:raise ArithmeticError('Ion time step out of range')
        # Residual space charge is advected with the predictor flow.
        na,cl=raw[:2];ct=raw[4:].sum(0)
        I,light,pin,pout=self.optics();rad=self.radiation()
        if hasattr(self,'micro') and pin:
            reflected=pin*self.micro['reflectance']
            if abs(pin-reflected-pout-float(light.sum())*dx**3)>pin*1e-12:
                raise ArithmeticError('Optical energy imbalance')
            self.ledger['reflected_J']=self.ledger.get('reflected_J',0.)+reflected*dt
        if getattr(self,'reference_particles',None) is not None:
            self.reference_particles=tracers.advance(self,u)
        super().step(solved)
        self.force=None
        eq=chemistry(na,cl,ct,q1,self.T)
        heat=reaction_heat(raw,eq)
        self.T+=(dt*(light+rad+power)+heat)/(self.w['rho_kg_m3']*self.w['cp_J_kg_K'])
        if hasattr(self,'cap') and not hasattr(self,'layers'):
            top,joules=thermal_cap.exchange(self,self.T[-1],dt)
            self.T[-1]=top
            self.ledger['air_to_water_J']=self.ledger.get('air_to_water_J',0.)+joules
            thermal_cap.validate(self)
        self.last_current_residual=float(abs(q1-self.q+dt/dx*div(J)).max())
        self.na,self.cl,self.ct,self.q=na,cl,ct,q1
        for key,val in [('light_J',dt*light.sum()*dx**3),('incident_J',dt*pin),('exit_J',dt*pout),('electric_J',dt*power.sum()*dx**3),('reaction_J',heat.sum()*dx**3)]:
            self.ledger[key]+=float(val)
        self.check();self.audit_ions()
    def save(self,path):
        self.check();self.audit_ions();path=Path(path)
        state=getattr(self,'reference_particles',None)
        extension={}
        if state is not None:
            tracers.validate(state,self.tick)
            extension['reference_particles']=state
        version=4 if extension else 3
        if hasattr(self,'water_profile'):
            water_reference.validate(self)
            extension['water_profile']=self.water_profile
            version=5
        if hasattr(self,'micro'):
            microphysics.validate(self)
            extension['micro']=self.micro
            version=6
        if hasattr(self,'cap'):
            thermal_cap.validate(self)
            extension['cap']=self.cap
            version=7
        if hasattr(self,'layers'):
            layered_air.validate(self)
            extension['layers']=self.layers
            version=9 if 'fractions' in self.layers else 8
        if hasattr(self,'surface_lab'):
            surface_lab.validate(self)
            extension['surface_lab']=self.surface_lab
            version=10
        meta=json.dumps(dict(version=version,**extension,engines=getattr(self,'engines',[]),events=[asdict(e) for e in self.events],tick=self.tick,config=asdict(self.c),properties=self.w,extra=asdict(self.ex),ledger=self.ledger),sort_keys=True)
        arrays=dict(p=self.p,s=self.s,T=self.T,na=self.na,cl=self.cl,ct=self.ct,q=self.q)
        sha=hashlib.sha256(meta.encode()+b''.join(v.tobytes() for v in arrays.values())).hexdigest()
        tmp=path.with_suffix('.part')
        with tmp.open('wb') as f:
            np.savez(f,meta=meta,sha=sha,**arrays);f.flush();os.fsync(f.fileno())
        os.replace(tmp,path)
    @classmethod
    def load(cls,path):
        with np.load(path,allow_pickle=False) as z:
            meta=str(z['meta']);m=json.loads(meta)
            if m['version']==1:return cls(World.load(path))
            a=[z[k] for k in ('p','s','T','na','cl','ct','q')]
            if m['version'] not in (2,3,4,5,6,7,8,9,10) or hashlib.sha256(meta.encode()+b''.join(x.tobytes() for x in a)).hexdigest()!=str(z['sha']):raise ValueError('Checkpoint checksum')
            if m['version']==4 or 'reference_particles' in m:
                tracers.validate(m['reference_particles'],m['tick'])
            result=cls(World(Config(**m['config']),a[:3],m['tick'],m['properties']),Extra(**m['extra']),a[3:],m['ledger'],[Pulse(**e) for e in m.get('events',[])])

            result.engines=m.get('engines',[])
            if 'reference_particles' in m:result.reference_particles=m['reference_particles']
            if m['version']>=5:
                result.water_profile=m['water_profile']
                water_reference.validate(result)
            if m['version']>=6:
                result.micro=m['micro']
                microphysics.validate(result)
            if m['version']>=7:
                result.cap=m['cap']
                thermal_cap.validate(result)
            if m['version']>=8:
                result.layers=m['layers']
                layered_air.validate(result)
            if m['version']==10:
                result.surface_lab=m['surface_lab']
                surface_lab.validate(result)
            return result

