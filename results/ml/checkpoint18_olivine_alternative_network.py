"""Practical future cathode alternative, deliberately outside primary cohort.

Geometry comes from Nishimura's experimentally determined LiFePO4 table. No
Devi/Morgan barrier is transferred to any edge. Cutoff-defined graph dimension
is contrasted with the need for energetic and defect-mechanism verification.
"""
import json,sys
from pathlib import Path
import pandas as pd
from pymatgen.core import Structure
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';REF=ROOT/'references/checkpoint18'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(R))
from checkpoint18_preflight import verify
from src.transport.checkpoint18_geometry import enumerate_edges,graph_topology,symmetry_site_maps,symmetry_orbit


def main():
    verify();path=R/'checkpoint18_sources/Nishimura2008_TableS1_LiFePO4_reconstruction.cif'
    structure=Structure.from_file(path);mobile,broad=enumerate_edges(structure,cutoff_A=6.)
    analyzer=SpacegroupAnalyzer(structure,symprec=.01)
    maps=symmetry_site_maps(structure,mobile,analyzer.get_symmetry_operations(),tolerance_A=.02)
    rows=[];summaries=[]
    for cutoff in [3.25,4.,4.75,5.75,6.]:
        edges={e:d for e,d in broad.items() if d<=cutoff+1e-10};topology=graph_topology(len(mobile),edges)
        for e,d in sorted(edges.items()):
            representative=min(symmetry_orbit(e,maps))
            rows.append(dict(alternative_id='LiFePO4_Pnma_experimental_geometry_only',cutoff_A=cutoff,
                source_Li_index=e.source,target_Li_index=e.target,periodic_a=e.image[0],periodic_b=e.image[1],periodic_c=e.image[2],
                hop_length_A=d,orbit_representative=str(representative),
                structure_fidelity='room-temperature-in-air experimental neutron-diffraction table reconstruction; not DFT geometry',
                source_DOI='10.1038/nmat2251',source_location='SI TableS1',
                exact_new_DFT_path_available=False,accepted_barrier_eV=None,attempt_frequency_Hz=None,
                primary_DFT_cohort_eligible=False,network_kinetic_completeness=False))
        summaries.append(dict(cutoff_A=cutoff,experimental_Li_sites=len(mobile),directed_geometric_edges=len(edges),
            symmetry_unique_geometric_orbits=len({min(symmetry_orbit(e,maps)) for e in edges}),
            geometric_quotient_components=topology['quotient_component_count'],
            geometric_max_component_dimension=topology['max_component_dimension'],
            component_dimensions=json.dumps(topology['component_dimensions']),
            source_axis_convention='Nishimura TableS1 Pnma; no Pbnm-axis substitution',
            kinetic_dimension_inferred_from_cutoff=False))
    pd.DataFrame(rows).to_csv(R/'checkpoint18_olivine_alternative_geometric_edges.csv',index=False)
    pd.DataFrame(summaries).to_csv(R/'checkpoint18_olivine_alternative_network_summary.csv',index=False)
    protocol=[]
    for name,barrier in [('GGA_PBE',.310),('GGA_PBE_plus_U',.422),('SCAN',.392),('SCAN_plus_U',.417)]:
        protocol.append(dict(material='LiFePO4',reported_direction='Pnma b axis',method=name,reported_migration_barrier_eV=barrier,
            source_DOI='10.1038/s41524-022-00837-0',source_location='Table1, electrodes row olivine-LiFePO4',
            source_url='https://sai-mat-group.github.io/pdfs/papers/devi-npjcm-2022.pdf',
            evidence='primary author PDF table reviewed',
            exact_LiTraj_path_correspondence=False,primary_training_eligible=False,
            interpretation='protocol-sensitivity context; not four independent mobility materials or interchangeable barrier labels'))
    pd.DataFrame(protocol).to_csv(REF/'DFT_protocol_comparison_context.csv',index=False)
    note=dict(alternative='Pnma LiFePO4',status='practical future cathode alternative, not a primary LiTraj pilot or valid mobility label',
        existing_data='Devi reconstructed coordinates and literature barriers; original8FU versus reconstructed16FU SOC mismatch remains',
        geometry_source='10.1038/nmat2251; SI TableS1 room temperature in air; no numeric temperature inferred',
        mechanism_context='Morgan2004 distinguishes fast b-chain, difficult c crossover and interplane pathways; its assumed-frequency diffusion estimates are not adopted',
        defect_context='Malik2010,10.1021/nl1023595: point-defect blocking and particle size can change effective transport, beyond a perfect bulk graph',
        needed_inputs=['independent protocol-aligned equilibrium/defect structures','verified SOC and phase stability',
            'complete relevant path mechanisms including defect bypass if modeling real specimens','IS/TS phonons and globally balanced rates',
            'explicit carrier concentration and particle/defect scope'],
        source_values_mixed_into_primary=False,material_mobility_labels_created=0,
        note='A larger distance cutoff increases geometric dimensionality; it cannot establish usable kinetic crossover.')
    (R/'checkpoint18_olivine_alternative_readiness.json').write_text(json.dumps(note,indent=2)+'\n')
    verify();print(pd.DataFrame(summaries).to_string(index=False))


if __name__=='__main__':main()
