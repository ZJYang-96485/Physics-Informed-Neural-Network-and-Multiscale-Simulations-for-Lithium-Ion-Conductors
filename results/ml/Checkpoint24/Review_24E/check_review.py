"""Check the 24E review files and recalculate the decision counts without external packages."""
from pathlib import Path
import csv, hashlib, json, re, statistics
from urllib.parse import unquote
root=Path(__file__).resolve().parent
def rows(rel):
    with (root/rel).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def require(v,why):
    if not v: raise ValueError(why)
def digest(rel):
    return hashlib.sha256((root/rel).read_bytes()).hexdigest()
def read(rel):
    return json.loads((root/rel).read_text(encoding='utf8'))
links=0
files=rows('Review_manifest.csv')
for r in files:
    name=r['file']
    f=root/name
    require(f.resolve().is_relative_to(root) and f.stat().st_size==int(r['bytes']) and digest(name)==r['sha256'],name)
    if f.suffix=='.md':
        for url in re.findall(r'\]\((?!https?://)([^)]+)\)',f.read_text(encoding='utf8')):
            link=(f.parent/unquote(url.split('#')[0])).resolve()
            require(link.is_relative_to(root) and link.exists(),url)
            links+=1
for f in (root/'figures/sources').glob('*.json'):
    for key,h in read(f)['data'].items():
        require(digest(key)==h,key)
    for ext in ['pdf','svg','png']:
        require((root/'figures'/(f.stem+'.'+ext)).is_file(),f.stem)
for lock,key,table in [('forecast','forecasts','Forecasts.csv.gz'),('directional','sha','Frozen_G.csv'),('profiles','csv','Projected.csv.gz'),('spatial_scores','forecast','Spatial_frozen.csv'),('rest','hash','Relaxation_frozen.csv')]:
    require(read('locks/'+lock+'.json')[key]==digest('results/'+table),lock)
print('Verified',len(files),'SHA-256 entries and',links,'local links.')
def group(k):
    return rows('results/'+k+'.csv')
def avg(x,key):
    return statistics.mean(float(r[key]) for r in x)
allcases=[]
for key,count in [('All_comparisons',50),('Extended_comparisons',180)]:
    cases={}
    for r in group(key):
        index=tuple(r[k] for k in ['parent','form','depth','event'])
        fields=all(float(r[k])<.10 for k in ('J','c','hot_motion')) and min(float(r[k]) for k in ('hot','cold'))>=.5
        signed=all(float(r[k+'_rel'])<.10 and r[k+'_resolved']=='True' for k in ('Jx','Jy','Jz'))
        require(fields==(r['original']=='True') and signed==(r['xyz']=='True'),index)
        cases.setdefault(index,{})[r['change']]=fields and signed
    require(len(cases)==180 and all(set(v)=={'mesh','step'} for v in cases.values()),key)
    passed=sum(all(v.values()) for v in cases.values())
    require(passed==count,key)
    allcases.append(set(cases))
    print(key,passed,'of',len(cases),'pass all numerical screens.')
require(allcases[0]==allcases[1],'Event mismatch')
for name,mae in [('coarse',.157),('ridge',.047)]:
    a=[r for r in group('Fine_spatial') if r['target']=='rms' and r['model']==name and r['eligible']=='True']
    require(len(a)==12 and round(avg(a,'absolute'),3)==mae,name)
for name,mae in [('particle',85.53),('rate',25.83)]:
    a=[r for r in group('Kim_cells') if float(r['rate'])==3 and r['model']==name]
    require(len(a)==4 and round(avg(a,'abs_state_mAh'),2)==mae,name)
k=[r for r in group('Cell_checks') if r['variant']=='core' and r['p'].startswith(('D17','D18'))]
require(len(k)==12 and all(round(float(r['SOC900']),2)==58.51 and float(r['t80'])>900 for r in k),'deadline')
require(len(group('Decisions'))==6 and len(list((root/'figures/sources').glob('*.json')))==14,'review count')
print('Verified RMS flux, 3C charge MAE and the 10 A deadline. Two independent synthetic grain networks.')
