"""Prospective observation scenarios on simulated A/B histories. All internal voltages in microvolts."""
import math
import numpy as np

N = 4096
SEED = 240416
SCENARIOS = ('clean','read1','read5','read20','q191','jitter','bracket','common','separate',
             'reference','thermal','combined','adversary')
GAINS = (.01,.025,.05,.1,.2,.25,.5,.75,1.,1.5,2.,3.,4.,8.)
LABELS = ('sphereA','RC')+tuple(format(v,'g') for v in GAINS)
ARMS = ('FB','FO','RB','RO')
LEVELS = ('pre_mV','load_mV','r2_mV','r10_mV','r120_mV')
TESTS = tuple(h+'_'+k for h in 'AB' for k in ('FR_B','FR_O','OB_F','OB_R','interaction'))+(
              'AB_load','AB_drop2','AB_drop10')
ROLE = ['primary']+['secondary']*11+['timing']
# Last loaded sample and first zero share a clock but are distinct states.
T = np.array([0.,240.,242.,250.,360.])
DRIFT = T/360.
THERMAL = 20.*np.array([0.,1.,.9,.8,.2])
NOMINAL_SLOPE = np.array([0.,95.35,-476.74,-95.35,-95.35])
BRACKET_SLOPE = np.array([0.,95.35,-9535.4,-9535.4,-9535.4])
TRAP = np.array([1.,1.,0.,0.])[:,None]*np.array([0.,-300.,-300.,-300.,-300.])

def levels_for(rows,law):
    cube = np.empty((2,4,5))
    cube.fill(np.nan)
    for row in rows:
        if row['law']!=law:
            continue
        i,j = ('A','B').index(row['hist']),ARMS.index(row['arm'])
        if np.isfinite(cube[i,j]).any():
            raise ValueError('duplicate signal')
        cube[i,j] = [1000.*(float(row[key])-4000.) for key in LEVELS]
    if not np.isfinite(cube).all() or np.max(abs(cube[:,:,0]))>1e-6:
        raise ValueError('incomplete or invalid A/B arm block')
    return cube

def electrical():
    # Historical 24O B electrical terms alone. 1 mA * 1 ohm gives 1 mV.
    R0,R1,tau = 5.805785359816788,5.842800276378832,3.
    cube = np.zeros((2,4,5))
    for j,amps in enumerate(((1.,.25,.5),(.25,1.,.5))):
        p = 0.
        for dt,i in zip((90,90,60),amps,strict=True):
            p = i+(p-i)*math.exp(-dt/tau)
        cube[j,:,1] = 1000.*(R0*amps[-1]+R1*p)
        cube[j,:,2:] = 1000.*R1*p*np.exp(-np.array([2.,10.,120.])/tau)
    return cube

def paired(levels):
    """levels[..., history, arm, time] -> contrasts[..., test]."""
    rise = levels[...,1]-levels[...,0]
    result = []
    for h in range(2):
        fb,fo,rb,ro = [rise[...,h,j] for j in range(4)]
        result.extend((fb-rb,fo-ro,fo-fb,ro-rb,(fo-ro)-(fb-rb)))
    for effect in (rise,levels[...,2]-levels[...,4],levels[...,3]-levels[...,4]):
        result.append(np.mean(effect[...,0,:]-effect[...,1,:],axis=-1))
    return np.stack(result,axis=-1)

def noise(code,stream):
    """Common random numbers across solver settings. Independent calibration and null trials."""
    s = SCENARIOS.index('read5' if code=='adversary' else code)
    rng = np.random.default_rng([SEED,s,stream])
    errors = np.zeros((N,2,4,5))
    per_arm = (N,1,4,1)
    def uniform(a,shape):
        return rng.uniform(-a,a,size=shape)
    if code in ('read1','read5','read20','combined','adversary'):
        a = dict(read1=1.,read5=5.,read20=20.,combined=5.,adversary=5.)[code]
        errors += uniform(a,errors.shape)
    if code in ('jitter','bracket','combined'):
        errors += uniform(.01,errors.shape)*(BRACKET_SLOPE if code=='bracket' else NOMINAL_SLOPE)
    if code in ('common','combined'):
        errors += uniform(150.,(N,1,1,1))*DRIFT
    if code in ('separate','combined'):
        errors += uniform(150.,per_arm)*DRIFT
    if code in ('reference','combined'):
        errors += uniform(1000.,per_arm)
    if code in ('thermal','combined'):
        errors += uniform(5.,per_arm)*THERMAL
    if code=='adversary' and stream>=2:
        errors += TRAP
    phase = uniform(95.5,per_arm) if code in ('combined','q191') else None
    return errors,phase

def observe(v,disturbance):
    shifts,phase = disturbance
    y = v+shifts
    if phase is not None:
        y = 191.*np.rint((y+phase)/191.)-phase
    return paired(y)
