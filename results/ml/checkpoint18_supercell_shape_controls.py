"""Compare seven commensurate index2 cells; export separate UNRELAXED controls.

Optimizes same-defect self-image distance at fixed volume/atom count within
this small declared search, not a material, physical rate or global DFT cost.
One vacancy changes SOC; two exact source-pattern copies preserve concentration
but are a replication control, not a new disordered vacancy ensemble.
"""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from ase import Atoms
from ase.io import write,read
from ase.geometry import minkowski_reduce
from pymatgen.core import Structure

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path[:0]=[str(ROOT),str(R)]
from checkpoint18_preflight import verify,sha
from src.transport.checkpoint18_supercell_geometry import row_HNF_supercells,shortest_periodic_translation
from src.transport.checkpoint18_geometry import minimum_image


def main():
    verify();parents=json.loads((R/'checkpoint18_parent_structures.json').read_text())
    states=pd.read_csv(R/'checkpoint18_source_cell_vacancy_states.csv')
    endpoints=pd.read_csv(R/'checkpoint18_pilot_endpoint_mapping.csv')
    directory=R/'checkpoint18_sources/proposed_supercell_shape_controls';directory.mkdir(parents=True,exist_ok=True)
    rows=[];inputs=[];summaries=[]
    for mid in ['mp-559240','mp-1199122']:
        state=states[states.material_id==mid];M=np.array(json.loads(state.iloc[0].source_cell_matrix),int)
        source=Structure.from_dict(parents[mid]);source.add_site_property('full_parent_index',list(range(len(source))))
        source.make_supercell(M);source.add_site_property('source_cell_site_index',list(range(len(source))))
        source_distance=shortest_periodic_translation(source.lattice.matrix)['shortest_translation_A']
        diagonal=np.diag([1,1,1]);axis=int(np.argmin(np.linalg.norm(source.lattice.matrix,axis=1)));diagonal[axis,axis]=2
        diagonal_distance=shortest_periodic_translation(diagonal@source.lattice.matrix)['shortest_translation_A']
        candidate=[]
        for number,H in enumerate(row_HNF_supercells(2)):
            cell=H@source.lattice.matrix;cert=shortest_periodic_translation(cell)
            reduced,_=minkowski_reduce(cell);independent=float(np.linalg.norm(reduced,axis=1).min())
            if abs(independent-cert['shortest_translation_A'])>1e-8:raise AssertionError('Independent Minkowski shortest-vector check differs')
            if not np.isclose(abs(np.linalg.det(cell))/source.volume,2.,rtol=1e-12):raise AssertionError('Cell search changes intended volume')
            row=dict(material_id=mid,candidate_id=f'{mid}_source_index2_HNF{number}',index_relative_to_source_cell=2,
                source_parent_matrix=json.dumps(M.tolist()),source_cell_HNF_matrix=json.dumps(H.tolist()),
                combined_parent_matrix=json.dumps((H@M).tolist()),cell_volume_A3=float(abs(np.linalg.det(cell))),
                shortest_self_image_A=cert['shortest_translation_A'],shortest_image_vector=json.dumps(cert['integer_image']),
                independent_Minkowski_shortest_A=independent,independent_disagreement_A=abs(independent-cert['shortest_translation_A']),
                complete_shortest_vector_search=cert['certified_complete'],search_images=cert['enumerated_nonzero_images'],
                source_shortest_self_image_A=source_distance,existing_diagonal_index2_self_image_A=diagonal_distance,
                selected=False,physical_convergence_verified=False)
            rows.append(row);candidate.append((row,H))
        maximum=max(row['shortest_self_image_A'] for row,H in candidate)
        near=[(row,H) for row,H in candidate if maximum-row['shortest_self_image_A']<=1e-8]
        chosen,H=min(near,key=lambda pair:tuple(pair[1].ravel()));chosen['selected']=True
        best=source.copy();best.make_supercell(H)
        endpoint=endpoints[(endpoints.material_id==mid)&(endpoints.endpoint=='initial')].sort_values('edge_id').iloc[0]
        reference_vacancy=int(endpoint.vacancy_supercell_site_index)
        labels=np.array(best.site_properties['source_cell_site_index'],int)
        vacancies=np.flatnonzero(labels==reference_vacancy)
        if len(vacancies)!=2:raise AssertionError('Index2 cell does not have exactly two copies of source vacancy site')
        Li_sites=int(best.composition['Li'])
        for name,removed,purpose in [
            ('one_vacancy_DILUTE_SOC',vacancies[:1],'one vacancy in doubled volume; CHANGED SOC; larger same-defect periodic-image separation'),
            ('two_vacancy_EXACT_REPLICATION_CONTROL',vacancies,'two exact ideal source-pattern copies; SAME SOC; periodic replication/numerical control, not new vacancy disorder or kinetic data')]:
            pair_distance=float(np.linalg.norm(minimum_image(best.lattice.matrix,best.frac_coords[removed[:1]],best.frac_coords[removed[1:]])[0,0])) if len(removed)==2 else np.nan
            nearest_defect=min(chosen['shortest_self_image_A'],pair_distance) if len(removed)==2 else chosen['shortest_self_image_A']
            if len(removed)==2 and abs(nearest_defect-source_distance)>1e-7:
                raise AssertionError('Exact source-pattern replication changed its nearest ideal vacancy separation')
            atoms=Atoms([s.specie.symbol for s in best],scaled_positions=best.frac_coords,cell=best.lattice.matrix,pbc=True)
            atoms.new_array('source_cell_site_index',labels.copy())
            atoms.new_array('full_parent_index',np.array(best.site_properties['full_parent_index'],int))
            if any(atoms[int(v)].symbol!='Li' for v in removed):raise AssertionError('A non-Li atom was removed')
            del atoms[list(removed)]
            atoms.info.update(checkpoint=18,proposal_status='UNRELAXED_GEOMETRIC_INPUT_NO_PHYSICAL_ENERGY',
                purpose=purpose,reference_source_edge_id=endpoint.edge_id,
                reference_vacancy_source_site=reference_vacancy,primary_training_structure=False,valid_material_label=False)
            path=directory/f'{mid}__index2_shape__{name}.extxyz';write(path,atoms,format='extxyz')
            restored=read(path,format='extxyz')
            if restored.calc is not None or not restored.pbc.all() or len(restored)!=len(best)-len(removed):
                raise AssertionError('Exported shape control changed count/PBC or acquired physical results')
            if not np.array_equal(restored.arrays['source_cell_site_index'],atoms.arrays['source_cell_site_index']):
                raise AssertionError('Source-site labels did not survive serialization')
            inputs.append(dict(material_id=mid,proposal_name=name,role='preferred cathode geometry preparation' if mid=='mp-559240' else 'NON-CATHODE methodology geometry only',
                relative_input_path=str(path.relative_to(ROOT)),input_sha256=sha(path),source_reference_edge_id=endpoint.edge_id,
                source_vacancy_full_site=reference_vacancy,source_cell_HNF_matrix=json.dumps(H.tolist()),
                combined_parent_matrix=json.dumps((H@M).tolist()),atom_count=len(atoms),Li_site_count=Li_sites,
                modeled_Li_ions=Li_sites-len(removed),vacancy_count=len(removed),vacancy_fraction=len(removed)/Li_sites,
                source_vacancy_fraction=1/(Li_sites/2),same_SOC_as_source=len(removed)==2,
                shortest_same_defect_self_image_A=chosen['shortest_self_image_A'],
                minimum_distinct_vacancy_pair_distance_A=pair_distance,
                minimum_all_ideal_vacancy_separation_including_images_A=nearest_defect,
                distinct_pair_metric_calculated_from_explicit_removed_sites=len(removed)==2,
                no_distinct_pair_metric_inferred_from_self_image=True,
                physical_phase_stability_verified=False,DFT_relaxed=False,rates_available=False,
                primary_material_label=False,geometric_purpose=purpose,
                interpretation='optional geometric shape control only; preserve original diagonal/pair proposals; no DFT cost, target or kinetic convergence inference'))
        summaries.append(dict(material_id=mid,source_shortest_self_image_A=source_distance,
            previous_diagonal_index2_self_image_A=diagonal_distance,best_of_seven_self_image_A=maximum,
            improvement_over_previous_diagonal_fraction=maximum/diagonal_distance-1,
            source_cell_HNF_matrix=H.tolist(),combined_parent_matrix=(H@M).tolist(),
            selected_ties_within1e_m8_A=len(near),dilute_one_vacancy_atoms=len(best)-1,fixed_SOC_replication_atoms=len(best)-2))
    pd.DataFrame(rows).to_csv(R/'checkpoint18_supercell_shape_candidates.csv',index=False)
    pd.DataFrame(inputs).to_csv(R/'checkpoint18_supercell_shape_input_manifest.csv',index=False)
    summary=dict(materials=summaries,commensurate_shape_candidates=len(rows),new_unrelaxed_inputs=len(inputs),
        independent_Minkowski_checks_passed=True,original_input_proposals_modified=False,
        original_calculation_requests_added=0,original_source_data_modified=False,DFT_jobs_launched=0,valid_material_labels=0,
        fixed_SOC_caution='two exact source-pattern replicas are a numerical/static replication control, not independent vacancy disorder or automatic finite-concentration rates; k-point folding must be converged',
        distance_caution='shortest lattice vector measures a defect and its own periodic image; distinct vacancy-pair separations need separate calculation',
        no_global_shape_or_cost_optimality_claim=True)
    (R/'checkpoint18_supercell_shape_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(json.dumps(summary,indent=2),flush=True)


if __name__=='__main__':main()
