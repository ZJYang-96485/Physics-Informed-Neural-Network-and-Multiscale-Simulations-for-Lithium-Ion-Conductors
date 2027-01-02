"""Compact diagnostic summary. Verify locked results before reporting empirical checks."""
import argparse,json,statistics as st
from pathlib import Path
import panel
from run_panel import read
from verify import check

def summarize(path):
    locked=read(path,'lock.rcpt')
    out=panel.score(path,locked['lock_sha256'])
    check(out==read(path,'scores.rcpt'),'replay mismatch')
    summary={}
    rr=list(panel.rows(path,True))
    for group,seeds in panel.GROUPS.items():
        recs=[read(path,f'{s}_fine.rcpt') for s in seeds]
        tab={}
        for ev in ['240','242']:
            errors=[r['arms'][h]['field_errors'][ev] for r in recs for h in 'AB']
            def stats(v):
                v=[z for z in v if z is not None]
                return {'defined':len(v),'maximum':max(v,default=None),'median':st.median(v) if v else None}
            e=dict(arms=len(errors),vector_pct=stats(x['vector_error_pct'] for x in errors),
                   angle_deg=stats(x['mean_angle_deg'] for x in errors),
                   angular_coverage_pct=stats(x['angular_volume_pct'] for x in errors))
            for j,k in enumerate('xyz'):
                e[k+'_pct']=stats(x['xyz_error_pct'][j] for x in errors)
                e[k+'_absolute']=stats(x['xyz_rms_error'][j] for x in errors)
                e[k+'_share_squared_pct']=stats(x['xyz_squared_error_share_pct'][j] for x in errors)
            tab[ev]=e
        z=dict(field_summary=tab,parents=len(seeds),
               median_coarse_receipt_s=st.median(read(path,f'{s}_coarse.rcpt')['seconds'] for s in seeds),
               median_verification_receipt_s=st.median(r['seconds'] for r in recs))
        if group!='train':
            context='power_AminusB' if group=='blind' else 'uniform_AminusB'
            z['ML']={}
            for m,b in out['by_cohort'][context].items():
                use=[a for a in rr if a['context']==context and a['metric']==m and a['split']=='blind']
                g=b['geometry_ridge']
                baselines=['raw','offset','ridge']
                best=min(baselines,key=lambda k:b[k]['macro_mae'])
                z['ML'][m]={'best_baseline':best,'macro_mae':{k:b[k]['macro_mae'] for k in baselines+['geometry_ridge']},
                    'parents_improved_vs_best':sum(bool(v<b[best]['parent_mae'][p]) for p,v in g['parent_mae'].items()),
                    'median_numerical_sensitivity':st.median(float(a['allowance']) for a in use),
                    'eligible_pairs':b['eligible_pairs'],'unresolved_pairs':b['unresolved_pairs'],
                    'pairs_correct':{k:b[k]['pairs_correct'] for k in baselines+['geometry_ridge']}}
        summary[group]=z
    return summary
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--receipts',type=Path,required=True)
    print(json.dumps(summarize(ap.parse_args().receipts),allow_nan=False,indent=2))
