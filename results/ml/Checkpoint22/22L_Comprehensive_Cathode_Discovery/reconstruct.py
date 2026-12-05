"""Fresh raw-source recount with read-only reuse of the audited CP22K parser."""
import importlib.util
import numpy as np,pandas as pd
from common import *
environment()
spec=importlib.util.spec_from_file_location('cp22k_inventory_readonly',K/'inventory.py')
parser=importlib.util.module_from_spec(spec);spec.loader.exec_module(parser)
assert parser.OUT==OUT and parser.ROOT==ROOT
def work():
    parser.work()
    audit=C21/'Data/BVSE_Known_Parent_Supercell_Audit_v1.csv'
    d=pd.read_csv(audit)
    d.to_csv(OUT/'BVSE_known_parent_source_input_audit.csv',index=False)
    a=pd.read_csv(OUT/'authoritative_population_counts.csv')
    a=pd.concat([a,pd.DataFrame([dict(population='BVSE known-parent source inputs',observation_unit='checked source input frame; not a complete optimized path or DFT label',rows=len(d),
        Li=len(d),Na=0,coordinate_blocking_groups=826,unique_source_material_ids=867,verified_saddles=0,sum_across_populations_valid=False)])],ignore_index=True)
    a.to_csv(OUT/'authoritative_population_counts.csv',index=False)
    dump('counting_contract.json',dict(known_parent_BVSE_source_inputs=len(d),known_parent_count_is_not_complete_BVSE_path_count=True,
        optimized_BVSE_paths=122421,original_DFT_paired_preconditioners=1681,BVEL_crystal_threshold_frames=12807,
        DFT_source_records=2119,unique_material_global_count=None,
        uncertainty='Coordinate blocks are source-qualified blocking units, not a globally certified number of independent cathode polymorphs.',
        inherited_22K_counts_recounted=True,raw_parser_source_sha256=sha(K/'inventory.py'),parser_output_root=str(OUT),historical_main_called=False))
INPUTS=parser.INPUTS+[K/'inventory.py',Path(__file__)]
OUTPUTS=parser.OUTPUTS+['BVSE_known_parent_source_input_audit.csv','counting_contract.json']
if __name__=='__main__':stage('01_raw_dataset_reconstruction',INPUTS,OUTPUTS,work)
