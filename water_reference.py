"""IAPWS R8-97, pure water. Historical fit constants kept as published."""
from dataclasses import replace
from math import sqrt, isfinite
from scipy.constants import epsilon_0

def permittivity(T,rho):
    if not (238<=T<=873.15 and 0<rho<1300):
        raise ValueError('Outside supported water reference range')
    d,t=rho/322.,647.096/T
    powers=((1,.25),(1,1),(1,2.5),(2,1.5),(3,1.5),(3,2.5),
            (4,2),(5,2),(6,5),(7,.5),(10,10))
    coeff=(.978224486826,-.957771379375,.237511794148,.714692244396,
           -.298217036956,-.108863472196,.0949327488264,-.00980469816509,
           .000016516763497,.0000937359795772,-1.2317921872e-10)
    g=1+.00196096504426*d/(T/228-1)**1.2+sum(
        n*d**i*t**j for n,(i,j) in zip(coeff,powers))
    number=rho*6.0221367e23/.018015268
    a=number*(6.138e-30)**2*g/(8.854187817e-12*1.380658e-23*T)
    b=number*1.636e-40/(3*8.854187817e-12)
    return (1+a+5*b+sqrt((1+a+5*b)**2+8*(1-b)*(1+2*b)))/(4*(1-b))

def activate(w):
    if hasattr(w,'water_profile'):raise ValueError('Already active')
    if w.w['T_K']!=w.c.reference_K or w.w['P_Pa']!=w.c.reference_Pa:
        raise ValueError('Inconsistent water reference')
    er=permittivity(w.c.reference_K,w.w['rho_kg_m3'])
    w.water_profile=dict(model='IAPWS-R8-97',start=w.tick,prior_eps_r=w.ex.eps_r)
    w.ex=replace(w.ex,eps_r=er)
    w.eps=er*epsilon_0

def validate(w):
    p=w.water_profile
    if (p['model']!='IAPWS-R8-97' or not 0<=p['start']<=w.tick
        or not isfinite(p['prior_eps_r']) or w.w['T_K']!=w.c.reference_K
        or w.w['P_Pa']!=w.c.reference_Pa or w.eps!=w.ex.eps_r*epsilon_0
        or abs(permittivity(w.c.reference_K,w.w['rho_kg_m3'])-w.ex.eps_r)>1e-10):
        raise ValueError('Invalid water profile')

