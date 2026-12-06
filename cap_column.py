"""Cell-centred heat conduction in a sealed vertical column. SI units."""
from functools import lru_cache
import numpy as np
from scipy.linalg import eigh_tridiagonal

@lru_cache(maxsize=32)
def propagator(nw, na, dx, depth, water_capacity, air_capacity, kw, ka, dt):
    """Return a temperature propagator and areal heat capacities (J/m^2/K)."""
    if min(nw, na, dx, depth, water_capacity, air_capacity, kw, ka, dt) <= 0:
        raise ValueError("positive dimensions and physical parameters required")
    dz = depth / na
    c = np.repeat([water_capacity * dx, air_capacity * dz], [nw, na])
    half = np.repeat([dx / (2 * kw), dz / (2 * ka)], [nw, na])
    h = 1 / (half[:-1] + half[1:])
    root = np.sqrt(c)
    diag = -(np.r_[0., h] + np.r_[h, 0.]) / c
    lam, v = eigh_tridiagonal(diag, h / (root[1:] * root[:-1]))
    # The constant-temperature mode is exactly stationary.
    lam[-1] = 0.
    p = ((v * np.exp(lam * dt)) @ v.T) * root[None, :] / root[:, None]
    p.setflags(write=False)
    c.setflags(write=False)
    return p, c

