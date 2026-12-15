"""Read-only replay of Warwick NMC811 Site 5, W01, W03 and W05 on the original workstation.
Attribution, data license and changes are in EBSD/README.md.
"""
from pathlib import Path
import json,sys,hashlib
import numpy as np
import pandas as pd
import h5py
from scipy.spatial.transform import Rotation
from scipy.ndimage import label
base=Path(__file__).resolve().parents[1]
root=base.parents[3]
cp=root/'results/ml/Checkpoint23'
d=next(cp.glob('23D_Experimentally*'));e=next(cp.glob('23E_Learning*'))
sys.path.insert(0,str(d/'scripts'))
from geometry import builder
from continuum import Grid
from ebsd import trigonal_color,adjacency_labels,grain_tensor,SYM
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding='utf8'))
pins=read(e/'figures/Friday_Presentation/Source_Manifest.json')['input_provenance']
for k,rec in pins.items():
    if k.startswith('23D_'):assert h(root/rec['path'])==rec['sha256']
fp=e/'data/flagship_EBSD_W01.npz'
assert h(fp)=='adbc3025d9dc82c170764ab102c08b054e4e25615b30b7ae8c177f8b0296823e'
original=np.load(fp)
s=read(d/'data/EBSD_Qualification.json')
source=root/s['native_file']
with h5py.File(source,'r') as data:
    grp=data['1/EBSD/Data']
    euler=np.array(grp['Euler'],float).reshape(449,599,3)
    assert 'rad' in str(grp['Euler'].attrs['Unit']).lower()
    mask=(np.array(grp['Phase']).reshape(449,599)==1)&np.isfinite(euler).all(-1)
    assert np.asarray(data['1/EBSD/Header/Phases/1/Space Group']).item()==166
    assert np.allclose([np.asarray(data['1/EBSD/Header/'+a+' Step']).item() for a in 'XY'],.05)
L=Rotation.from_euler('ZXZ',euler.reshape(-1,3)).as_matrix()
rgb=trigonal_color(L[:,2,:]).reshape(449,599,3);rgb[~mask]=.82
rgb=(rgb*255).astype(np.uint8)
assert np.array_equal(rgb,original['ipf'])
ii=np.arange(mask.size).reshape(mask.shape)
edges=[]
for a,b in [(ii[:-1],ii[1:]),(ii[:,:-1],ii[:,1:])]:
    sel=mask.flat[a]&mask.flat[b]
    i,j=a[sel],b[sel]
    rel=L[i].transpose(0,2,1)@L[j]
    trace=np.einsum('nij,kji->nk',rel,SYM).max(axis=1)
    edges.append((i,j,np.degrees(np.arccos(np.clip((trace-1)/2,-1,1)))))
g5,_=adjacency_labels(mask,edges,5)
u5,_=grain_tensor(g5,L[:,:,2].reshape(449,599,3),mask)
indexed=np.load(d/'data/indexed_inputs.npz')
assert np.array_equal(indexed['g5'],g5)
use=np.unique(g5[mask])
assert np.allclose(np.abs(np.sum(u5[use]*indexed['u5'][use],axis=1)),1)
win={v['window']:v for v in read(d/'data/window_plan.json')['windows']}
cases=[v for v in read(d/'data/case_plan.json')['cases'] if v['group']=='primary_measured_plane']
table=pd.read_csv(d/'data/fixed_geometry_refinement_summary.csv')
meta=read(d/'sources/Zenodo_18037709.json')['metadata']
assert meta['license']['id']=='cc-by-4.0'
files=[source,fp,d/'data/indexed_inputs.npz',d/'data/fixed_geometry_refinement_summary.csv',
 d/'data/window_plan.json',d/'data/case_plan.json',d/'scripts/ebsd.py',d/'scripts/geometry.py',d/'scripts/continuum.py']
record=dict(source='J. Gott et al. (2025), Battery Imaging Library, University of Warwick. https://doi.org/10.5281/zenodo.18037709',
 license=meta['license']['id'],specimen='BV-BIL-2, Specimen 1, Site 5',sha256={f.relative_to(root).as_posix():h(f) for f in files},
 native_px=[599,449],pitch_um=.05,displayed_first_column=150,threshold_degrees=5,ratio=5,beta=.015,windows={})
out={'rgb':rgb[:,150:]}
for case in cases:
    key=case['window']
    if key not in ['W01','W03','W05']:continue
    v=win[key];x,y=v['x'],v['y'];assert v['width']==72 and 150<=x and x+72<=599
    assert not case['fill'] and case['ratio']==5 and case['beta']==.015 and case['closure']=='zero_normal_local_flux'
    g,u,k,shape=builder(case,72)
    assert np.array_equal(g.T>=0,mask[y:y+72,x:x+72])
    z=g.repeat(3,0).repeat(3,1)
    q=table[(table.case==case['id'])&(table.axis==0)].iloc[0]
    assert q.pure_FEM_qualified and q.final_n==216
    result=Grid(z,k,.015,shape).solve(0)
    assert abs(result.factor-q.same_geometry_F)<1e-9
    assert result.residual<1e-9 and result.balance<1e-8
    kval=np.where(g>=0,k[g,0,0],np.nan)
    mag=np.linalg.norm(result.flux,axis=-1)
    assert np.array_equal(np.isfinite(mag),z>=0)
    if key=='W01':
        assert np.array_equal(g,original['labels'])
        np.testing.assert_allclose(kval,original['Kxx'][1::3,1::3],atol=1e-7)
        np.testing.assert_allclose(result.flux,original['flux'],atol=2e-6)
    row=dict(case=case['id'],x_px=x,y_px=y,grains=len(u),indexed=int((g>=0).sum()),active_fraction=float((g>=0).mean()),
            F_216=float(result.factor),F_144=float(q.base_F),refinement_change=float(q.same_geometry_delta),
            F_216_archive=float(q.same_geometry_F),max_flux=float(np.nanmax(mag)),active_above_scale=int(np.sum(mag>1.5)),
            active_cells=int((z>=0).sum()),mean_kxx=float(np.nanmean(kval)),min_kxx=float(np.nanmin(kval)),max_kxx=float(np.nanmax(kval)))
    components,ncomp=label(g>=0)
    spans=np.intersect1d(components[0],components[-1])
    spine=np.isin(components,spans[spans>0])
    row.update(indexed_spanning_pixels=int(spine.sum()),min_spanning_pixels_per_column=int(spine.sum(axis=1).min()),
               single_pixel_labels=int((np.bincount(g[g>=0])==1).sum()))
    print(key,row)
    out.update({key+'_g':g,key+'_u':u,key+'_j':result.flux.astype(np.float32)})
    record['windows'][key]=row
np.savez_compressed(base/'data/EBSD.npz',**out)
(base/'data/EBSD.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
