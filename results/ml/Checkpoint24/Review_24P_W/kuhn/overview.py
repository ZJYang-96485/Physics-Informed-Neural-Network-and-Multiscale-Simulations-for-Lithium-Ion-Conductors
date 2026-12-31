"""Compact 2327 decision table from the portable review."""
from pathlib import Path
import csv,gzip,json,statistics

HERE=Path(__file__).resolve().parent

def rows(table):
    with gzip.open(HERE/(table+'.csv.gz'),'rt',encoding='utf8',newline='') as f:
        return [{k:(None if v=='' else number(v)) for k,v in row.items()}for row in csv.DictReader(f)]

def number(s):
    try:return float(s)
    except ValueError:return s

def display():
    s={(r['mode'],r['model'],r['block']):r for r in rows('summary')}
    p=rows('sensitivity')
    print('Mean absolute errors in mV, grouped by pulse')
    for model in ('B','RC','sphereA','sphereV','m37','robin','coupled'):
        for mode in ('fixed','secant'):
            table=[s[mode,model,b] for b in ('fit','diagnostic','evaluation','higher','lower')]
            print(model,mode,'Q fit/diag/eval/high/low D Y',' '.join('%0.6f'%v for v in [*[r['Q']for r in table],table[2]['D'],table[2]['Y']]))
    for r in p:
        if r['model']=='coupled' and r['metric']=='Q' and r['control']!='RC' and r['block'] in ('evaluation','higher','lower'):
            print('coupled',r['mode'],r['block'],r['control'],'gain guard obs num T physical_other anchor',' '.join('%.6f'%r[k] for k in ('gain','guard','observation','numerical','thermal','physical_other','anchor')))
    ev=rows('events');g=rows('groups');late=rows('late');sec=rows('secants')
    print('pulse remaining, lost, slope, Q fixed Q secant and origin comparison')
    c=rows('case')
    for z in ev[24:]:
        fixed,new=[next(r for r in c if r['pulse']==z['pulse'] and r['model']=='coupled' and r['mode']==mode) for mode in ['fixed','secant']]
        print('%2d %8.5f %8.5f %9.4f %8.5f %8.5f %9.2g'%(z['pulse'],z['remaining_mV'],z['lost_mV'],sec[int(z['pulse'])-1]['slope_mV_mAh'],fixed['Q'],new['Q'],new['origin_Q']-new['Q']))
    for col,table in [('gap_s',ev),('T_min_C',g),('T_max_C',g),('max_dt_s',g),('prior_gap_s',g),
                      ('last300_mV',late),('noise_mV',late),('late_mV_per_s',late),('mode_nonzero_uV',late),
                      ('n_union',late),('longest_v_constant_rows',g)]:
        a=[r[col] for r in table]
        print(col,min(a),statistics.median(a),max(a))
    print('Late plateaus (zero first-difference MAD)',sum(r['noise_mV']==0 for r in late))
    print('Exact Wh minus trapezoid Wh',-sum(r['energy_diff_Wh'] for r in g))
if __name__=='__main__':display()
