"""Read-only bulk encoder adapter. All transient files stay inside CP21."""
from pathlib import Path
import sys,os,json,argparse
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3];sys.dont_write_bytecode=True
os.environ['MPLCONFIGDIR']=str(HERE/'.mpl_cache');os.environ['XDG_CACHE_HOME']=str(HERE/'.cache');os.environ['DGL_DOWNLOAD_DIR']=str(HERE/'.cache');os.environ['DGLBACKEND']='pytorch';sys.path.insert(0,str(ROOT/'results/ml/Checkpoint20B/IonPath_ALIGNN'))
import numpy as np
from encoder import encode_structure
def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();request=json.loads(a.input.read_text());values={}
    for r in request['structures']:
        z=encode_structure(r['structure'],r['mover_index']);values[r['key']+'::global']=z['global_features'];values[r['key']+'::local']=z['local_features']
    np.savez_compressed(a.output,**values)
if __name__=='__main__':main()
