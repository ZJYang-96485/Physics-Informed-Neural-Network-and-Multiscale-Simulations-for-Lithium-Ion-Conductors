"""Descriptive readouts for 2327, using only the portable tables."""
from overview import rows
from statistics import median,mean
from collections import Counter
import math

def display():
    g=rows('groups');e=rows('events');late=rows('late')
    print('Native archive checks')
    print('rows',sum(r['n'] for r in g),'U range',min(r['U_min_V'] for r in g),max(r['U_max_V'] for r in g))
    print('Long pauses',[(p['pulse'],p['rest_s'])for p in e if p['rest_s']>8000])
    print('Temperature extrema C',min(r['T_min_C'] for r in g),max(r['T_max_C']for r in g))
    for m in ('Charge','Pause'):
        z=[r for r in g if m+':' in r['metadata']]
        steps=[int(r['n'])-1 for r in z]
        print(m,'voltage repeat fraction',sum(r['v_repeats']for r in z)/sum(steps),
              'longest run',max(r['longest_v_constant_rows'] for r in z),
              'max internal separation',max(r['max_dt_s']for r in z),
              'voltage step modes',Counter(r['native_step_mode_uV']for r in z),
              'post-2s largest U or T step',max(r['late_max_jump_uV']for r in z),max(r['late_max_temp_C']for r in z))
    print('Low temperature groups',[(int(r['group']),r['T_min_C'],r['T_max_C'])for r in g if r['T_min_C']<25.55])
    print('Top repeated extrema',[(int(x['group']),x['n_U_low'],x['n_U_high'],x['U_min_V'],x['U_max_V']) for x in sorted(g,key=lambda row:max(row['n_U_low'],row['n_U_high']),reverse=True)[:4]])
    print('Post-load pauses C and Wh',sum(x['Q_mAh']for x in g if 'Pause' in x['metadata'])*3.6,sum(x['Wh']for x in g if 'Pause' in x['metadata']))
    print('Max relative sustained I command difference',max(abs(r['median_A']/r['nominal_A']-1) for r in e))
    print('Nonzero late jitter',[(r['pulse'],r['noise_mV']) for r in late if r['noise_mV']!=0])
    print('Voltage decomposition 27 to 36')
    for key in ('loaded_rise_mV','remaining_mV','lost_mV'):
        print(key,e[26][key],e[-1][key],e[-1][key]-e[26][key])
    print('Initial, middle, final charge-third mean signed errors, Q MAE and mean signed terminal/remaining/lost errors')
    for r in rows('summary'):
        if r['model']=='coupled'and r['block']in ('evaluation','higher','lower','omit_1_10','omit_11_26','omit_27_36'):
            print(r['mode'],r['block'],*[round(r[k],6)for k in ('early_bias','middle_bias','late_bias','Q','rise_err','remaining_err','lost_err')])
    print('Evaluation (Q,D,Y) with no gain calibration vs matched')
    for r in rows('summary'):
        if r['model'].startswith(('coupled','sphereA'))and r['mode']=='fixed'and r['block']=='evaluation':
            print(r['model'],*[round(r[k],5)for k in ('Q','D','Y')])
    print('Maximum kit-origin effect on Q',max(abs(r['Q']-r['origin_Q'])for r in rows('case')if r['mode']=='secant'))
    for r in rows('sensitivity'):
        if r['mode']=='secant'and r['block']=='evaluation'and r['control']=='sphereA'and r['model']=='coupled':
            print(r['metric'],'gain guard positive numerical T expanded anchor',*[r[k]for k in ('gain','guard','positive','numerical','thermal','expanded','anchor')])
if __name__=='__main__':display()
