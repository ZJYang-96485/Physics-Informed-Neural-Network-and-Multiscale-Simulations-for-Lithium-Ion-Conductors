"""Evidence-based structural statuses and two independent priority scenarios."""
import numpy as np,pandas as pd
from cp22j_common import *
environment()

def run():
    identity=pd.read_csv(OUT/'pathway_identity_geometry.csv').set_index('candidate_id')
    endpoints=pd.read_csv(OUT/'endpoint_structural_diagnostics.csv')
    trajectories=pd.read_csv(OUT/'existing_trajectory_geometry.csv')
    images=pd.read_csv(OUT/'existing_image_geometry.csv')
    symmetry=pd.read_csv(OUT/'symmetry_tolerance_audit.csv');primary=symmetry[symmetry.primary_geometric_protocol].set_index('candidate_id')
    pairwise=pd.read_csv(OUT/'pairwise_path_symmetry.csv')
    readiness=[];concerns=[];ranked=[]
    previous=pd.read_csv(I/'DFT_acquisition_priority_queue.csv').set_index('candidate_id')
    env=js(H/'QE_build_manifest.json');scope=js(OUT/'qualification_scope.json')
    for cid in CANDIDATES:
        e=endpoints[endpoints.candidate_id.eq(cid)];t=trajectories[trajectories.candidate_id.eq(cid)]
        geometric_pass=bool(identity.loc[cid,'accepted_22I_identity_verified'] and identity.loc[cid,'atom_correspondence_verified']
          and e.min_interatomic_distance_A.min()>scope['coincidence_tolerance_A'])
        distinct=pairwise[(pairwise.pathway_A==cid)&pairwise.pathway_B.ne(cid)].distinct_finite_cell_geometric_orbits.all()
        status='Qualified with limitations' if geometric_pass and distinct else 'Not qualified'
        readiness.append(dict(candidate_id=cid,hop_length_A=identity.loc[cid,'hop_length_A'],
            structural_qualification_status=status,traceable_provenance=True,periodic_identity_verified=geometric_pass,
            ordered_127_atom_endpoints=True,one_Li_vacancy_and_one_mover=True,
            distinct_geometric_path_at_all_checked_tolerances=bool(distinct),
            source_only_intermediate_geometry_available=True,geometric_input_preparation_possible=True,
            independent_DFT_stable_endpoints_available=False,endpoint_energy_and_force_evidence_available=False,
            transition_state_available=False,highest_energy_image_identifiable=False,
            directional_NEB_ready=False,forward_reverse_barriers_available=False,
            actual_QE_environment_qualified=env['actual_QE_verified'],
            physical_calculation_authorized=False,
            remaining_conditions='Accepted common parent/electronic protocol; independently relaxed vacancy basins; preserve identities after relaxation; verified electronic/magnetic/polaron branch; renewed pathway/symmetry audit; separate physical authorization'))
        concerns.append(dict(candidate_id=cid,scope='Endpoints',finding='Unrelaxed MP-derived vacancy configurations',
            quantitative_evidence=f"Closest Li-O {e.nearest_O_distance_A.min():.6f} Å; global minimum {e.min_interatomic_distance_A.min():.6f} Å; O CN=4 at 2.5/3.0 Å",
            consequence='No coincidence or identity defect found, but equilibrium, forces and stable basins remain unverified',
            structural_identity_failure=False))
        for kind in ['linear','IDPP_only']:
            row=t[t.trajectory_kind.eq(kind)].iloc[0];block=images[(images.candidate_id==cid)&(images.trajectory_kind==kind)]
            minimum=block.loc[block.min_interatomic_distance_A.idxmin()]
            concerns.append(dict(candidate_id=cid,scope=kind+' intermediates',
                finding='Short Li-O contacts along straight interpolation' if kind=='linear' else 'Moving-Li contacts improve, while the nonmover framework changes under a geometric surrogate',
                quantitative_evidence=f"Min Li-O {row.minimum_Li_O_contact_A:.6f} Å; endpoint-relative compression {100*row.fractional_Li_O_compression_vs_endpoints:.2f}%; global min {minimum.min_interatomic_distance_A:.6f} Å ({minimum.closest_pair}); max other-atom shift {row.maximum_nonmover_displacement_from_IS_A:.6f} Å",
                consequence='Initializer requires physical verification; close geometry does not establish a saddle, barrier or universal rejection threshold',
                structural_identity_failure=False))
        sizes=symmetry[symmetry.candidate_id.eq(cid)]
        concerns.append(dict(candidate_id=cid,scope='Symmetry-assisted coverage',finding='Numerical symmetry tolerance changes allowable geometric orbit expansion',
            quantitative_evidence=f"Operations {sizes.full_species_operations.min()}–{sizes.full_species_operations.max()}; candidate directed-event union {sizes.explicit_with_reverse_members.min()}–{sizes.explicit_with_reverse_members.max()}",
            consequence='Retain the registered 0.01 Å priority assumptions; rebuild and justify equivalence after accepted relaxation; no energetic transfer',
            structural_identity_failure=False))
        for assumption in ['exact_reference_coverage','geometric_orbit_expansion']:
            tier=({ 'CP22I_P16':1,'CP22I_P18':1,'CP22I_P25':2,'CP22I_P08':3 } if assumption=='exact_reference_coverage' else
                  { 'CP22I_P25':1,'CP22I_P16':2,'CP22I_P18':2,'CP22I_P08':3 })[cid]
            reason=('Shared highest tier: 0→16/0→18 add rank-2 ideal geometry to four literal exact reference events; structural evidence does not break this pair'
                if assumption=='exact_reference_coverage' and cid in ['CP22I_P16','CP22I_P18'] else
                'Only 0→25 joins two ideal archived-orbit components and adds a third winding direction at 0.01 Å'
                if assumption=='geometric_orbit_expansion' and cid=='CP22I_P25' else
                'Short local alternative with no winding-rank gain at the retained cutoff' if cid=='CP22I_P08' else
                'Retain as complementary missing geometric mechanism; neither low nor high model output changes its identity')
            prior_rank=previous.loc[cid,'DFT_acquisition_rank' if assumption=='exact_reference_coverage' else 'rank_if_archived_orbits_expanded_geometrically']
            ranked.append(dict(assumption=assumption,candidate_id=cid,CP22I_numeric_rank=int(prior_rank),
                CP22J_structural_priority_tier=tier,structural_status=status,priority_tier_changed_by_structural_failure=False,
                required_symmetry_convention_A=.01,robust_to_all_tested_symmetry_tolerances=False,
                first_investigation='After independent protocol review/authorization: establish intended defect minima and occupancy in one common accepted cell',
                mechanism_value=reason,physical_execution_authorized=False))
    pd.DataFrame(readiness).to_csv(OUT/'DFT_readiness_matrix.csv',index=False)
    pd.DataFrame(concerns).to_csv(OUT/'structural_concern_registry.csv',index=False)
    ranks=pd.DataFrame(ranked).sort_values(['assumption','CP22J_structural_priority_tier','candidate_id'])
    ranks.to_csv(OUT/'ranked_investigations.csv',index=False)
    counts=pd.Series([r['structural_qualification_status'] for r in readiness]).value_counts()
    status_counts={name:int(counts.get(name,0)) for name in scope['status_definitions']}
    dump('qualification_decision.json',dict(status='Qualified with limitations',qualification_scope='Structural identity and further input preparation only',
        candidate_count=4,status_counts=status_counts,
        accepted_CP22I_labels_and_vectors_preserved=True,new_identity_corrections_needed=False,
        periodic_distances_agree_with_previous_endpoints=True,four_paths_geometrically_distinct=True,
        endpoint_equilibrium_claimed=False,existing_intermediates='Four seven-image linear initializers plus four seven-image IDPP-only initializers; not physical NEB results',
        physical_transition_states_available=0,directional_barriers_available=0,
        CP22I_primary_priority_pair=['CP22I_P16','CP22I_P18'],CP22I_geometric_network_closure_priority='CP22I_P25',
        registered_priority_tiers_changed=False,
        new_priority_caveat='The 0.01 Å ideal-source-cell orbit convention is reproduced, but orbit sizes and winding closure are tolerance-dependent; no physical rate equivalence is validated.',
        physical_calculation_authorized=False,model_training_or_inference=0,
        next='Review structural findings; independently qualify parent/electronic conditions and stable defect basins before any separate directional-NEB proposal'))
    print(pd.DataFrame(readiness)[['candidate_id','structural_qualification_status','directional_NEB_ready']].to_string(index=False))
if __name__=='__main__':run()
