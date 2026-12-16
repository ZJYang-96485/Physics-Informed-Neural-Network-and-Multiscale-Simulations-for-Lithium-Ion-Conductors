"""Verify the SHA-256 digests and sizes of the files distributed for review."""
import csv
import hashlib
from pathlib import Path

root = Path(__file__).resolve().parent
with (root / 'Review_Manifest.csv').open(encoding='utf8', newline='') as source:
    records = list(csv.DictReader(source))
seen = set()
errors = []
for item in records:
    name = item['path']
    path = root / name
    if name in seen or path.is_symlink() or not path.resolve().is_relative_to(root) or not path.is_file():
        errors.append(name)
        continue
    seen.add(name)
    if path.stat().st_size != int(item['bytes']) or hashlib.sha256(path.read_bytes()).hexdigest() != item['sha256']:
        errors.append(name)
if errors or not records:
    raise SystemExit('Missing, duplicate or changed files\n' + '\n'.join(errors))
print(f'Verified all {len(records)} entries in the review manifest.')

