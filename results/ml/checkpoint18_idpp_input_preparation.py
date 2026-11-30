"""IDPP-only geometric path initializers. NO DFT/MLIP energies or barriers.

Primary method: Smidstrup et al., JCP140,214106(2014),10.1063/1.4878664.
Uses the installed ASE IDPP implementation and an analytic pair-distance
objective. Endpoints are the original UNRELAXED proposals and remain fixed.
All calculators/results are removed before serializing the new initializers.
These paths must be reconstructed after accepted DFT endpoint relaxation.
"""
import json,sys,time
from pathlib import Path
import numpy as np
import pandas as pd
from ase.io import read,write
from ase.mep import NEB
from ase.mep.neb import idpp_interpolate
from ase.optimize import MDMin

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path[:0]=[str(ROOT),str(R)]
from checkpoint18_preflight import verify,sha


def min_pair(images):
    minimum=np.inf
    for atoms in images:
        distance=atoms.get_all_distances(mic=True);np.fill_diagonal(distance,np.inf)
        minimum=min(minimum,float(distance.min()))
    return minimum


def pair_objective(images):
    a=images[0].get_all_distances(mic=True);b=images[-1].get_all_distances(mic=True);values=[]
    for i,atoms in enumerate(images):
        distance=atoms.get_all_distances(mic=True);target=a+(b-a)*i/(len(images)-1)
        delta=distance-target;np.fill_diagonal(distance,1.)
        values.append(float(.5*np.sum(delta**2/distance**4)))
    return float(sum(values[1:-1]))


def main():
    verify();source=pd.read_csv(R/'checkpoint18_missing_path_input_proposal_manifest.csv');rows=[]
    out=R/'checkpoint18_sources/proposed_IDPP_only_initializers';out.mkdir(parents=True,exist_ok=True)
    for row in source.to_dict('records'):
        path=ROOT/row['relative_input_path']
        if sha(path)!=row['input_sha256']:raise AssertionError('Original linear initializer changed')
        images=read(path,index=':',format='extxyz')
        if len(images)!=7 or any(a.calc is not None for a in images):raise AssertionError('Exactly seven energy-free input images required')
        initial=images[0].positions.copy();final=images[-1].positions.copy();numbers=images[0].numbers.copy();cell=images[0].cell.array.copy()
        before=min_pair(images);objective_before=pair_objective(images);began=time.monotonic()
        log=out/(row['proposal_id']+'__IDPP_ONLY_optimizer_log.txt')
        neb=NEB(images,k=.1,climb=False,method='improvedtangent')
        idpp_interpolate(neb,traj=None,log=str(log),fmax=.02,optimizer=MDMin,mic=True,steps=200)
        elapsed=time.monotonic()-began;objective_after=pair_objective(images);after=min_pair(images)
        content=log.read_text();lines=[line for line in content.splitlines() if line.startswith('MDMin:')]
        last=lines[-1].split();steps=int(last[1]);surrogate_fmax=float(last[-1])
        log.write_text('# IDPP-ONLY geometric pair-distance optimizer; Energy/force columns are SURROGATE OBJECTIVE UNITS, NOT DFT energies or forces.\n'+content)
        if not np.array_equal(images[0].positions,initial) or not np.array_equal(images[-1].positions,final):
            raise AssertionError('Geometric initialization moved an endpoint')
        for atoms in images:
            if not np.array_equal(atoms.numbers,numbers) or not np.array_equal(atoms.cell.array,cell) or not atoms.pbc.all():
                raise AssertionError('Atom ordering or periodic cell changed')
            atoms.calc=None
            for name in ['energy','free_energy','forces','stress']:atoms.info.pop(name,None)
            atoms.info.update(initializer_method='IDPP_GEOMETRY_ONLY_between_UNRELAXED_endpoints',
                physical_DFT_pathway=False,transition_state_verified=False,primary_training_eligible=False)
        result=out/(row['proposal_id']+'__IDPP7_UNRELAXED_ENDPOINTS.extxyz')
        write(result,images,format='extxyz');restored=read(result,index=':',format='extxyz')
        if len(restored)!=7 or any(a.calc is not None for a in restored):raise AssertionError('Serialized initializer contains calculated results')
        if any(not np.array_equal(a.numbers,numbers) or not a.pbc.all() for a in restored):raise AssertionError('Serialized identities/PBC invalid')
        rows.append(dict(proposal_id=row['proposal_id'],linked_NEB_request=row['linked_NEB_request'],
            material_id=row['material_id'],original_linear_input=row['relative_input_path'],original_sha256=row['input_sha256'],
            IDPP_only_initializer=str(result.relative_to(ROOT)),IDPP_initializer_sha256=sha(result),
            optimizer_log=str(log.relative_to(ROOT)),optimizer_steps=steps,
            surrogate_force_metric=surrogate_fmax,surrogate_stop_metric_target=.02,
            surrogate_metric_converged=surrogate_fmax<=.02,maximum_optimizer_steps=200,
            geometric_pair_objective_before=objective_before,geometric_pair_objective_after=objective_after,
            minimum_distinct_atom_MIC_separation_before_A=before,minimum_distinct_atom_MIC_separation_after_A=after,
            initialization_wall_seconds=elapsed,source_endpoints_unchanged=True,atom_order_and_PBC_verified=True,
            DFT_jobs_launched=False,DFT_barrier_available=False,physical_energies_serialized=False,
            primary_feature_eligible=False,primary_material_label=False,
            limitation='geometric initializer only; no DFT basin/saddle/force proof; rebuild after accepted endpoint relaxation; no model speedup claimed',
            primary_DOI='10.1063/1.4878664'))
        print(row['proposal_id'],'IDPP steps',steps,'surrogate_fmax',surrogate_fmax,'min_pair',round(before,4),'->',round(after,4),flush=True)
    frame=pd.DataFrame(rows);frame.to_csv(R/'checkpoint18_IDPP_initializer_manifest.csv',index=False)
    summary=dict(paths=len(frame),all_fixed_endpoints=bool(frame.source_endpoints_unchanged.all()),
        converged_geometric_initializations=int(frame.surrogate_metric_converged.sum()),
        DFT_jobs_launched=0,physical_barriers_or_material_labels_created=0,
        surrogate_objective_warning='IDPP pair-distance objective and optimizer metric are not physical electronic energy/force or a converged transition state',
        source_data_or_original_initializers_modified=False,primary_features_changed=False,
        source_reference='10.1063/1.4878664; installed ASE3.29.0 ase.mep.neb.idpp_interpolate/IDPP',
        force_objective_units='ASE analytic geometric surrogate units; never compared to DFT eV/angstrom tolerances')
    (R/'checkpoint18_IDPP_initializer_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(json.dumps(summary,indent=2),flush=True)


if __name__=='__main__':main()
