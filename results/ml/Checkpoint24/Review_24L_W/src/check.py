"""Cross-check each claim in the review against the exported numerical tables."""
import csv, hashlib, json, statistics
from datetime import datetime
from pathlib import Path
from math import isclose
from offline import main as verify_evidence

P=Path(__file__).resolve().parents[1]
def rows(path):
    with (P/path).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def main():
    if not __debug__:
        raise RuntimeError('Assertions are required')
    assert (P/'INDEX.sha256').is_file()
    verify_evidence()
    info=json.loads((P/'results/verification.json').read_text())
    data=(P/'protocol/all_forecasts.json').read_bytes()
    lock=json.loads(data)
    assert hashlib.sha256(data).hexdigest()==(P/'protocol/all_forecasts.sha256').read_text().strip()
    assert lock['utc']==info['issued']
    assert datetime.fromisoformat(info['issued'])<datetime.fromisoformat(info['fine'])
    for file,expected in lock['files'].items():
        f=P/file
        if f.is_file():
            assert hashlib.sha256(f.read_bytes()).hexdigest()==expected, file
    runs=rows('results/trials.csv')
    assert len(runs)==info['solves']==980
    assert sum(int(z['steps']) for z in runs)==info['steps']==232820
    cases={z['parent']+z['texture']:z for z in rows('decision_summary.csv')}
    networks={z['parent']:z for z in rows('parent_decisions.csv')}
    assert len(networks)==6 and set(networks)==set(info['cohort'])
    assert len(cases)==12 and set(cases)==set(lock['cases'])=={p+t for p in networks for t in 'FR'}
    selected=[z for z in rows('results/nested.csv') if z['selected']=='True']
    assert len(selected)==96 and all(z['admitted']=='True' and z['t']=='900' for z in selected)
    for method,ref,median,npass in [
        ('direct64','legacy',13.28,0), ('direct64','fix',17.06,0),
        ('matched64','legacy',20.91,0), ('matched64','fix',7.36,12)]:
        group=[z for z in selected if z['method']==method and z['reference']==ref]
        assert len(group)==24
        lookup={(z['p'],z['region']):z for z in group}
        assert len(lookup)==24
        err=[float(z['conservative'])*100 for z in group]
        both={p:all(lookup[p,r]['decision']=='pass' for r in ('all','near')) for p in cases}
        passed=sum(all(both[p+t] for t in 'FR') for p in networks)
        assert round(statistics.median(err),2)==median and sum(both.values())==npass
        print(method, ref, 'median (%)', median, 'cases', sum(both.values()), 'parents',passed)
        if (method=='direct64') != (ref=='legacy'):
            continue
        prefix,tag=('primary','primary') if ref=='legacy' else ('fixed','matched')
        if ref=='fix':
            assert round(max(err),2)==8.85
        for (p,r),z in lookup.items():
            assert isclose(float(cases[p][prefix+'_'+r]),float(z['conservative']),abs_tol=1e-12)
            assert cases[p][prefix+'_'+r+'_status']==z['decision']
            assert cases[p][prefix+'_pass']==str(both[p])
            assert networks[p[:-1]][tag]==str(all(both[p[:-1]+t] for t in 'FR'))
    for limit in ('10','25'):
        margin={z['p']:float(z['margin']) for z in rows('results/fresh_offsets.csv')
                if z['t']=='900' and z['regime']=='independent' and z['limit']==limit}
        assert set(margin)==set(cases)
        assert {p for p in margin if margin[p]<=0}==({'D116R'} if limit=='25' else set())
        assert all(isclose(margin[p],float(cases[p]['margin_'+limit])) for p in margin)
        if limit=='10':
            assert round(min(margin.values()),2)==37.39 and round(min(margin.values())/3,2)==12.46
        print('Offsets through',limit,'nm. Minimum margin (mol/m^3)',min(margin.values()))
    print('PASS for the review summaries')
if __name__=='__main__':
    main()
