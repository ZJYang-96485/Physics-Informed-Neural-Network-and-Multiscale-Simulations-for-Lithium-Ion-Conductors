"""Acquire specific public GPL-family UPFs after license evidence is retained.

Complete payloads stay in the checkpoint's ignored local cache. No generation,
atomic tests,engine invocation or installation. Version/checksum mismatches are
reported by the separate audit,never silently repaired or relabeled.
"""
import json,re
from urllib.parse import urljoin
from common import OUT,G,dump,sha
from retrieve_evidence import fetch
def main():
    home=(OUT/'sources/PSlibrary_home.html').read_text()
    assert 'GNU general public licence' in home
    lic=(OUT/'sources/SSSP_LICENSE.txt').read_text()
    assert 'GNU General Public License (version 2 or later)' in lic and 'GNU General Public License (version 3)' in lic
    candidates=[]
    import pandas as pd
    for r in pd.read_csv(G/'QE_pseudopotential_candidate_registry.csv').itertuples():
        candidates.append(dict(filename=r.candidate_filename,URL=r.linked_public_file_URL,element=r.element,
           family='PSlibrary',license='GPL-2.0-or-later',basis='official author GPL statement + SSSP family license'))
    # These are explicitly named by the author's suggested list,with exact
    # public filenames already present in the official QE catalog.
    for e,name in [('Li','Li.pbe-sl-kjpaw_psl.1.0.0.UPF'),('Si','Si.pbe-nl-kjpaw_psl.1.0.0.UPF')]:
        catalog=(G/'sources'/f'PSlibrary_{e.lower()}.html').read_text();assert name in catalog
        candidates.append(dict(filename=name,URL='https://pseudopotentials.quantum-espresso.org/upf_files/'+name,
          element=e,family='PSlibrary',license='GPL-2.0-or-later',basis='author suggestedPP list;official QE catalog;GPL author/family license'))
    gbrv=(OUT/'sources/GBRV_home.html').read_text()
    links=re.findall(r'<a\s[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>',gbrv,re.I|re.S)
    names={'Li':'li_pbe_v1.4.uspp.F.UPF','Mn':'mn_pbe_v1.5.uspp.F.UPF','Si':'si_pbe_v1.uspp.F.UPF','O':'o_pbe_v1.2.uspp.F.UPF'}
    for e,name in names.items():
        href=next(href for href,text in links if name in re.sub('<[^>]+>','',text))
        candidates.append(dict(filename=name,URL=urljoin('https://www.physics.rutgers.edu/gbrv/',href),element=e,
          family='GBRV',license='GPL-3.0',basis='author GPL statement;SSSP exact family license;author individualfile link'))
    for protocol in ['efficiency','precision']:
        data=json.loads((OUT/'sources'/f'SSSP_1.3.0_PBE_{protocol}.json').read_text())
        for e in ['Li','Mn','Si','O']:
            row=data[e];name=row['filename']
            if any(r['filename']==name for r in candidates):continue
            assert row['pseudopotential'] in ['100US','031PAW'],row
            candidates.append(dict(filename=name,URL='https://pseudopotentials.quantum-espresso.org/upf_files/'+name,
              element=e,family='PSlibrary',license='GPL-2.0-or-later',basis='SSSP pinned metadata and familyGPL license;official QE publicfile;fullMD5 match required',SSSP_expected_md5=row['md5']))
    dump('UPF_download_plan.json',candidates)
    for r in candidates:
        x=fetch(r['filename'],r['URL'],6000000,folder='local_upf_cache',license_basis=r['basis'])
        print(r['filename'],x['status'],flush=True)
    print('Complete UPFs are ignored local research copies;no SCF/atomic test executed.')
if __name__=='__main__':main()
