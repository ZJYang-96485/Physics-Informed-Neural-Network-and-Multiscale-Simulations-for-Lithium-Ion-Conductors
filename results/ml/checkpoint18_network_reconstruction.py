"""Exact path-ID checks and explicitly incomplete periodic pilot graphs.

MP-derived parent graph geometry is kept separate from DFT-relaxed vacancy
features. Source barriers are diagnostic metadata, never geometrical features.
The graph is a cutoff-defined candidate list, not a guaranteed complete list of
physical mechanisms. It does not provide rates or a mobility label.
"""
import argparse, io, json, sys, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from ase.io import read
from scipy.optimize import linear_sum_assignment
from pymatgen.core import Structure
from pymatgen.util.coord import pbc_shortest_vectors
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer

ROOT = Path(__file__).resolve().parents[2]
R = ROOT/'results/ml'
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(R))
from checkpoint18_preflight import verify
from src.transport.checkpoint18_geometry import (
    PeriodicEdge, enumerate_edges, symmetry_site_maps, symmetry_orbit,
    graph_topology, line_clearance)

PILOTS = ['mp-559240', 'mp-759726', 'mp-850798', 'mp-13725', 'mp-2878', 'mp-1176698', 'mp-1199122']
CUTOFFS = [3., 3.25, 3.5, 4., 4.5, 5., 6., 8.]


def parse_edge(edge_id):
    mid, i, j, x, y, z = edge_id.split('_')
    return mid, PeriodicEdge(int(i), int(j), (int(x), int(y), int(z)))


def frames(z, edge_id, kind):
    return read(io.StringIO(z.read(f'nebDFT2k/{edge_id}_{kind}.xyz').decode()), index=':', format='extxyz')


def audit_path_geometry(z, parents, reconciliation):
    rows = []
    for r in reconciliation.itertuples(index=False):
        mid, edge = parse_edge(r.edge_id)
        parent = parents[mid]
        li = [i for i, s in enumerate(parent) if s.specie.symbol == 'Li']
        initial = frames(z, r.edge_id, 'init')
        delta = initial[-1].positions-initial[0].positions
        norms = np.linalg.norm(delta, axis=1)
        moving = int(norms.argmax())
        predicted = (parent[edge.target].frac_coords+np.array(edge.image)-parent[edge.source].frac_coords)@parent.lattice.matrix
        M = initial[0].cell.array@np.linalg.inv(parent.lattice.matrix)
        integer_M = np.rint(M).astype(int)
        all_symbols = [a.get_chemical_symbols() for a in initial]
        labels = initial[0].arrays.get('index')
        offsets = initial[0].arrays.get('offset')
        free_flags = initial[0].arrays.get('freezed')
        labels_available = labels is not None and offsets is not None
        metadata_distance = float('nan'); metadata_species = False
        mover_metadata = False; mobile_mask_ok = False
        if labels_available:
            labels = np.asarray(labels, int); offsets = np.asarray(offsets, float)
            metadata_species = all(parent[int(k)].specie.symbol == symbol for k, symbol in zip(labels, all_symbols[0]))
            expected_cart = (parent.frac_coords[labels]+offsets)@parent.lattice.matrix
            origin = initial[0].positions[1]-expected_cart[1]
            residual_frac = (initial[0].positions-expected_cart-origin)@np.linalg.inv(initial[0].cell.array)
            vectors = pbc_shortest_vectors(Structure(initial[0].cell.array, all_symbols[0], initial[0].get_scaled_positions()).lattice,
                np.zeros((1,3)), residual_frac)[0]
            metadata_distance = float(np.linalg.norm(vectors,axis=1).max())
            mover_metadata = int(labels[moving]) == edge.source
        if free_flags is not None:
            mobile_mask_ok = np.flatnonzero(~np.asarray(free_flags,bool)).tolist() == [moving]
        parent_counts = parent.composition.get_el_amt_dict()
        dft_counts = initial[0].symbols.formula.count()
        removed = {e: int(round(v*np.linalg.det(integer_M)))-dft_counts.get(e, 0) for e, v in parent_counts.items()}
        rows.append(dict(edge_id=r.edge_id, material_id=mid, source_full_parent_index=edge.source, target_full_parent_index=edge.target,
            source_Li_index=li.index(edge.source) if edge.source in li else None,
            target_Li_index=li.index(edge.target) if edge.target in li else None,
            source_and_target_are_Li=(edge.source in li and edge.target in li),
            original_parent_index_offset_metadata_available=labels_available,
            original_metadata_species_match=metadata_species,
            original_metadata_coordinate_max_error_A=metadata_distance,
            original_metadata_mover_source_match=mover_metadata,
            original_freezed_mask_identifies_mover=mobile_mask_ok,
            freezed_is_not_an_ASE_DFT_constraint='source VASP script does not convert this auxiliary array into FixAtoms',
            periodic_a=edge.image[0], periodic_b=edge.image[1], periodic_c=edge.image[2],
            unrelaxed_mover_atom_index=moving, unrelaxed_mover_symbol=all_symbols[0][moving],
            other_atom_max_displacement_A=float(np.max(np.delete(norms, moving))),
            source_hop_vector_agreement_A=float(np.linalg.norm(delta[moving]-predicted)),
            source_hop_length_A=float(np.linalg.norm(predicted)),
            supercell_matrix=json.dumps(integer_M.tolist()),
            supercell_integer_residual=float(np.max(abs(M-integer_M))),
            supercell_determinant=int(round(np.linalg.det(integer_M))),
            removed_atoms_by_element=json.dumps(removed, sort_keys=True),
            exactly_one_Li_removed=(removed.get('Li') == 1 and all(v == 0 for e, v in removed.items() if e != 'Li')),
            init_species_order_consistent=all(s == all_symbols[0] for s in all_symbols),
            init_all_images_PBC=all(a.pbc.all() for a in initial),
            init_cell_constant=all(np.allclose(a.cell.array, initial[0].cell.array, atol=1e-8, rtol=0) for a in initial)))
    out = pd.DataFrame(rows)
    out['exact_source_hop_verified'] = ((out.source_hop_vector_agreement_A < 1e-5)
        & (out.other_atom_max_displacement_A < 1e-6) & out.exactly_one_Li_removed
        & (out.supercell_integer_residual < 1e-5) & (out.unrelaxed_mover_symbol == 'Li') & out.source_and_target_are_Li)
    out.to_csv(R/'checkpoint18_path_geometry_integrity.csv', index=False)
    return out


def endpoint_map(parent, unrelaxed):
    """Species-preserving parent-supercell mapping, origin searched explicitly.

    Coordinates in the unrelaxed initial images should match parent sites
    essentially exactly. Relaxed coordinates are NOT used to choose a more
    convenient parent identity. Multiple symmetry-equivalent origins are valid;
    endpoint parent-index consistency with the verified path ID is checked by
    the caller and recorded separately.
    """
    M = np.rint(unrelaxed[0].cell.array@np.linalg.inv(parent.lattice.matrix)).astype(int)
    supercell = parent.copy()
    supercell.add_site_property('full_parent_index', list(range(len(parent))))
    supercell.make_supercell(M)
    symbols = np.array([s.specie.symbol for s in supercell])
    actual_symbols = np.array(unrelaxed[0].get_chemical_symbols())
    host = sorted(set(actual_symbols)-{'Li'})
    anchor = min(host, key=lambda e: int(sum(actual_symbols == e)))
    frac = unrelaxed[0].get_scaled_positions()
    best = None
    for candidate in np.flatnonzero(symbols == anchor):
        shift = frac[np.flatnonzero(actual_symbols == anchor)[0]]-supercell.frac_coords[candidate]
        assignment, vectors = {}, []
        for symbol in host:
            x = np.flatnonzero(actual_symbols == symbol); y = np.flatnonzero(symbols == symbol)
            v, d2 = pbc_shortest_vectors(supercell.lattice, frac[x], supercell.frac_coords[y]+shift, return_d2=True)
            i, j = linear_sum_assignment(d2)
            vectors.extend(v[i, j]); assignment.update(zip(x[i].tolist(), y[j].tolist()))
        score = float(np.mean(np.linalg.norm(vectors, axis=1)**2))
        if best is None or score < best[0]-1e-20:
            best = (score, shift, assignment)
    score, shift, host_assignment = best
    endpoint_assignments, vacancies, rms = [], [], []
    for atoms in (unrelaxed[0], unrelaxed[-1]):
        x = np.flatnonzero(actual_symbols == 'Li'); y = np.flatnonzero(symbols == 'Li')
        v, d2 = pbc_shortest_vectors(supercell.lattice, atoms.get_scaled_positions()[x], supercell.frac_coords[y]+shift, return_d2=True)
        i, j = linear_sum_assignment(d2)
        assignment = dict(host_assignment); assignment.update(zip(x[i].tolist(), y[j].tolist()))
        endpoint_assignments.append(assignment)
        vacancy = sorted(set(y.tolist())-set(y[j].tolist()))
        if len(vacancy) != 1:
            raise ValueError('Mapping requires exactly one vacancy')
        vacancies.append(vacancy[0]); rms.append(float(np.sqrt(np.mean(d2[i, j]))))
    return supercell, shift, endpoint_assignments, vacancies, score**.5, rms


def pilot_mapping(z, parent, edge_id):
    initial, relaxed = frames(z, edge_id, 'init'), frames(z, edge_id, 'relaxed')
    supercell, shift, assignments, vacancies, host_rms, li_rms = endpoint_map(parent, initial)
    li_parent = [i for i, site in enumerate(parent) if site.specie.symbol == 'Li']
    parent_index = np.array(supercell.site_properties['full_parent_index'])
    mid, edge = parse_edge(edge_id)
    rows, endpoint_stats = [], []
    for endpoint, atoms, assignment, vacancy in zip(['initial', 'final'], [relaxed[0], relaxed[-1]], assignments, vacancies):
        vectors = []
        for atom, super_index in sorted(assignment.items()):
            vector = pbc_shortest_vectors(supercell.lattice, atoms.get_scaled_positions()[atom:atom+1],
                (supercell.frac_coords[super_index]+shift)[None, :])[0, 0]
            distance = float(np.linalg.norm(vector)); vectors.append(distance)
            rows.append(dict(edge_id=edge_id, material_id=mid, endpoint=endpoint, atom_index=atom,
                element=atoms[atom].symbol, supercell_site_index=super_index,
                full_parent_index=int(parent_index[super_index]),
                Li_sublattice_index=li_parent.index(int(parent_index[super_index])) if atoms[atom].symbol == 'Li' else None,
                parent_to_relaxed_distance_A=distance, origin_shift_fractional=json.dumps(shift.tolist()),
                assignment_method='unrelaxed species-preserving Hungarian assignment; labels carried to relaxed endpoint'))
        host_distances = [r['parent_to_relaxed_distance_A'] for r in rows if r['endpoint'] == endpoint and r['element'] != 'Li']
        li_distances = [r['parent_to_relaxed_distance_A'] for r in rows if r['endpoint'] == endpoint and r['element'] == 'Li']
        vacancy_parent = int(parent_index[vacancy])
        endpoint_stats.append(dict(edge_id=edge_id, material_id=mid, endpoint=endpoint,
            vacancy_supercell_site_index=vacancy, vacancy_parent_index=vacancy_parent,
            vacancy_Li_index=li_parent.index(vacancy_parent),
            expected_vacancy_Li_index=li_parent.index(edge.target if endpoint == 'initial' else edge.source),
            endpoint_vacancy_index_matches_source=(vacancy_parent == (edge.target if endpoint == 'initial' else edge.source)),
            unrelaxed_host_mapping_rms_A=host_rms, unrelaxed_Li_mapping_rms_A=li_rms[0 if endpoint == 'initial' else 1],
            relaxed_host_mapping_rms_A=float(np.sqrt(np.mean(np.array(host_distances)**2))),
            relaxed_host_mapping_max_A=max(host_distances), relaxed_Li_mapping_rms_A=float(np.sqrt(np.mean(np.array(li_distances)**2))),
            relaxed_Li_mapping_max_A=max(li_distances), origin_shift_fractional=json.dumps(shift.tolist())))
    return rows, endpoint_stats


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--archive', type=Path, default=Path('/tmp/checkpoint17_nebDFT2k.zip'))
    args = parser.parse_args(); verify()
    parents = {mid: Structure.from_dict(s) for mid, s in json.loads((R/'checkpoint18_parent_structures.json').read_text()).items()}
    rec = pd.read_csv(R/'checkpoint18_litraj_barrier_reconciliation.csv')
    z = zipfile.ZipFile(args.archive)
    integrity = audit_path_geometry(z, parents, rec)
    mapping_rows, mapping_stats, graph_rows, summaries, missing = [], [], [], [], []
    for mid in PILOTS:
        parent = parents[mid]
        selected = rec[rec.material_id == mid]
        for edge_id in selected.edge_id:
            rows, stats = pilot_mapping(z, parent, edge_id)
            mapping_rows.extend(rows); mapping_stats.extend(stats)
        analyzer = SpacegroupAnalyzer(parent, symprec=.01)
        operations = analyzer.get_symmetry_operations(cartesian=False)
        mobile, broad = enumerate_edges(parent, cutoff_A=max(CUTOFFS))
        maps = symmetry_site_maps(parent, mobile, operations, tolerance_A=.02)
        orbit_lookup = {}
        for e in broad:
            orbit_lookup[e] = min(symmetry_orbit(e, maps))
        source_by_orbit = {}
        for path in selected.itertuples(index=False):
            _, edge = parse_edge(path.edge_id)
            edge = PeriodicEdge(mobile.index(edge.source), mobile.index(edge.target), edge.image)
            source_by_orbit.setdefault(min(symmetry_orbit(edge, maps)), []).append(path)
        clearance_cache = {}
        for cutoff in CUTOFFS:
            edges = {e: d for e, d in broad.items() if d <= cutoff+1e-8}
            covered = {e for e in edges if orbit_lookup[e] in source_by_orbit}
            geometric = graph_topology(len(mobile), edges)
            covered_topology = graph_topology(len(mobile), covered)
            orbits = sorted({orbit_lookup[e] for e in edges})
            for orbit_number, representative in enumerate(orbits):
                orbit_edges = [e for e in edges if orbit_lookup[e] == representative]
                paths = source_by_orbit.get(representative, [])
                if representative not in clearance_cache:
                    clearance_cache[representative] = line_clearance(parent, mobile, representative, 201)
                for e in sorted(orbit_edges):
                    graph_rows.append(dict(material_id=mid, parent_formula=parent.composition.reduced_formula,
                        graph_geometry_fidelity='LiTraj MP-derived parent; not DFT-relaxed vacancy network',
                        cutoff_A=cutoff, source_Li_index=e.source, target_Li_index=e.target,
                        source_full_parent_index=mobile[e.source], target_full_parent_index=mobile[e.target],
                        initial_vacancy_Li_index=e.target, final_vacancy_Li_index=e.source,
                        direction_convention='ion source->target; vacancy target->source; configuration energies follow vacancy occupancy',
                        periodic_a=e.image[0], periodic_b=e.image[1], periodic_c=e.image[2],
                        hop_length_A=edges[e], orbit_id=f'{mid}__'+str(representative),
                        orbit_representative_source=representative.source, orbit_representative_target=representative.target,
                        orbit_representative_image=json.dumps(representative.image),
                        orbit_directed_multiplicity=len(orbit_edges), symmetry_operation_count=len(maps),
                        reverse_edge_present=e.reverse() in edges, mobile_ion='Li', vacancy_required=True,
                        source_DFT_paths=';'.join(p.edge_id for p in paths),
                        DFT_path_available=bool(paths), DFT_geometry_path_ID_verified=all(bool(integrity.set_index('edge_id').loc[p.edge_id, 'exact_source_hop_verified']) for p in paths) if paths else False,
                        DFT_coverage_definition='original source path exists in this parent symmetry orbit; not a configuration-resolved rate for this directed edge',
                        existing_forward_barrier_eV=';'.join(str(p.forward_discrete_barrier_eV) for p in paths),
                        existing_reverse_barrier_eV=';'.join(str(p.reverse_discrete_barrier_eV) for p in paths),
                        source_barrier_direction_convention='forward/reverse refer to each original source trajectory, not automatically this directed row',
                        directed_barrier_transfer_verified=False,accepted_edge_forward_barrier_eV=np.nan,
                        source_barrier_quality='review endpoint stability, CI convergence and protocol; not accepted rate' if paths else 'missing',
                        straight_line_host_clearance_A=clearance_cache[representative],
                        clearance_definition='201-point segment minimum to non-Li point atoms, exact MIC; not ionic-radius bottleneck',
                        occupancy_model='one Li vacancy in archived supercell; static parent symmetry does not prove defect-rate equivalence',
                        network_complete_for_target=False))
                if not paths:
                    missing.append(dict(material_id=mid, cutoff_A=cutoff, source_Li_index=representative.source,
                        target_Li_index=representative.target, periodic_a=representative.image[0],
                        periodic_b=representative.image[1], periodic_c=representative.image[2],
                        hop_length_A=broad[representative], orbit_directed_multiplicity=len(orbit_edges),
                        straight_line_host_clearance_A=clearance_cache[representative],
                        requested_action='endpoint configuration verification, then NEB if mechanism physically admissible',
                        priority='local candidate; cutoff and mechanism review required' if cutoff <= 4 else 'longer-range sensitivity; do not launch automatically',
                        symmetry_caveat='parent orbit equivalence must be rechecked for actual vacancy/SOC configuration'))
            filtered = {e for e in edges if clearance_cache[orbit_lookup[e]] >= .5}
            filtered_topology = graph_topology(len(mobile), filtered)
            summaries.append(dict(material_id=mid, cutoff_A=cutoff, parent_site_count=len(mobile),
                parent_spacegroup_number=analyzer.get_space_group_number(), directed_candidate_edges=len(edges),
                undirected_candidate_edges=len(edges)//2, symmetry_unique_candidate_orbits=len(orbits),
                DFT_source_paths=len(selected), DFT_covered_directed_edges=len(covered),
                DFT_covered_orbits=len({orbit_lookup[e] for e in covered}), missing_orbits=len(orbits)-len({orbit_lookup[e] for e in covered}),
                candidate_quotient_components=geometric['quotient_component_count'], candidate_max_dimension=geometric['max_component_dimension'],
                candidate_component_dimensions=json.dumps(geometric['component_dimensions']),
                covered_quotient_components=covered_topology['quotient_component_count'], covered_max_dimension=covered_topology['max_component_dimension'],
                covered_component_dimensions=json.dumps(covered_topology['component_dimensions']),
                geometric_clearance_filter_A=.5, filtered_candidate_dimension=filtered_topology['max_component_dimension'],
                candidate_topology_json=json.dumps(geometric, sort_keys=True),
                covered_topology_json=json.dumps(covered_topology, sort_keys=True),
                kinetic_network_complete=False, prefactor_available=False, valid_mobility_target=False))
        print('Constructed', mid, 'sites', len(mobile), 'parent operations', len(maps), flush=True)
    pd.DataFrame(mapping_rows).to_csv(R/'checkpoint18_pilot_atom_mapping.csv', index=False)
    pd.DataFrame(mapping_stats).to_csv(R/'checkpoint18_pilot_endpoint_mapping.csv', index=False)
    pd.DataFrame(graph_rows).to_csv(R/'checkpoint18_complete_network_registry.csv', index=False)
    pd.DataFrame(summaries).to_csv(R/'checkpoint18_network_summary.csv', index=False)
    pd.DataFrame(missing).drop_duplicates().to_csv(R/'checkpoint18_missing_path_manifest.csv', index=False)
    verify()
    print('Source hop IDs numerically verified:', integrity.exact_source_hop_verified.sum(), '/', len(integrity))
    print(pd.DataFrame(summaries).query('cutoff_A == 4.0')[['material_id', 'symmetry_unique_candidate_orbits', 'DFT_covered_orbits', 'candidate_max_dimension', 'covered_max_dimension']].to_string(index=False))


if __name__ == '__main__':
    main()
