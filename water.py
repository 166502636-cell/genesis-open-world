from pathlib import Path
import json
from CoolProp.CoolProp import PropsSI
def water(T_K=298.15,P_Pa=100000.):
 if not (273.16<=T_K<=370 and 1e5<=P_Pa<=2e5):raise ValueError('Outside liquid-water benchmark envelope')
 data={key:PropsSI(v,'T',T_K,'P',P_Pa,'Water') for key,v in [('rho_kg_m3','D'),('cp_J_kg_K','C'),('k_W_m_K','L'),('mu_Pa_s','V')]}
 data['alpha_m2_s']=data['k_W_m_K']/data['rho_kg_m3']/data['cp_J_kg_K']
 return dict(T_K=T_K,P_Pa=P_Pa,**data)
