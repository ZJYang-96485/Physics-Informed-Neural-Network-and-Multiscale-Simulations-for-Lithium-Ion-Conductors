"""Small offline consistency check, Python 3.11+, standard library only."""
import math, csv, gzip, hashlib, json, lzma, io, sys
from collections import Counter
from pathlib import Path
from statistics import fmean
from zipfile import ZipFile
ROOT = Path(__file__).resolve().parent
assert __debug__
def table(name):
    with (gzip.open if name.endswith('.gz') else open)(ROOT/name,'rt',encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))

def near(x,y):
    assert math.isclose(float(x),float(y),rel_tol=1e-8,abs_tol=1e-8),(x,y)

def check():
    plan = json.loads((ROOT/'plan.json').read_bytes())
    for k,v in plan['code'].items():
        assert hashlib.sha256((ROOT/k).read_bytes()).hexdigest()==v
    with ZipFile(io.BytesIO(lzma.decompress((ROOT/'2327.npz.xz').read_bytes()))) as z:
        assert len(z.namelist())==51 and z.testzip() is None
    p = table('pulses.csv')
    assert [int(r['pulse']) for r in p]==list(range(25,37))
    models = table('pulse_models.csv.gz')
    assert len(models)==168
    reports = table('pulse_omissions.csv')
    assert len(reports)==45
    for r in p:
        for mode in ('fixed','secant'):
            values = {x['model']:float(x['Q']) for x in models if
                x['pulse']==r['pulse'] and x['mode']==mode}
            assert len(values)==7
            near(values['coupled'],r[mode+'_MAE_mV'])
            near(1000*(values['sphereA']-values['coupled']),r[mode+'_gain_uV'])
        near(float(r['secant_MAE_mV'])-float(r['fixed_MAE_mV']),r['change_mV'])
    for report in reports:
        omit = report['omit']
        subset = [x for x in p if x['pulse']!=omit and
                  (omit!='25-26' or int(x['pulse'])>26) and (omit!='27-36' or int(x['pulse'])<27)]
        assert len(subset)==int(report['n'])
        weight = {'equal':None,'charge':'sustained_mAh','counter':'counter_mAh'}[report['weights']]
        w = [float(x[weight]) if weight else 1. for x in subset]
        for k in report:
            if k in p[0]:
                near(report[k],fmean((float(x[k]) for x in subset),weights=w))
    main = table('cells.csv')
    sens = table('sensitivity.csv.gz')
    freeze, = table('freeze.csv')
    assert int(freeze['n'])==len(main)+len(sens)==1864 and len(main)==160
    assert len(table('forecasts.csv.gz'))==int(freeze['leak_tests'])==160
    for x in main:
        near(1000*(float(x['predicted_delta_Ah'])-float(x['measured_delta_Ah'])),x['Q_error_mAh'])
        near(abs(float(x['Q_error_mAh'])),x['Q_abs_mAh'])
        assert float(x['taper_MAE_A'])+1e-9>=abs(float(x['taper_bias_A']))
    idx = {(x['regime'],x['rate_C'],x['model'],x['cell'],x['variant']):x for x in main+sens}
    assert len(idx)==1864
    def vector(record,key,model=None):
        variant = record.get('variant','main')
        cells = [str(c) for c in range(5,9) if str(c) not in record.get('omit','').split()]
        return [float(idx[record['regime'],record['rate_C'],model or record['model'],c,variant][key])
                for c in cells]
    for name,count in [('means.csv',40),('cell_omissions.csv',180),('training.csv.gz',350)]:
        rows = table(name)
        assert len(rows)==count
        for report in rows:
            for k in ('Q_abs_mAh','taper_MAE_A'):
                near(fmean(vector(report,k)),report[k])
    paired = table('paired.csv')
    assert len(paired)==68
    for r in paired:
        a,b = [vector(r,r['metric'],model) for model in (r['control'],'be37')]
        gains = [x-y for x,y in zip(a,b,strict=True)]
        near(fmean(gains),r['mean'])
        deleted = [fmean(gains[:j]+gains[j+1:]) for j in range(4)]
        near(min(deleted),r['LOO_min'])
        near(max(deleted),r['LOO_max'])
        assert int(r['stable'])==int(float(r['lo'])>float(r['half_allowance']) and
            min(deleted)>0 and float(r['challenge_min'])>0)
    print('Experimental tables passed. 12 pulses, 45 weighting and omission summaries,')
    print('160 main and 1704 sensitivity forecasts, 68 paired comparisons. No model rerun.')

if __name__=='__main__':
    check()
