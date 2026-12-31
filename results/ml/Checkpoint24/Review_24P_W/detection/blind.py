"""Label-blind, two-sided detector, no simulation or outcome reader imports."""
import math
import numpy as np

FLOOR = 1e-6  # microvolts
NOMINAL = .975

def calibrate(nulls, observed):
    """Null locations [model,contrast], noisy controls [model,draw,contrast]."""
    if nulls.ndim!=2 or observed.ndim!=3 or observed.shape[::2]!=nulls.shape:
        raise ValueError('incompatible controls')
    if not np.isfinite(observed).all() or not np.isfinite(nulls).all():
        raise ValueError('invalid calibration levels')
    n = observed.shape[1]
    ix = math.ceil(NOMINAL*(n+1))-1
    if ix>=n:
        raise ValueError('too few null examples')
    err = np.abs(observed-nulls[:,None,:])
    rad = np.partition(err,ix,axis=1)[:,ix,:].max(axis=0)
    return np.stack([nulls.min(axis=0),nulls.max(axis=0),np.maximum(rad,FLOOR)])

def score(observations, rule):
    """Anonymous rows. Return +1 above both nulls, -1 below both, zero otherwise."""
    if observations.ndim!=2 or rule.shape!=(3,observations.shape[1]):
        raise ValueError('invalid score inputs')
    lo,hi,rad = rule
    if (not np.isfinite(observations).all() or not np.isfinite(rule).all()
        or (lo>hi).any() or (rad<FLOOR).any()):
        raise ValueError('invalid score domain')
    # Respect ties at discrete quantizer boundaries despite float64 summation noise.
    return ((observations>hi+rad+1e-9).astype('i1')-(observations<lo-rad-1e-9).astype('i1'))
