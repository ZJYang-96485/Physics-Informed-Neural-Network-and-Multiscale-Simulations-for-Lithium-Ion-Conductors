"""Read-only replay from the portable material register. Python standard library only."""
from pathlib import Path
from collections import Counter, defaultdict
import csv, gzip, json, math, re, statistics

BASE=Path(__file__).resolve().parent
F=96485.33212
C=63104
X0=.7949617296261753
VOL=48.66523462787968
OUTER=74.84315843209741
SLOT=14.978108850165544

def rows(path):
    op=gzip.open if path.suffix=='.gz' else open
    with op(path,'rt',encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def dft(d):
    data=rows(BASE/'profiles.csv.gz')
    assert len({r['source_record_id'] for r in data})==len(data)==1681
    ref=d['bridge']
    assert ref['sha256']==next(r['sha256'] for r in rows(BASE/'sources.csv') if r['id']=='22N')
    ratios=Counter()
    silica=[]
    worst=nimg=inside=directional=0
    for r in data:
        e=list(map(float,r['from_first_eV'].split()))
        nimg+=len(e)
        assert e[0]==0 and len(e)>=3 and all(math.isfinite(x) for x in e)
        assert re.fullmatch('[a-f0-9]{64}',r['trajectory_sha256'])
        k=r['source_record_id'].split(':')[1].split('_')[0]
        worst=max(worst,abs(max(e)-min(e)-float(r['target_eV'])),
                  abs(max(e)-e[0]-float(r['forward_eV'])),abs(max(e)-e[-1]-float(r['reverse_eV'])))
        inside+=min(e)<min(e[0],e[-1])
        directional+=r['strict_directional_barrier_qualified'].lower()=='true'
        if r['candidate_id']=='LMSO':
            silica.append(dict(parent=k,space_group=r['spacegroup_symbol'],profile_range_eV=float(r['target_eV'])))
        parts={s[:2]:float(s[2:]) for s in r['normalized_composition'].split() if s[:2] in ('Ni','Mn','Co')}
        if len(parts)==3:
            ratios[tuple(round(parts[x]/sum(parts.values()),6) for x in ('Ni','Mn','Co'))]+=1
    print('22N profiles',len(data),'parents',len(set(x['source_record_id'].split('_')[0] for x in data)),
          'images',nimg,'internal minima',inside,'max absolute range or endpoint discrepancy (eV)',worst)
    print('Ni/Mn/Co ratios',dict(ratios))
    assert worst<1e-10 and nimg==9261 and directional==0
    assert dict(sha256=ref['sha256'],profiles=len(data),qualified_directional=directional,
                Ni_Mn_Co_paths=sum(ratios.values()),Ni_Mn_Co_normalized={str(k):v for k,v in ratios.items()},
                exact_TM_ratio_811=ratios[.8,.1,.1],exact_TM_ratio_831205=ratios[.83,.05,.12],
                orthosilicate_profiles=silica)==ref
    by_id={r['source_record_id']:r for r in data}
    for h in d['hits']:
        x=by_id[h['record']]
        assert x['formula']==h['formula'] and abs(float(h['range_eV'])-float(x['target_eV']))<1e-8
    assert sum(h['material']=='Li2MnSiO4' for h in d['hits'])==5
    assert len(d['lmso'])==4 and all(v=={'Li':31,'O':64,'Si':16,'Mn':16} for v in d['lmso'].values())
    e=[float(r['eV']) for r in d['bands']['CI5']['images']]
    assert e.index(max(e))==2 and max(float(r['error']) for r in d['bands']['CI5']['images'])<.025
    assert len(d['migration'])==2
    for r in d['migration']:
        assert r['material']=='LiCoO2' and r['direction']=='basal' and float(r['x'])==.75
        assert abs(max(e)-e[0 if r['initial']=='A' else -1]-float(r['barrier_eV']))<1e-10
    populated=[r for r in d['tensors'] if r['Dxx'] and r['Dyy'] and r['Dzz']]
    assert len(populated)==1 and populated[0]['observable']=='tracer' and float(populated[0]['T_K'])==673.15
    assert all(not (r['Dxx'] or r['Dyy'] or r['Dzz']) for r in d['tensors'] if r['observable']=='chemical')
    assert sum(float(r['ps']) for r in d['exposure'])==80 and sum(int(r['hops']) for r in d['exposure'])==0
    print('23V CI5 energy rise (eV)',max(e)-e[0],max(e)-e[-1],'complete tracer tensors',len(populated))

def section(d):
    e=d['ebsd']
    assert sum(g['patch_pixels'] for g in e['grains'].values())==256
    poles=[]
    for key in ('26712','30428'):
        g=e['grains'][key]
        m=g['rotation']
        for i in range(3):
            for j in range(3):
                assert abs(sum(m[k][i]*m[k][j] for k in range(3))-(i==j))<2e-7
        det=sum(m[0][i]*(m[1][(i+1)%3]*m[2][(i+2)%3]-m[1][(i+2)%3]*m[2][(i+1)%3]) for i in range(3))
        assert abs(det-1)<2e-7
        pole=[a[2] for a in m]
        bank=[float(g['row']['c'+x]) for x in 'xyz']
        assert all(abs(a+b)<2e-7 for a,b in zip(pole,bank))
        assert all(abs(pole[i]*pole[j]-bank[i]*bank[j])<2e-7 for i in range(3) for j in range(3))
        poles.append(pole)
    angle=math.degrees(math.acos(abs(sum(x*y for x,y in zip(*poles)))))
    seg=[float(r['interior_median_diameter_um']) for r in e['segmentation']]
    assert abs(angle-float(e['boundary']['c_axis_only_deg']))<1e-5
    print('23S to 24F unsigned pole separation (deg)',angle,'segmentation medians (um)',min(seg),max(seg))

def geometry():
    folder=BASE.parent/'simulation'
    data=rows(folder/'grains.csv')
    diameters=[]
    distributions=defaultdict(list)
    for r in data:
        diameter=(6*float(r['volume_um3'])/math.pi)**(1/3)
        assert abs(diameter-float(r['d_sphere_um']))<1e-10
        assert r['F_slow']=='xyz'[min(range(3),key=lambda i:abs(float(r['site_'+'xyz'[i]+'_um'])))]
        assert r['R_slow'] in ['x','y','z']
        diameters.append(diameter)
        distributions[(r['parent'],r['placement'])].append(r)
    for group in distributions.values():
        assert len(group)==9
        for name,value in [('volume_um3',VOL),('outer_um2',OUTER),('slot_um2',SLOT)]:
            assert abs(sum(float(r[name]) for r in group)-value)<1e-8
    for r in rows(folder/'caps.csv'):
        assert abs(float(r['boundary_um'])*int(r['sign'])-1.80957472714135)<1e-10
    print('64^3 grain records',len(data),'diameters (um)',min(diameters),statistics.median(diameters),max(diameters))
    print('particle equivalent diameter (um)',(6*VOL/math.pi)**(1/3),
          'outer remaining',1-SLOT/OUTER,'reduced area',OUTER-SLOT,'open area',OUTER+SLOT)

def scales(d):
    assert all('NCM-831205' in x['working'] and 'LiNi0.83Co0.12Mn0.05O2' in x['working']
               and 'µm 73' in x['working'] and x['member'] for x in d['kuhn'])
    assert '74e-6' in d['lg_mj1_lines']['1350']
    for h in (74,73):
        va=math.pi*.009**2*h*1e-6*.77*.92
        load=VOL*1e-18/va*.001
        q=.1425/(F*C*va)
        print(h,'um  Va (m3)',va,'Ip (A at 1 mA)',load,'q',q,'Xend',X0-q,'mAh/unit filling',F*C*va/3.6)
    print('C0 (mol/m3)',C*X0,'Cwindow (mol/m3)',3600*52.6/(F*.77*.92*74e-6))
    index=d['kim_initial']
    print('Kim initial workbook T1 range (degC)',min(float(r['T1 min(degC)']) for r in index),
          max(float(r['T1 max(degC)']) for r in index))
    p=d['chen2020']
    xn0,xn1,xp1,xp0=d['model']['stoich']
    assert abs(.9*xp0+.1*xp1-X0)<1e-12
    capacity=d['model']['model_window_Ah']
    for side,span in [('Negative',xn1-xn0),('Positive',xp0-xp1)]:
        value=(p['Electrode height [m]']*p['Electrode width [m]']*p[side+' electrode thickness [m]']
               *p[side+' electrode active material volume fraction']*p['Number of electrodes connected in parallel to make a cell']
               *p['Maximum concentration in '+side.lower()+' electrode [mol.m-3]']*F*span/3600)
        print(side,'capacity (Ah)',value)
        assert abs(value-capacity)<1e-7
    print('10 A bound from 10% at 900 s',.1+2.5/capacity,'required mean (A)',.7*capacity*4)

def main():
    if not __debug__:
        raise RuntimeError('Run without -O so the assertions are active.')
    d=json.loads((BASE/'register.json').read_bytes())
    dft(d)
    section(d)
    geometry()
    scales(d)
    print('Materials replay passed')
if __name__=='__main__':
    main()
