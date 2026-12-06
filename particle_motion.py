"""Optional dilute Lagrangian particles. SI units except unwrapped grid coordinates."""
import numpy as np
from scipy.constants import Boltzmann
from scipy.ndimage import map_coordinates

class ParticleMotion:
    def __init__(self,world,length_m,width_m,density):
        self.dx=world.c.dx
        self.dt=world.ds
        mu=world.w['mu_Pa_s']
        if min(length_m,width_m,density,mu,self.dt,self.dx)<=0:
            raise ValueError("positive particle and world properties required")
        r=(length_m*width_m**2)**(1/3)/2
        self.radius=r
        self.sinking=2*(density-world.w['rho_kg_m3'])*world.c.gravity*r*r/(9*mu)
        self.diffusion=Boltzmann*world.c.reference_K/(6*np.pi*mu*r)
        self.sigma=np.sqrt(2*self.diffusion*self.dt)
        self.flow_scale=world.c.dt

    def advance(self,x,faces,normal,settling=True):
        # Warm water rises on axis 0 in World.flow. Preserve unwrapped positions.
        v=np.stack([map_coordinates(f,(x-.5*e).T,order=1,mode='grid-wrap',prefilter=False)
                    for f,e in zip(faces,np.eye(3))],axis=1)
        y=x+v*self.flow_scale+normal*(self.sigma/self.dx)
        if settling:y[:,0]-=self.sinking*self.dt/self.dx
        return y
