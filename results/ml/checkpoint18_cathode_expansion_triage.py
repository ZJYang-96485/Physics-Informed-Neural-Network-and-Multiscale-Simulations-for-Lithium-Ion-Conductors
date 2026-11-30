"""Acquisition triage from existing exact-ID MP links, not new training data.

Ranks missing geometric-orbit count and atom-count workload, never low barriers.
Provisional families and computed electrode identity do not prove cathode phases.
The LiFeSnO4 primary-paper check is deliberately separate from the pilot cohort.
"""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from pymatgen.core import Structure,Lattice
from pymatgen.analysis.structure_matcher import StructureMatcher

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';REF=ROOT/'references/checkpoint18';sys.path[:0]=[str(ROOT),str(R)]
from checkpoint18_preflight import verify,sha


def experimental_stannoferrites():
    # Original author manuscript, printed p346 TableII (Pmcn 4c, x=1/4),
    # p348 TableV (P63mc). Partial occupancies are preserved exactly as printed.
    high=Structure.from_spacegroup('Pmcn',Lattice.orthorhombic(3.066,5.066,9.874),
        [{'Li':.25},{'Li':.25},{'Fe':.5,'Sn':.5},'O','O'],
        [[.25,.86,.44],[.25,.97,.57],[.25,.981,.1418],[.25,.687,.284],[.25,.212,-.040]])
    low=Structure.from_spacegroup(186,Lattice.hexagonal(6.012,9.776),
        ['Sn',{'Sn':2/6,'Li':.88/6,'Fe':3.12/6},{'Li':.56,'Fe':.44},'Li','O','O','O','O'],
        [[1/3,2/3,.497],[.167,-.167,.214],[1/3,2/3,-.082],[0,0,.51],
         [0,0,.325],[1/3,2/3,.107],[.481,-.481,.342],[.160,-.160,.612]])
    if high.composition.reduced_formula!='LiFeSnO4' or low.composition.reduced_formula!='LiFeSnO4':
        raise AssertionError('Original mixed occupancy transcription changes the formula')
    return {'HT_Pmcn_ramsdellite':high,'LT_P63mc_hexagonal':low}


def oxygen_or_cation_role(s,oxygen_only=False):
    sites=[site for site in s if not oxygen_only or 'O' in {e.symbol for e in site.species}]
    return Structure(s.lattice,['O' if 'O' in {e.symbol for e in site.species} else 'Al' for site in sites],
        [site.frac_coords for site in sites])


def main():
    verify();links=pd.read_csv(R/'checkpoint18_mp_electrode_identity_crosswalk.csv')
    coverage=pd.read_csv(R/'checkpoint18_all_parent_geometric_coverage.csv')
    families=pd.read_csv(R/'checkpoint18_structural_family_proposal.csv')
    rec=pd.read_csv(R/'checkpoint18_litraj_barrier_reconciliation.csv')
    pilots=pd.read_csv(R/'checkpoint18_cathode_pilot_candidates.csv')
    verified=set(pilots[pilots.parent_experimental_coordinates_verified & pilots.cathode_identity_literature_supported].material_id) if 'cathode_identity_literature_supported' in pilots else {'mp-559240'}
    groups=rec.groupby('material_id').agg(minimum_source_DFT_atom_count=('atom_count','min'),
        maximum_source_DFT_atom_count=('atom_count','max'),source_mechanism_review_flags=('mechanistic_review_required','sum'))
    frame=links.merge(coverage,on='material_id',suffixes=('_MP_link','_graph'),validate='one_to_one')
    frame=frame.merge(families[['material_id','structural_family_proposal','family_parent_count']],on='material_id',validate='one_to_one').merge(groups,on='material_id',validate='one_to_one')
    frame['source_parent_exact_cathode_phase_verified_in_CP18']=frame.material_id.isin(verified)
    frame['literal_id_link_is_experimental_evidence']=False
    frame['minimum_radius_graph_is_complete_rate_network']=False
    frame['eligible_material_mobility_label']=False
    frame['triage_basis']='phase review first, then missing geometric orbits and atom-count workload; no barrier-value ranking'
    frame['phase_next_requirement']='primary numerical coordinates/occupancy and ordered-disordered relation; experimental cathode use; exact source configuration review'
    frame=frame.sort_values(['source_parent_exact_cathode_phase_verified_in_CP18','missing_orbits_at_min_radius','minimum_source_DFT_atom_count','material_id'],ascending=[False,True,True,True]).reset_index(drop=True)
    frame.insert(0,'review_priority',np.arange(1,len(frame)+1))
    frame.to_csv(R/'checkpoint18_future_cathode_acquisition_triage.csv',index=False)
    representatives=frame.drop_duplicates('structural_family_proposal').copy()
    representatives['selection_status']='one review lead per PROVISIONAL grouping proposal, not an accepted independent labeled family'
    representatives.to_csv(R/'checkpoint18_future_family_acquisition_leads.csv',index=False)
    prototypes=experimental_stannoferrites()
    parent=Structure.from_dict(json.loads((R/'checkpoint18_parent_structures.json').read_text())['mp-756311'])
    comparison=[]
    for label,experimental in prototypes.items():
        for scope in ['full_species_and_occupancy','oxygen_only','all_cation_role_geometry']:
            a,b=(experimental,parent) if scope=='full_species_and_occupancy' else (
                oxygen_or_cation_role(experimental,scope=='oxygen_only'),oxygen_or_cation_role(parent,scope=='oxygen_only'))
            for tol in [.1,.2,.3]:
                matcher=StructureMatcher(ltol=.2,stol=tol,angle_tol=5,primitive_cell=True,attempt_supercell=True,scale=True)
                rms=matcher.get_rms_dist(a,b)
                comparison.append(dict(material_id='mp-756311',source_parent_spacegroup='Imma',
                    experimental_model=label,comparison_scope=scope,normalized_site_tolerance=tol,
                    correspondence_found=rms is not None,normalized_RMS=np.nan if rms is None else rms[0],
                    normalized_max=np.nan if rms is None else rms[1],
                    experimental_occupancy_model='mixed species and/or partial Li sites retained; not silently ordered',
                    source_atom_count=len(parent),experimental_site_count=len(experimental),
                    phase_verified=False,primary_mobility_eligible=False,
                    interpretation='negative or role-only geometry check; cannot promote a formula-level insertion reference to exact source-phase evidence',
                    primary_doi='10.1016/0022-4596(81)90401-1',insertion_reference_doi='10.1021/ic00205a014'))
    pd.DataFrame(comparison).to_csv(R/'checkpoint18_stannoferrite_phase_comparison.csv',index=False)
    transcription=dict(primary_doi='10.1016/0022-4596(81)90401-1',
        author_repository_url='https://orbi.uliege.be/bitstream/2268/307018/1/Tarte_Two%20Polymorphous%20Lithium%20Stannoferrites%20LiFeSnO4.pdf',
        primary_locations={'HT':'printed p346 TableII, lattice p345','LT':'printed p348 TableV, lattice p347'},
        visually_checked_tables=True,mixed_occupancies_preserved=True,
        full_paper_review_scope='structure/synthesis tables and corresponding text; no quantitative intrinsic mobility value extracted',
        insertion_evidence_scope='Greenblatt1985 author-institution abstract and publisher bibliographic record; full article not claimed reviewed',
        prototypes={k:s.as_dict() for k,s in prototypes.items()},
        role_matching_warning='Al is an anonymous all-cation geometry placeholder only; not chemistry, phase verification or an ML feature',
        parent_sha256=sha(R/'checkpoint18_parent_structures.json'),primary_training_data_changed=False)
    paper=Path('/tmp/checkpoint18_Choisnet1981.pdf')
    if paper.exists():transcription['reviewed_PDF_sha256']=sha(paper)
    (REF/'stannoferrite_structure_transcription.json').write_text(json.dumps(transcription,indent=2)+'\n')
    summary=dict(exact_MP_endpoint_ID_links=len(frame),unique_LiTraj_parent_IDs=frame.material_id.nunique(),
        provisional_families=frame.structural_family_proposal.nunique(),all_minimum_radius_geometric_orbits_covered=int(frame.all_minimum_geometric_edges_covered.sum()),
        accepted_material_mobility_labels=0,accepted_independent_training_families=0,
        new_DFT_or_ML_jobs=0,scientific_dataset_downloads=0,
        stannoferrite_full_species_matches=int(sum(x['correspondence_found'] for x in comparison if x['comparison_scope']=='full_species_and_occupancy')),
        caveat='computed electrode IDs and low missing-orbit counts define acquisition leads only; reference phase/SOC, phonons, coherent rates and convergence remain necessary')
    (R/'checkpoint18_future_acquisition_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(json.dumps(summary,indent=2),flush=True)


if __name__=='__main__':main()
