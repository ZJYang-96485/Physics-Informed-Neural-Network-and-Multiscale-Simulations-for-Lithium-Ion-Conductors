"""CP22C source/ROI helpers and unchanged CP22B solver import."""
import sys,importlib.util,json,hashlib
sys.dont_write_bytecode=True
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from preflight import OUT,ROOT,A,B
spec=importlib.util.spec_from_file_location('cp22b_pore_fvm_unchanged',B/'pore_fvm.py')
fvm=importlib.util.module_from_spec(spec);spec.loader.exec_module(fvm)
SOURCES={
 'w001':A/'sources/nmc-1-uncal-withcbd-w001-binarized.tif',
 'w099':B/'sources/nmc-1-uncal-withcbd-w099-binarized.tif',
}

def load_image(path):
    with Image.open(path) as im:
        a=np.empty((im.n_frames,im.height,im.width),np.uint8)
        for k in range(im.n_frames):im.seek(k);a[k]=np.asarray(im)
    return a

def load_roi(path,start,size):
    z,y,x=map(int,start)
    with Image.open(path) as im:
        a=np.empty((size,size,size),np.uint8)
        for k in range(size):im.seek(z+k);a[k]=np.asarray(im)[y:y+size,x:x+size]
    return a

def mask_for(labels,scenario):
    if scenario=='base':return labels==0
    if scenario=='occluded_one_voxel':return ndi.binary_erosion(labels==0,structure=fvm.SIX,border_value=1)
    if scenario=='dilate_pore_into_CBD':return ndi.binary_dilation(labels==0,structure=fvm.SIX)&(labels!=1)
    raise ValueError('Undeclared segmentation scenario')

def estimate_peak_bytes(n_voxels,accessible_upper):
    # Inspection-based planning estimate:retained edges,negative edge copies,
    # concatenated COO arrays/conversion,CSR,CG vectors,labels/masks and Python
    # runtime. Actual child RSS is monitored independently;this is not a proof.
    return int(192*1024**2+600*int(accessible_upper)+48*int(n_voxels))

def mask_hash(mask):return hashlib.sha256(np.ascontiguousarray(mask).tobytes()).hexdigest()

def relative_delta(a,b):
    if not np.isfinite([a,b]).all():return float('nan')
    den=max(abs(a),abs(b));return abs(a-b)/den if den else 0.
