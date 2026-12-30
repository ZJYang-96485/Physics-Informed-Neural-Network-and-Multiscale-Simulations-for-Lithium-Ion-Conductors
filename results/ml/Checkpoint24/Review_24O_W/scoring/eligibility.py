"""Bounded local P2 provenance screen. Reads file names, published methods and registry columns only."""
import argparse, csv, hashlib, json, re
from pathlib import Path

args = argparse.ArgumentParser(description=__doc__)
args.add_argument('--root',type=Path,required=True,help='directory containing prior Windows checkpoint trees')
args.add_argument('--prior',type=Path,required=True,help='24N review directory')
a = args.parse_args()
names = {'E':'run_20261217_115949','F':'run_20261217_211407','G':'run_20261219_125107',
         'H':'run_20261219_192323','I':'run_20261220_011710','J':'run_20261220_134917',
         'KB0':'run_20261220_225632','KB':'run_20261221_014115','MW':'run_20261228_171038'}
roots = {k:a.root/f'24{k}_Work'/v for k,v in names.items()}
roots.update(K8=a.root/'24KB_8h/run_20261227_180152',LW=a.root/'24LW/run_20261227_222819',
             MI=a.root/'MIW/run_20261228_141819',N=a.prior)
def doc(key):
    root,relative = key.split('/',1)
    return roots[root]/relative
def records(key):
    with doc(key).open('r',encoding='utf-8-sig',newline='') as f:
        yield from csv.DictReader(f)
def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

sources = ['MI/cache/A.json','MI/cache/B.json','MI/cache/C.json','MI/cache/EAdditional_tests.md',
           'MI/MI_W/sources.csv','MI/MI_W/eligibility/members.csv','N/electrode/lineage.csv',
           'N/electrode/lineage.md','G/results/Source_screen.csv','H/results/Source_screen.csv',
           'J/reports/Measurements.md','J/reports/Methods.md','J/results/Candidates.csv',
           'J/results/Geometry.csv','J/roster.csv','KB/results/exposure.csv','LW/parent_decisions.csv',
           'MW/history/geometry_lineage.csv','MW/history/screen.py','MI/MI_W/history/input/fresh_lock.json',
           'MI/MI_W/scripts/kernel/shape.py','N/exposure.csv']
for key in sources:
    print(key,sha(doc(key)))
for key in ('MI/cache/A.json','MI/cache/B.json','MI/cache/C.json'):
    record = json.loads(doc(key).read_bytes())
    print(key,'id',record['id'],'count',len(record['files']),'GITT members',
          [f['key'] for f in record['files'] if 'gitt' in f['key'].lower()])
for key in ('G/results/Source_screen.csv','H/results/Source_screen.csv'):
    rows = list(records(key))
    hits = [(r['doi'],r['title'][:80]) for r in rows if re.search(r'GITT|galvanostatic intermittent',r['title'],re.I)]
    cc = sorted(set(d for d,t in hits if 'cathode' in t.lower()))
    print(key,len(rows),'GITT titles',len(hits),'cathode DOIs',cc)
    print('Cathode titles',sorted(set(t for d,t in hits if 'cathode' in t.lower())))
for key in ('J/results/Candidates.csv','J/roster.csv','J/results/Geometry.csv','KB/results/exposure.csv',
            'LW/parent_decisions.csv','MW/history/geometry_lineage.csv'):
    rows = list(records(key))
    groups = sorted({int(row['parent'].lstrip('D')) for row in rows})
    print(key,'parents',len(groups),groups[0],groups[-1],'57 entries', [row for row in rows if row['parent'].lstrip('D')=='57'][:1])
lock = json.loads(doc('MI/MI_W/history/input/fresh_lock.json').read_bytes())
print('24M lock train and test',lock['train'],lock['test'])
for key in ('E/recalc/cache','MI/cache'):
    entries = sorted(p.name for p in doc(key).iterdir() if p.is_file())
    print(key,'files',len(entries),'parquet/gitt',[n for n in entries if re.search('parquet|gitt|cathode',n,re.I)])

# Shallow list of public-facing summaries, cohort maps, job manifests, and generator scripts.
names = re.compile(r'roster|lineage|candidates|expos|prior_geometry|geometry_lineage|manifest|sha256|cohort|protocol|seed|parent|split|registr|source_ledger|screen|admission|methods|decisions',re.I)
target = re.compile(r'(?<![a-z0-9])(?:D?0*240415(?:[RF][OB]?)?|24400415|24410415)(?![a-z0-9])',re.I)
nongeom = re.compile(r'(?<![a-z0-9])(?:D0*57(?:[RF][OB]?)?|24160057|24170057)(?![a-z0-9])',re.I)
paths = set()
for k,base in roots.items():
    b = base/'MI_W' if k=='MI' else base
    for sub in ('','results','protocol','receipts','checks','src','scripts','scripts/kernel','history','reports','review','solver','numerics'):
        folder = b/sub
        if not folder.is_dir():
            continue
        for path in folder.iterdir():
            if path.is_file() and not path.is_symlink() and path.stat().st_size < 3*2**20 and (
                path.suffix=='.py' or (path.suffix.lower() in ('.md','.csv','.json','.txt','.sha256') and names.search(path.name))):
                paths.add((k,path.relative_to(b).as_posix(),path))
for name,rx in [('D240415',target),('D57',nongeom)]:
    found = []
    catalog = hashlib.sha256()
    for k,key,path in sorted(paths):
        buf = path.read_bytes()
        catalog.update(f'{k}/{key} {hashlib.sha256(buf).hexdigest()}\n'.encode())
        text = buf.decode('utf8',errors='replace')
        if rx.search(key) or rx.search(text):
            found.append(k+'/'+key)
    print(name,'n',len(paths),'catalog',catalog.hexdigest(),'hit files',len(found),found[:25])
