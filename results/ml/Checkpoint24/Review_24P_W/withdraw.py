"""Remove each experimental input branch. No substitution across disjoint targets."""
from pathlib import Path
import io,csv,sys,gzip
base=Path(__file__).resolve().parent
def rows(key):
    return list(csv.DictReader(io.StringIO(gzip.decompress((base/key).read_bytes()).decode())))
def withdraw(electrode,cell):
    sim=rows('physics/screen.csv.gz')
    d=dict(keep_Kuhn=int(electrode),keep_Kim=int(cell))
    for v in sim:
        if v['history']=='A' and v['effect']=='F-R_B'and v['unit']=='uV' and v['outcome']=='load':
            d['D'+v['parent']+'_blocked_A_uV']=v['p0']
    assert len(d)==6
    d['coupled_fixed_Q_mV']=d['coupled_secant_Q_mV']=d['secant_area_gain_uV']='NA'
    d['dual_null_screen_with_prior_RC']='NA'
    if electrode:
        scores=rows('kuhn/case.csv.gz')
        def mae(k,t):
            q=[float(r['Q'])for r in scores if r['mode']==k and r['model']==t and int(r['pulse'])>=25]
            assert len(q)==12
            return sum(q)/12
        e=mae('secant','coupled')
        d.update(coupled_fixed_Q_mV=mae('fixed','coupled'),coupled_secant_Q_mV=e,secant_area_gain_uV=1000*(mae('secant','sphereA')-e),dual_null_screen_with_prior_RC='conditional')
    d['MJ1_all_3C_quad37_mAh']=d['MJ1_all_3C_quad37_A']=d['MJ1_lower_3C_quad37_mAh']=d['MJ1_lower_3C_quad37_A']='NA'
    if cell:
        s=rows('mj1/scores/primary.csv.gz')
        for reg in ('all','lower'):
            z=[r for r in s if r['step']=='36'and r['regime']==reg and r['form']=='quadratic'and r['model']=='be37']
            assert len(z)==4
            for m,t in [('mAh','Q_abs_mAh'),('A','taper_MAE_A')]:
                d['MJ1_'+reg+'_3C_quad37_'+m]=sum(float(r[t])for r in z)/4
    d['validated_incremental_3D_claim']='no' if cell or electrode else 'untestable'
    return {k:('%.9g'%v if isinstance(v,float)else v)for k,v in d.items()}
if __name__=='__main__':
    result=[withdraw(*b)for b in [(1,1),(0,1),(1,0),(0,0)]]
    f=io.StringIO()
    out=csv.DictWriter(f,fieldnames=list(result[0]),lineterminator='\n');out.writeheader();out.writerows(result)
    if '--emit' in sys.argv:Path(sys.argv[-1]).write_bytes(f.getvalue().encode())
    else:assert (base/'source_removals.csv').read_bytes()==f.getvalue().encode()
    print(f.getvalue())
