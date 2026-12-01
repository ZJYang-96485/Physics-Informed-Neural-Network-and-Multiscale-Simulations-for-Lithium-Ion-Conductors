"""Freeze the existing project as received for Checkpoint 19; no model fitting.

This includes the user's current, uncommitted CP18 documentation revision.
Historical files are verified by bytes, not reset to a previous git commit.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
R = ROOT / 'results/ml'
MANIFEST = R / 'checkpoint19_frozen_inputs.json'
REQUEST = Path('/Users/zhy/.codex/attachments/7cba3748-eaf7-4870-966d-ae405a08d63c/Pasted text.txt')
UPSTREAM = Path('/tmp/EM-COMPLETE-DATASET.json')
REFERENCE_REPORT = Path('/Users/zhy/Downloads/MSE_404_MIC_Term_Project_Report.pdf')
START_UTC = '2026-12-01T00:40:10+00:00'


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1048576), b''):
            digest.update(chunk)
    return digest.hexdigest()


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True).strip()


def verify():
    m = json.loads(MANIFEST.read_text())
    bad = [name for name, digest in m['frozen_files'].items()
           if not (ROOT / name).is_file() or sha(ROOT / name) != digest]
    bad += [name for name, digest in m['external_inputs'].items()
            if not Path(name).is_file() or sha(Path(name)) != digest]
    if bad:
        raise RuntimeError('Frozen CP1–18/input files changed: ' + str(bad))
    return m


def initialize():
    if MANIFEST.exists():
        m = verify()
        print('Verified existing CP19 baseline:', len(m['frozen_files']), 'files')
        return m
    names = set(git('ls-files', '-z').split('\0'))
    names.update(git('ls-files', '--others', '--exclude-standard', '-z').split('\0'))
    names.update(str(p.relative_to(ROOT)) for p in (ROOT / 'data').rglob('*') if p.is_file())
    names.discard('')
    names = {name for name in names if (ROOT / name).is_file()
             and 'checkpoint19' not in name.lower() and '__pycache__' not in name
             and not any(part.startswith('.') for part in Path(name).parts[1:])}
    for name in ['XGBoost_Highlights.ipynb', 'XGBoost_Appendix.ipynb',
                 'src/models/migration_barrier_predictor.py']:
        if (ROOT / name).exists():
            raise FileExistsError('Requested new CP19 destination already exists: ' + name)
    start = datetime.fromisoformat(START_UTC)
    m = dict(checkpoint=19, scope='individual DFT Li/Na migration barriers only',
        start_UTC=START_UTC, planned_execution_days=3,
        planned_end_UTC=(start + timedelta(days=3)).isoformat(),
        submission_deadline_local='2026-12-10 America/Chicago',
        git_commit_at_start=git('rev-parse', 'HEAD'), branch_at_start=git('branch', '--show-current'),
        original_worktree_porcelain=git('status', '--short'),
        preservation_policy='Keep the working-tree bytes as received, including uncommitted CP18 changes.',
        frozen_files={name: sha(ROOT / name) for name in sorted(names)},
        external_inputs={str(p): sha(p) for p in [REQUEST, UPSTREAM, REFERENCE_REPORT] if p.is_file()},
        restrictions=['no CP1–18 changes', 'no mixed target fidelity', 'no random row splitting',
                      'no outer-held-out feature/tuning selection', 'no DFT/MD/phonon/PFM',
                      'no neural networks', 'no commit or push'])
    MANIFEST.write_text(json.dumps(m, indent=2, allow_nan=False) + '\n')
    verify()
    print('Frozen CP19 baseline:', len(m['frozen_files']), 'project files plus', len(m['external_inputs']), 'external inputs')
    return m


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.parse_args()
    initialize()
