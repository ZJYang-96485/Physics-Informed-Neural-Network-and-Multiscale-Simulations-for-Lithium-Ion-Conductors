"""Acquire only the 9.9-MiB DFT reference, never FP predictions/calculations.

Authorized by the user's additional database-expansion request. The expected
checksum is from the original repository's Ion_migration_NEB/data/README.md.
"""
from pathlib import Path
import hashlib,json,urllib.request
from datetime import datetime,timezone
HERE=Path(__file__).resolve().parent
URL='https://raw.githubusercontent.com/mogroupumd/FP-DeErr/main/Ion_migration_NEB/data/ion_migration_neb_reference.json.gz'
EXPECTED='e211dc4a88fe5739218d6b1e47404624225c5a0d787f4dcce3ef61a5574087c4'
DEST=HERE/'sources/fpdeerr_ion_migration_neb_reference.json.gz'

def main():
    original=HERE/'sources/devi2025_original_619.json'
    if not original.exists():
        source=Path('/tmp/EM-COMPLETE-DATASET.json');payload=source.read_bytes()
        if hashlib.sha256(payload).hexdigest()!='fe8347abbbdb6d941805f645b7d5651eb919ecd3649c12f44535b948a737d8cd':raise ValueError('Original 619-source hash mismatch')
        original.parent.mkdir(exist_ok=True);original.write_bytes(payload)
    if DEST.exists():
        assert hashlib.sha256(DEST.read_bytes()).hexdigest()==EXPECTED
        print('Verified cached reference; no network request.');return
    request=urllib.request.Request(URL,headers={'User-Agent':'MSE404-data-curation/1.0'})
    with urllib.request.urlopen(request,timeout=90) as stream:
        data=stream.read(20*1024*1024+1)
    if len(data)>20*1024*1024:raise ValueError('Reference exceeds the approved lightweight size cap')
    actual=hashlib.sha256(data).hexdigest()
    if actual!=EXPECTED:raise ValueError('Published reference checksum mismatch; no file saved')
    DEST.parent.mkdir(exist_ok=True);DEST.write_bytes(data)
    (HERE/'sources/FPDeErr_acquisition.json').write_text(json.dumps(dict(url=URL,sha256=actual,bytes=len(data),
      reference_DOI='10.6084/m9.figshare.33332610',paper='https://arxiv.org/abs/2609.05714',
      checksum_source='https://github.com/mogroupumd/FP-DeErr/blob/main/Ion_migration_NEB/data/README.md',
      downloaded_UTC=datetime.now(timezone.utc).isoformat(),
      scope='DFT reference only; no foundation-potential predictions acquired',
      license_note='Repository declares MIT; archival dataset license must be checked separately before redistribution.'),indent=2)+'\n')
    print('Downloaded and SHA-256 verified DFT reference:',len(data),'bytes')

if __name__=='__main__':main()
