"""Run with Python 3.9+ from the extracted review folder, with original Git bytes."""
import csv
import hashlib
import json
import statistics
import zipfile
from pathlib import Path

root = Path(__file__).resolve().parent

def require(test, context):
    if not test:
        raise ValueError(context)

def read(name):
    with (root / 'results' / (name + '.csv')).open(encoding='utf-8', newline='') as handle:
        return list(csv.DictReader(handle))

def one(rows, **conditions):
    matches = [r for r in rows if all(r[k] == v for k, v in conditions.items())]
    require(len(matches) == 1, str(conditions))
    return matches[0]

lines = (root / 'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines()
for line in lines:
    digest, path = line.split('  ', 1)
    f = (root / path).resolve()
    require(f.is_relative_to(root) and hashlib.sha256(f.read_bytes()).hexdigest() == digest, path)
print('Verified', len(lines), 'review files')
lock_file = root / 'results/fresh_lock.json'
lock = json.loads(lock_file.read_text(encoding='utf-8'))
require(hashlib.sha256(lock_file.read_bytes()).hexdigest() == lock_file.with_suffix('.sha256').read_text().strip(), 'lock checksum')
require(lock['train'] == [48] + list(range(111,119)) and lock['test'] == list(range(119,125)), 'network split')
require(hashlib.sha256((root / 'results/fresh_predictions.csv').read_bytes()).hexdigest() == lock['forecasts'], 'frozen predictions')
print('Prediction file matches the recorded forecast hash. Training and test networks are disjoint.')
with zipfile.ZipFile(root / 'W_to_I.zip') as z:
    require(z.testzip() is None and len(z.namelist()) == 34, 'D48 archive')
for tag, decision, expected in [
    ('fresh', 'paired_decisions', [11.38, 3.61, 2.93, 2.44]),
    ('fresh64', 'fresh64_paired_decisions', [11.58, 3.97, 3.47, 2.99])
]:
    scores = read(tag + '_scores')
    pairs = read(decision)
    means = {}
    for model, target, count in zip(('area','ridge_texture','ridge_physics','coarse'), expected, (22,46,48,48)):
        rows = [r for r in scores if r['method'] == model]
        require(len(rows) == 96 and {int(r['parent']) for r in rows} == set(range(119,125)), model)
        grouped = {}
        for row in rows:
            key = (row['parent'], row['arm'], row['wave'])
            grouped.setdefault(key, []).append(row)
        require(len(grouped) == 48 and len([r for r in pairs if r['method']==model]) == 48, model)
        passes = 0
        for (parent, arm, wave), block in grouped.items():
            pair = one(pairs, parent=parent, arm=arm, wave=wave, method=model)
            require(len(block) == 2 and len({r['shift'] for r in block}) == 2, 'placement')
            passed = all(float(r['bound']) < .10 and float(r['worst_switch_mol_m3']) < 631.04 for r in block)
            require(str(passed) == pair['passes'], 'paired decision')
            passes += passed
        means[model] = statistics.mean(float(r['raw']) for r in rows)
        require(passes == count and round(100 * means[model], 2) == target, model)
        print(tag, model, f'{100*means[model]:.2f}%', passes, 'of 48')
    if tag == 'fresh':
        boot = one(read('paired_bootstrap'), baseline='area', model='coarse')
        require(abs(means['area']-means['coarse']-float(boot['gain'])) < 1e-10, 'paired mean gain')
        require([round(100*float(boot[k]),2) for k in ('gain','lo','hi')] == [8.94,5.32,13.09], 'reported interval')
    signs = one(read(tag + '_sign_summary'), method='coarse', measure='t900', kind='texture')
    require((signs['correct'],signs['unresolved'],signs['wrong']) == ('22','2','0'), 'texture')
for definition, nfail in [('native',12),('restricted',0)]:
    a = one(read('admission'), definition=definition, upper='160', t='900')
    require(float(a['n_fail']) == nfail and a['passed'] == str(nfail == 0), definition)
h = one(read('H_decisions'), definition='native', n='160', t='900')
require(h['success']=='1' and h['miss']=='7' and h['admitted']=='False', 'local interaction')
require([round(float(h[k])*100,2) for k in ('raw','median')] == [4.37,10.96], 'local errors')
print('D48 native reference failed admission. Only 1 of 8 adjusted errors fell below 10%.')
