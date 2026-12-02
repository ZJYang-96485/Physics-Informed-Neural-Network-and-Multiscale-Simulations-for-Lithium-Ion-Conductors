"""Acquire only bulk-property MPT weights and public dependency metadata."""
from pathlib import Path
import urllib.request,json,hashlib,sys
BASE=Path(__file__).resolve().parent;sys.path.insert(0,str(BASE))
from preflight import log,verify,sha
URL='https://raw.githubusercontent.com/sai-mat-group/transfer-learning-material-properties/main/MULTI-PROPERTY/SEPARATE-HEAD-PT-MODELS/best_model-all.pt.bz2'
EXPECTED_BLOB='0c2d8d1d996626ea5e1d012a24c519ff79f79bef'

def get(url,cap):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'MSE404-Checkpoint20B/1.0'}),timeout=90) as stream:
        data=stream.read(cap+1)
    if len(data)>cap:raise ValueError('Read exceeds size cap')
    return data
def main():
    verify();folder=BASE/'IonPath_ALIGNN';folder.mkdir(exist_ok=True)
    metadata={}
    for package,version in [('dgl','1.1.3'),('torch','2.2.1'),('alignn','2023.4.7')]:
        url=f'https://pypi.org/pypi/{package}/{version}/json'
        try:
            entry=json.loads(get(url,8*1024*1024));wheels=[x['filename'] for x in entry['urls']]
            metadata[package]=dict(version=version,requirements=entry['info']['requires_dist'],all_wheels=wheels,
              mac_wheels=[x for x in wheels if 'macosx' in x],license=entry['info'].get('license'),source=url)
            print(package,'mac wheels:',metadata[package]['mac_wheels'],flush=True)
        except Exception as error:metadata[package]={'error':str(error),'source':url}
    (folder/'dependency_wheel_audit.json').write_text(json.dumps(metadata,indent=2)+'\n')
    destination=folder/'weights/bulk_mpt_best_model_all.pt.bz2';destination.parent.mkdir(exist_ok=True)
    if not destination.exists():
        data=get(URL,80*1024*1024)
        blob=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
        if blob!=EXPECTED_BLOB:raise ValueError('Published Git blob checksum differs')
        destination.write_bytes(data)
    manifest=dict(url=URL,git_blob_sha1=EXPECTED_BLOB,sha256=sha(destination),bytes=destination.stat().st_size,
      purpose='Multi-property bulk pretraining only; no barrier-fine-tuned weights acquired.',
      repository_license='MIT',foundation_LICENSE='third_party/transfer-learning-material-properties/alignn-src/LICENSE.rst')
    (folder/'weight_acquisition.json').write_text(json.dumps(manifest,indent=2)+'\n')
    log('bulk_weights_and_dependency_metadata_acquired',command=' '.join(sys.argv),**manifest);verify();print(json.dumps(manifest,indent=2))

if __name__=='__main__':main()
