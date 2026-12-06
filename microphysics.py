"""U06: one-way finite-radius transport and single-pass optical entry."""
import numpy as np
from scipy.ndimage import map_coordinates
from scipy.constants import Boltzmann
from world import water

def index(T,rho,nm):
    # IAPWS R9-97. Wavelength in vacuum.
    if not (200<=nm<=1100 and 261.15<=T<=773.15 and 0<=rho<=1060):
        raise ValueError('Outside optical correlation')
    d,t,q=rho/1000,T/273.15,(nm/589.)**2
    a=d*(.244257733+.00974634476*d-.00373234996*t+.000268678472*q*t
         +.00158920570/q+.00245934259/(q-.229202**2)
         +.900704920/(q-5.432937**2)-.0166626219*d*d)
    return ((1+2*a)/(1-a))**.5

def reflected(n1,n2):
    if not (n1>0 and n2>0):raise ValueError('Invalid optical indices')
    return ((n1-n2)/(n1+n2))**2

def activate(w,profile=None):
    if hasattr(w,'micro') or not hasattr(w,'water_profile') or not hasattr(w,'reference_particles'):
        raise ValueError('Expected calibrated particle baseline')
    if profile is None:
        rows=[]
        for T in np.linspace(w.c.reference_K-2,w.c.reference_K+2,41):
            mat=water(float(T),w.c.reference_Pa)
            rows.append([float(T),mat['rho_kg_m3'],mat['mu_Pa_s']])
        n=index(w.c.reference_K,w.w['rho_kg_m3'],w.ex.wavelength_nm)
        profile=dict(model='sphere-optics-1',start=w.tick,table=rows,n_water=n,n_above=1.,
                     reflectance=reflected(1.,n),pressure_Pa=w.c.reference_Pa)
    if w.tick!=profile['start']:raise ValueError('Wrong activation tick')
    w.micro=profile
    validate(w)

def validate(w):
    p=w.micro;v=np.asarray(p['table']);c=w.c
    if (p['model']!='sphere-optics-1' or not 0<=p['start']<=w.tick
        or v.shape!=(41,3) or not np.isfinite(v).all() or v.min()<=0
        or not np.allclose(v[:,0],np.linspace(c.reference_K-2,c.reference_K+2,41),rtol=0,atol=1e-10)
        or p['pressure_Pa']!=c.reference_Pa or p['n_above']!=1.
        or not np.allclose(v[20,1:],[w.w['rho_kg_m3'],w.w['mu_Pa_s']],rtol=1e-10,atol=0)
        or abs(index(c.reference_K,w.w['rho_kg_m3'],w.ex.wavelength_nm)-p['n_water'])>1e-12
        or p['reflectance']!=reflected(p['n_above'],p['n_water'])):
        raise ValueError('Invalid material or optical profile')

def surface(field,x,r):
    # Tensor product Lagrange polynomial on [-1,0,1,2]. Faxen correction a² ∇²u/6.
    base=np.floor(x).astype(int)
    i=(base[:,:,None]+np.arange(-1,3))%np.array(field.shape)[None,:,None]
    t=x-base
    b=np.stack([-t*(t-1)*(t-2)/6,(t+1)*(t-1)*(t-2)/2,
                -(t+1)*t*(t-2)/2,(t+1)*t*(t-1)/6],axis=-1)
    h=np.stack([1-t,3*t-2,1-3*t,t],axis=-1)
    values=field[i[:,0,:,None,None],i[:,1,None,:,None],i[:,2,None,None,:]]
    def f(a,b,c):return np.einsum('nijk,ni,nj,nk->n',values,a[:,0],b[:,1],c[:,2])
    return f(b,b,b)+r*r/6*(f(h,b,b)+f(b,h,b)+f(b,b,h))

def local(p,T):
    t,rho,mu=np.asarray(p['table']).T
    if not np.all((T>=t[0])&(T<=t[-1])):raise ValueError('Temperature outside table')
    return np.interp(T,t,rho),np.interp(T,t,mu)

def move(w,x,faces,temp,noise,settling,radius,density):
    T=map_coordinates(temp,x.T,mode='grid-wrap',order=1,prefilter=False)
    rho,mu=local(w.micro,T)
    v=np.column_stack([surface(a,x-.5*e,radius/w.c.dx) for a,e in zip(faces,np.eye(3))])
    sigma=np.sqrt(2*Boltzmann*T*w.ds/(6*np.pi*mu*radius))
    out=x+v*w.c.dt+noise*sigma[:,None]/w.c.dx
    if settling:out[:,0]-=2*(density-rho)*w.c.gravity*radius**2*w.ds/(9*mu*w.c.dx)
    return out

def summary(w):
    p=w.micro
    rho,mu=local(p,np.array([w.T.min(),w.T.max()]))
    return dict(model=p['model'],start=p['start'],n_water=p['n_water'],reflectance=p['reflectance'],
                mu_Pa_s_at_T_extrema=mu.tolist(),rho_at_T_extrema=rho.tolist(),
                reflected_J=w.ledger.get('reflected_J',0.))
