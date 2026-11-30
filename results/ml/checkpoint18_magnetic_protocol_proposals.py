"""Small-cell collinear spin INITIALIZATIONS, no DFT or ground-state claim."""
import itertools,json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from pymatgen.core import Structure
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path[:0]=[str(ROOT),str(R)]
from checkpoint18_preflight import verify,sha


def main():
    verify();mid='mp-559240';parent=Structure.from_dict(json.loads((R/'checkpoint18_parent_structures.json').read_text())[mid])
    indices=[i for i,s in enumerate(parent) if s.specie.symbol=='Mn'];frac=parent.frac_coords[indices]
    if len(indices)!=4:raise ValueError('Audit is limited to the known four-Mn source parent')
    permutations=[]
    for op in SpacegroupAnalyzer(parent,symprec=.01).get_symmetry_operations(cartesian=False):
        transformed=op.operate_multi(frac);distance=parent.lattice.get_all_distances(transformed,frac)
        mapping=np.argmin(distance,axis=1)
        if len(set(mapping))!=len(indices) or distance[np.arange(len(indices)),mapping].max()>.01:
            raise AssertionError('Parent symmetry does not give a valid Mn-site permutation')
        permutations.append(tuple(int(i) for i in mapping))
    permutations=sorted(set(permutations));classes={}
    for pattern in itertools.product([-1,1],repeat=len(indices)):
        equivalents=[]
        for perm in permutations:
            transformed=np.array(pattern)[list(perm)]
            equivalents.extend([tuple(transformed),tuple(-transformed)])
        key=min(equivalents);classes.setdefault(key,[]).append(pattern)
    rows=[]
    for k,(pattern,members) in enumerate(sorted(classes.items(),key=lambda item:(-abs(sum(item[0])),item[0]))):
        moments=np.zeros(len(parent));moments[indices]=5*np.array(pattern)
        rows.append(dict(proposal_id=f'CP18_LMS_bulk_spin_seed{k:02d}',material_id=mid,
            linked_protocol_request='CP18_mp559240_protocol',input_structure='results/ml/checkpoint18_parent_structures.json#'+mid,
            atom_count=len(parent),magnetic_atom_full_indices=json.dumps(indices),sign_pattern=json.dumps([int(v) for v in pattern]),
            MAGMOM_initialization_muB=json.dumps(moments.tolist()),nominal_net_seed_muB=float(moments.sum()),
            seed_character='FM' if abs(sum(pattern))==4 else 'zero_net_collinear_AFM_trial' if sum(pattern)==0 else 'ferrimagnetic_trial',
            raw_sign_patterns_in_equivalence_class=len(members),
            symmetry_scope='source parent spatial permutations at0.01A plus global spin reversal; collinear no-SOC trial only',
            numerical_seed_rationale='MnII high-spin S=5/2 gives g*S=5muB spin-only saturation scale; initial value only, not predicted DFT moment or Curie effective moment',
            NUPDOWN_fixed=False,DFT_energy_eV=np.nan,DFT_job_launched=False,ground_state_verified=False,
            source_protocol_preserved=True,primary_training_feature=False,
            acceptance='compare independently converged energies/moments and structure; review AFM periodicities beyond this cell, U dependence and vacancy redox localization before defining one new cohort',
            literature_DOIs='10.1021/jp905611s;10.1038/srep03452'))
    pd.DataFrame(rows).to_csv(R/'checkpoint18_proposed_magnetic_initializations.csv',index=False)
    summary=dict(source_parent_atoms=len(parent),Mn_sites=len(indices),raw_sign_patterns=2**len(indices),
        spatial_Mn_permutations=len(permutations),collinear_initialization_classes=len(rows),
        source_parent_sha256=sha(R/'checkpoint18_parent_structures.json'),
        DFT_jobs_launched=0,ground_state_assigned=False,Hubbard_U_chosen=False,
        experimental_scope='high-spin Mn and low-temperature AFM behavior motivate spin benchmarking; the exact magnetic ground-state pattern of this source vacancy phase is not assigned',
        high_temperature_scope='300-500K paramagnetism is not represented by nonspin ISPIN1 or proved by one FM/AFM0K calculation; assess local-moment/disorder assumptions',
        vacancy_scope='neutral Li removal changes electron count and possible Mn redox/polaron localization; bulk seed results cannot be assigned automatically to every defect endpoint/saddle',
        effective_moment_warning='Curie effective moment g*sqrt(S*(S+1)) differs from initial spin-only saturation g*S; neither is an automatic DFT magnetic moment',
        phase_matching_warning='same space group in a new sample is insufficient to establish exact experimental phase/occupancy or vacancy SOC',
        source_2014_monoclinic_magnetism='10.1016/j.jssc.2014.04.028 concerns a different P21/n Mn polymorph; its propagation vector is not transferred')
    (R/'checkpoint18_magnetic_protocol_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
