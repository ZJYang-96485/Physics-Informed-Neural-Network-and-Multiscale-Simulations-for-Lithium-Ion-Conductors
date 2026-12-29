"""Check review integrity and recompute key 24N comparisons. Python 3.10+, standard library."""
import csv, hashlib, math, statistics
from pathlib import Path

root = Path(__file__).resolve().parent
def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def rows(name):
    with (root / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def check_mean(items, key, expected):
    got = statistics.mean(float(item[key]) for item in items)
    require(math.isclose(got, expected, abs_tol=0.00051), (key, got, expected))
    return got

def main():
    lines = (root / 'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines()
    seen = set()
    for line in lines:
        digest, name = line.split('  ', 1)
        f = (root / name).resolve()
        require(f.is_relative_to(root) and f not in seen, name)
        require(hashlib.sha256(f.read_bytes()).hexdigest() == digest, name)
        seen.add(f)
    print(len(seen), 'review files verified')
    cases = rows('numerics/paired/cases.csv')
    for method, expected in [('refit', (16, 12)), ('v1', (12, 4))]:
        data = [r for r in cases if r['method'] == method]
        require(len(data) == len({(r['arm'], r['drive']) for r in data}) == 16, method)
        long = [r for r in data if r['drive'] != 'short']
        require(len(long) == 12, method)
        score = sum(r['wave']=='pass' for r in data), sum(r['recovery']=='inside' for r in long)
        require(score == expected, score)
        print(method, 'waveforms and recoveries inside', score)
    old = [r for r in rows('numerics/regression.csv') if r['test']=='doublet' and r['model']=='refit']
    require(len(old)==8 and sum(r['passed']=='True' for r in old)==7, 'old doublet')
    electrode = rows('electrode/results/scores/errors.csv')
    for model, endpoint, curve in [('RC1_circuit', .263, .277), ('RC2_circuit', .336, .263), ('direct3D', .983, .762)]:
        data = [r for r in electrode if r['model']==model]
        require(sorted(int(r['pulse']) for r in data)==list(range(25,37)), model)
        print(model, 'drop and curve MAE in mV', check_mean(data, 'abs_mV', endpoint),
              check_mean(data, 'curve_MAE_mV', curve))
    direct = [r for r in rows('physical/results/summary.csv') if (r['block'], r['model'], r['arm'])==('final','direct','equal')]
    require(len(direct)==1 and int(direct[0]['n'])==12, 'conditional replay')
    print('Conditional measured and predicted drops in mV', check_mean(direct,'measured_drop_mV',2.209),
          check_mean(direct,'predicted_drop_mV',.611))
    history = rows('physical/results/audit.csv')
    require(len(history)==44 and sum(int(r['steps']) for r in history)==547008, 'direct histories')
    cell = rows('cell/scores/per_case.csv')
    for model, q, i in [('rate', 7.725, .084), ('area', 63.375, .736), ('kernel', 63.375, .736)]:
        data = [r for r in cell if float(r['rate_C'])==3 and r['model']==model and r['variant']=='main']
        require(sorted(int(r['cell']) for r in data)==[5,6,7,8], model)
        print(model, '3C mean absolute errors in mAh and A', check_mean(data,'Q_abs_mAh',q),
              check_mean(data,'taper_MAE_A',i))
    print('Review checks passed. Full solver and native-record replay were performed locally.')

if __name__ == '__main__':
    main()
