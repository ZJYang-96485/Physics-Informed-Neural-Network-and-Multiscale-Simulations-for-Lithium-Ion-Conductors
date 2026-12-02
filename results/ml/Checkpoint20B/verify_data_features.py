"""Audit source records and generate broad, pre-target endpoint features."""
from pathlib import Path
from collections import Counter
import json,gzip,sys,time
import numpy as np
import pandas as pd
from pymatgen.core import Element,Structure
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2];sys.path[:0]=[str(ROOT),str(OUT),str(ROOT/'results/ml/Checkpoint20A/XGBoost')]
from preflight import initialize,verify,log,A,SOURCE
from checkpoint20a_features import endpoint_features
from src.models.checkpoint19_geometry import as_structure
from src.transport.checkpoint18_geometry import certified_batch_image_search

def main():
    initialize();began=time.monotonic();folder=OUT/'Data';folder.mkdir(exist_ok=True)
    if (folder/'02_Broad_Endpoint_Features.csv').exists():raise FileExistsError('Preserve broad feature audit; create a new version')
    raw=json.loads(SOURCE.read_text());roster=pd.read_csv(A/'Checkpoint20A_XGB_Source_Audit_619.csv').fillna('');old=roster.set_index('source_record_id')
    audits=[];features=[]
    for count,item in enumerate(raw,1):
        sid=f"Devi2025:{item['jid']}";meta=old.loc[sid];a,b=as_structure(item['structure_ini']),as_structure(item['structure_fin'])
        vectors,offsets,certificate=certified_batch_image_search(a.lattice.matrix,b.frac_coords-a.frac_coords)
        lengths=np.linalg.norm(vectors,axis=1);order=np.argsort(lengths)[::-1];largest=int(order[0]);d1=lengths[largest];d2=lengths[order[1]] if len(order)>1 else 0.
        known=meta.mobile_ion;moving_species=a[largest].specie.symbol
        if meta.transfer_eligible:status='strict_single_periodic_position_change'
        elif d1>=1. and d2<=.3 and d1/max(d2,1e-12)>=5 and (not known or moving_species==known):status='dominant_hop_plus_small_relaxation_candidate_requires_review'
        elif sum(lengths>=1.)>=2:status='multiple_large_displacements_relaxation_or_collective_motion_unresolved'
        else:status='no_separated_hop_or_correspondence_unresolved'
        audits.append(dict(source_record_id=sid,atom_order_match=a.species==b.species,cell_matrices_equal=np.allclose(a.lattice.matrix,b.lattice.matrix,rtol=0,atol=1e-8),
          mobile_ion_existing=known,strict_gate_pass=bool(meta.transfer_eligible),largest_displacement_A=float(d1),second_displacement_A=float(d2),
          largest_displaced_species=moving_species,periodic_MIC_certified=certificate['certified_complete'],mover_interpretation=status,
          candidate_not_automatically_admitted=not bool(meta.transfer_eligible),target_eV=item['target'],XC=item['XC'],
          source_paper=meta.normalized_source_paper,calc_metadata_available='calc_metadata' in item,
          input_provenance='Independent source-dataset structure reconstruction and endpoint initialization; source paper Methods Workflow, not target NEB intermediates',
          independent_endpoint_availability='paper_workflow_supported_reconstruction; per-record original-target geometry equivalence unverified'))
        row=dict(meta.to_dict(),source_record_id=sid,feature_row_eligible=False,feature_status=status)
        if meta.transfer_eligible:
            mover=int(meta.mover_index)
            try:
                values,proof=endpoint_features(a,b,mover);ion=a[mover].specie.symbol;counts=Counter(x.specie.symbol for x in a);host=[x.specie.Z for x in a if x.specie.symbol!=ion];n=len(host)
                values.update(feat_mobile_ion_Na=float(ion=='Na'),x20_mobile_atomic_Z=float(Element(ion).Z),
                  robust_hop_length_A=proof['shortest_distance_initial_cell_A'],feat_mobile_ion_density_1e22_cm3=100*counts[ion]/a.volume,
                  feat_volume_per_atom_A3=a.volume/len(a),cp19_host_Z_mean=float(np.mean(host)),cp19_host_Z_std=float(np.std(host)),
                  cp19_initial_radial_distortion=values['x20_initial_radial_distortion'],cp19_initial_anion_q4=values['x20_initial_Q4'],cp19_initial_point_voronoi_A3=values['x20_initial_voronoi_A3'],
                  **{f'feat_host_fraction_{element}':counts.get(element,0)/n for element in ['O','F','P']})
                row.update(values,feature_row_eligible=True,feature_status='complete_core_with_optional_direction_missingness',
                  geometry_certificate=json.dumps(proof,default=str,sort_keys=True))
            except (ValueError,IndexError,KeyError,RuntimeError) as error:row['feature_status']='geometry_quarantine: '+str(error)
        features.append(row)
        if count%50==0:print('Audited/featurized',count,'of619',flush=True)
    audit=pd.DataFrame(audits);data=pd.DataFrame(features)
    audit.to_csv(folder/'02_Original619_Record_Audit.csv',index=False);data.to_csv(folder/'02_Broad_Endpoint_Features.csv',index=False)
    source=json.loads(gzip.decompress((A/'sources/fpdeerr_ion_migration_neb_reference.json.gz').read_bytes()));new=[]
    source_meta=pd.read_csv(A/'Checkpoint20A_XGB_FPDeErr_DFT154.csv').set_index('pathway_key')
    for key in source['common_pathway_keys']:
        item=source['pathways'][key];images=sorted(item['dft_neb_reference']['images'],key=lambda x:x['image_index']);energies=np.array([x['energy_total_eV'] for x in images]);structures=[Structure.from_dict(x['structure']) for x in images]
        if len(images)!=7 or not np.isfinite(energies).all():raise ValueError('Bad DFT reference '+key)
        continuity=[]
        for first,last in zip(structures,structures[1:]):
            if first.species!=last.species:raise ValueError('Image atom correspondence changed')
            vv,_,_=certified_batch_image_search(first.lattice.matrix,last.frac_coords-first.frac_coords);continuity.append(float(np.linalg.norm(vv,axis=1).max()))
        relation=item['endpoint_correspondence']['orientation_relation'];meta=source_meta.loc[key]
        new.append(dict(source_record_id='FPDeErr2026:'+key,pathway_key=key,mobile_ion=meta.mobile_ion,orientation=relation,
          DFT_image_count=7,forward_barrier_eV=float(energies.max()-energies[0]),reverse_barrier_eV=float(energies.max()-energies[-1]),
          atom_order_continuous=True,maximum_neighbor_image_displacement_A=max(continuity),
          source_inputs_are_unrelaxed=True,independent_DFT_relaxed_final_endpoint_verified=False,
          original_target_contract_harmonized=False,DFT_protocol_details_complete=False,cathode_role='unreviewed',pooled_training_eligible=False,
          review_reason='source endpoint-to-DFT orientation; per-run protocol; original Em convention; path duplicates; independent endpoint relaxation and role'))
    new=pd.DataFrame(new);new.to_csv(folder/'02_FPDeErr154_Review.csv',index=False)
    ledger=pd.read_csv(A/'Checkpoint20A_XGB_Curated_Database_v2.csv');ledger['database_version']='DFT_path_registry_v3_typed_review'
    ledger=ledger.merge(audit[['source_record_id','mover_interpretation','independent_endpoint_availability']],on='source_record_id',how='left',validate='one_to_one')
    ledger['source_target_unchanged']=True;ledger.to_csv(folder/'02_Curated_Database_v3.csv',index=False)
    candidates=[name for name in data if name.startswith(('feat_','cp19_','x20_')) or name=='robust_hop_length_A']
    coverage=[]
    for scope,part in [('original619',data),('strict_geometry_candidates',data[data.feature_row_eligible])]:
        for name in candidates:coverage.append(dict(population=scope,feature_name=name,records=len(part),valid=int(part[name].notna().sum()),coverage_pct=100*part[name].notna().mean()))
    pd.DataFrame(coverage).to_csv(folder/'02_Feature_Coverage.csv',index=False)
    (folder/'02_Original619_Verification.md').write_text(f'''# Original619 verification\n\nAll619 records retained; strict gate {int(roster.transfer_eligible.sum())}, unresolved {int((~roster.transfer_eligible).sum())}. No target changes. Certified triclinic displacements classify unresolved coordinate changes without equating all relaxation with collective migration. Candidate interpretations are not new label/geometry approvals.\n\n{audit.mover_interpretation.value_counts().to_string()}\n\nThe original source workflow reconstructs host structures independently of collected NEB barriers and initializes vacancy endpoints from known paths (Devi2025, Methods Workflow). These are record-linked reconstructed inputs, not verified original-NEB endpoint geometries. Detailed target-protocol metadata is absent locally. New154 unrelaxed inputs and finalized target images are separate; no intermediate target structure is a predictor.\n''')
    (folder/'02_Feature_Quality_Audit.md').write_text('''# Feature quality and prediction contract\n\nFrozen12 plus separate35-column registry/block definitions are inherited without changing CP20A. Initial/final/delta triplets are algebraically dependent; use initial+delta. Site descriptors use each endpoint own cell, so endpoint deltas can contain strain effects. Direction/interpolation requires common cells and an unambiguous periodic image. Point Voronoi partition volume is not ionic free volume; occupied ion density is not vacancy concentration; shortest endpoint displacement is not a verified relaxed NEB path; straight-line clearance is not its transition-state bottleneck. Missingness and imputation are reported and training-only.\n\nAll151 unresolved rows remain visible. The154 new references remain quarantined: finalized DFT pathway images are used only for label/continuity audit, and independent relaxed endpoint/protocol/role/target-convention equivalence is unverified. No automatic source-label repair or cross-fidelity pooling.\n''')
    log('broad_feature_and_source_review_complete',command=' '.join(sys.argv),elapsed_seconds=time.monotonic()-began,
      records=len(data),geometry_complete=int(data.feature_row_eligible.sum()),new154_quarantined=True);verify();print('Completed619 records; usable core:',int(data.feature_row_eligible.sum()))

if __name__=='__main__':main()
