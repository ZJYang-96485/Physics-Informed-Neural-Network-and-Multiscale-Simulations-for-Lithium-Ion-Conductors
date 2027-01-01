"""Independent read-back checks for compact event records and case provenance."""
from location import *
from itertools import product
import csv
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def verify_archive(data,p):
    z=json.loads((ROOT.parent/'sources.json').read_bytes())
    assert len(z['required_kit_pins'])==18 and len(z['published_plans'])==6
    for d in [z['sha256'],z['published_plans']]:
        for k,h in d.items():assert sha(p/k)==h,k
    for row in (p/'SHA256SUMS.txt').read_text().splitlines():
        if row:assert sha(p/row[66:].lstrip('* '))==row[:64]
    nums=0
    for r in json.loads(gzip.decompress((p/'physics/cases.json.gz').read_bytes())).values():
        if r['tag']!='base' or r['law']!='coupled' or r['strict'] or r['n']==32:continue
        k=key(r['parent'],r['arm'][1],r['arm'][0],r['hist'],r['n'],r['d'],r['sub'])
        compare(data[k],r,True);nums+=1
        if data[k]['source']=='24P':
            for a,b in zip(r['events'],data[k]['events'],strict=True):
                assert all(b[n]==v for n,v in a.items())
            assert data[k]['audit']==r['audit']
    assert nums==192
    ref=list(csv.DictReader(io.StringIO(gzip.decompress((p/'physics/screen.csv.gz').read_bytes()).decode())))
    ref={(int(r['parent']),r['history'],r['effect'][-1],r['outcome']):r for r in ref if r['effect']in ('F-R_O','F-R_B')and r['unit']=='uV'}
    delta=[]
    for row in csv.DictReader(io.StringIO(gzip.decompress((ROOT/'endpoints.csv.gz').read_bytes()).decode())):
        k=int(row['parent']),row['history'],row['mask'],row['outcome']
        if k in ref:
            for col in ['p0','p1','endpoint']:delta.append(abs(float(row[col])-float(ref[k][col])))
    assert len(delta)==240 and max(delta)<1.e-5
    print('24P archive, 192 controls and 240 recorded terms',max(delta))
def main():
    z=load()
    if len(sys.argv)>1:verify_archive(z,Path(sys.argv[1]))
    old=json.loads((ROOT/'reproduction.json').read_bytes())
    assert sum(r['source']=='24P' for r in z.values())==old['historical']
    assert len(old['recomputed'])+old['historical']==192
    assert old['matched_controls']==240 and old['max_abs_uV']<1.e-5
    assert sha(ROOT/'surface.py')==json.loads((ROOT/'surface_plan.json').read_bytes())['sha']
    checks=json.loads((ROOT/'controls.json').read_bytes())
    for i in 'IXZ':
        k=key(48,i,'F','A',32,0,1)
        assert compare(z[k],z['48_BF_A_32_0_1_base'])==checks[k]
    cr=json.loads(gzip.decompress((ROOT/'cross.json.gz').read_bytes()))
    assert len(cr)==6
    for k,u in cr.items():
        assert compare(u,z[k.removeprefix('cross_')],True)==checks[k]
    manufactured=s.manufactured()
    d={}
    for k,u in z.items():
        p,m,f,h,n,b,ss,t=describe(k)
        if u['source']=='new':assert u['id']==k
        assert t=='base' or n==32
        if m in 'PNHL':
            assert abs(u['cap']['boundary_um']-(1 if m in 'PH'else -1)*1.809574727141354)<1.e-10
        for r in u['events']:
            assert abs(r['outer_A']+r['slot_A']-r['particle_A'])<1.e-20
            if u['source']=='new':
                assert abs(r['slot_pos_A']+r['slot_neg_A']-r['slot_A'])<1.e-20 and r['slot_pos_A']>=0>=r['slot_neg_A']
        g=p,m,f,n,b
        assert d.setdefault(g,u['geometry'])==u['geometry']
    x=json.loads((ROOT/'exposure.json').read_bytes())
    assert x['selected']==[240418,240419,240420,240421]
    for q in x['candidates']:
        sites,axes=shape.sites(q['id'])
        assert not q['matches'] and hashlib.sha256(sites.tobytes()).hexdigest()==q['sha_sites']
        assert {k:v.tolist()for k,v in axes.items()}==q['axes']
        assert shape.make(32,0,q['id'],'F','O').digest==q['geometry']
    for p,h,m,f in product((48,240416,240415,240417,*x['selected']),'AB','BOS','FR'):
        assert key(p,m,f,h,32,0,1) in z
        if p in x['selected'][2:]:continue
        for n,ss in [(48,1),(48,2),(64,1)]:
            for b in [0,1]:
                assert key(p,m,f,h,n,b,ss) in z
                if p in [48,240416]:assert all(key(p,o,f,h,n,b,ss)in z for o in 'PN')
    print('Verified new geometries, full mandatory factorial, sign audits, manufacture, controls and repeated geometry',len(d))
if __name__=='__main__':main()
