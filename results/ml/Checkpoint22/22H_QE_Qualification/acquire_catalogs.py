"""Pin small SSSP metadata and public license/test documents,not full archives."""
import json,re
from urllib.parse import urljoin
from common import OUT,dump
from retrieve_evidence import fetch
def main():
    rec=json.loads((OUT/'sources/SSSP_record_latest.json').read_text());entries=rec['files']['entries']
    keys=['LICENSE.txt','README.md','files_description.md','SSSP_1.3.0_PBE_efficiency.json','SSSP_1.3.0_PBE_precision.json']
    for k in keys:
        r=fetch('SSSP_'+k if not k.startswith('SSSP_') else k,entries[k]['links']['content'],2000000)
        print(k,r['status'],flush=True)
    extra=[('PSlibrary_preferred.html','https://dalcorso.github.io/pslibrary/PP_list.html',1000000),
      ('NVIDIA_compute_capabilities.html','https://developer.nvidia.com/cuda/gpus',1500000),
      ('NVHPC25p3_release_notes.html','https://docs.nvidia.com/hpc-sdk/archive/25.3/hpc-sdk-release-notes/index.html',1500000)]
    # Retrieve exact license and published test links from the author page.
    text=(OUT/'sources/GBRV_home.html').read_text()
    links=re.findall(r'<a\s+[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>',text,re.I|re.S)
    for href,label in links:
        s=re.sub('<[^>]+>','',label).lower()
        if 'gnu public license' in s:extra.append(('GBRV_license.txt',urljoin('https://www.physics.rutgers.edu/gbrv/',href),1000000))
        if href.endswith(('gbrv_phonon_update2.pdf','gbrv_phonon_update3.pdf')):extra.append((href.rsplit('/',1)[-1],urljoin('https://www.physics.rutgers.edu/gbrv/',href),4000000))
    for name,url,limit in extra:
        r=fetch(name,url,limit);print(name,r['status'],flush=True)
if __name__=='__main__':main()
