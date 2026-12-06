"""Bounded original-source downloads, immutable local copies and SHA-256 registry."""
import urllib.request
from common import *
sources={
 'literature_dataset.json':'https://raw.githubusercontent.com/sai-mat-group/migration-barrier-dataset/9e85526f75bd836f1ca1bc6ee12e923ed25c4785/EM-COMPLETE-DATASET.json',
 'transfer_article.pdf':'https://sai-mat-group.github.io/pdfs/papers/devi-npjcm-2026.pdf',
 'transfer_SI.pdf':'https://sai-mat-group.github.io/pdfs/papers/devi-npjcm-2026-si.pdf',
 'transfer_license.txt':'https://raw.githubusercontent.com/sai-mat-group/predicting-migration-barriers/main/LICENSE',
 'transfer_model3.py':'https://raw.githubusercontent.com/sai-mat-group/predicting-migration-barriers/main/MODEL-3/alignn_multi.py',
 'transfer_train.py':'https://raw.githubusercontent.com/sai-mat-group/predicting-migration-barriers/main/MODEL-3/fine-tune-new-prop.py',
 'transfer_split_test.json':'https://raw.githubusercontent.com/sai-mat-group/predicting-migration-barriers/main/DATA_FILES/MODEL-1-2/RAW/BOTH-RAW-Em-TEST.json',
 'zenodo_record.json':'https://zenodo.org/api/records/17240095'}
if __name__=='__main__':
    rows=[]
    for name,url in sources.items():
        p=OUT/'data/external'/name
        try:
            if not p.exists():
                r=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'SeniorDesignResearch/CP22N'}),timeout=45);raw=r.read(15000001);assert len(raw)<=15000000;p.write_bytes(raw)
            rows.append(dict(name=name,url=url,status='downloaded',bytes=p.stat().st_size,sha256=sha(p),retrieved_UTC=now()))
        except Exception as e:rows.append(dict(name=name,url=url,status='blocked',reason=str(e)))
        print(name,rows[-1]['status'],flush=True)
    dump('external_source_inventory.json',rows)
