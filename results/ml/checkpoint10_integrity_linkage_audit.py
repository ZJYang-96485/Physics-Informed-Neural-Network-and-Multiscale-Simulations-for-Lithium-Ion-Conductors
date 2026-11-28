#!/usr/bin/env python3
"""Checkpoint 10: periodic-distance integrity and UMA/DFT linkage audit.

This script does not train a model, alter source data, or merge barrier labels.
It validates all 35 locally selected UMA images and writes one five-row
crosswalk against the existing 284-record DFT barrier inventory.
"""
from __future__ import annotations

import importlib.util
import itertools
import json
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import ConvexHull, Voronoi

ROOT = Path(__file__).resolve().parents[2]
P9_PATH = ROOT / "results/ml/checkpoint9_structural_descriptor_extraction.py"
UMA_CSV = ROOT / "results/ml/physics_descriptor_pilot_v2.csv"
DFT_CSV = ROOT / "data/processed/cathode_migration_barrier_leads.csv"
OUT = ROOT / "results/ml/uma_dft_path_crosswalk.csv"
CORRECTED = ROOT / "results/ml/physics_descriptor_pilot_v2_minimum_image_corrected.csv"

spec = importlib.util.spec_from_file_location("checkpoint9", P9_PATH)
p9 = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(p9)


def robust_displacement(lattice: np.ndarray, a: np.ndarray, b: np.ndarray):
    """Exact closest periodic image by a finite, singular-value-bounded search.

    The rounded fractional vector supplies an upper bound r.  For any closer
    image, ||delta-n||_2 <= r/sigma_min(lattice), which bounds every integer
    component and makes the enumeration exhaustive rather than heuristic.
    """
    delta = np.asarray(b) - np.asarray(a)
    rounded = delta - np.round(delta)
    upper = float(np.linalg.norm(rounded @ lattice))
    sigma_min = float(np.linalg.svd(lattice, compute_uv=False).min())
    bound = upper / sigma_min + 1e-12
    ranges = [range(math.floor(x - bound), math.ceil(x + bound) + 1) for x in delta]
    best_vec = rounded @ lattice
    best_shift = np.round(delta).astype(int)
    best = float(np.linalg.norm(best_vec))
    for n in itertools.product(*ranges):
        vec = (delta - np.asarray(n, dtype=float)) @ lattice
        dist = float(np.linalg.norm(vec))
        if dist < best - 1e-13:
            best, best_vec, best_shift = dist, vec, np.asarray(n, dtype=int)
    return best, best_vec, best_shift


def robust_distance(lattice, a, b):
    return robust_displacement(lattice, a, b)[0]


def neighbor_distances(image, idx, distance_function):
    lattice, frac, labels = image
    return [(labels[j], distance_function(lattice, frac[idx], frac[j])) for j in range(len(labels)) if j != idx]


def shell_with_distance(image, idx, distance_function):
    ds = sorted(neighbor_distances(image, idx, distance_function), key=lambda x: x[1])
    near = [x for x in ds if x[1] <= 5.0]
    if not near:
        return [], np.nan
    cutoff = min(near[0][1] + 0.8, near[0][1] * 1.35)
    for i in range(len(near) - 1):
        if near[i + 1][1] - near[i][1] >= 0.15:
            cutoff = min(cutoff, (near[i + 1][1] + near[i][1]) / 2)
            break
    return [x for x in near if x[1] <= cutoff + 1e-9], cutoff


def contraction_with_distance(images, idx, peak, anion, distance_function):
    species = sorted(set(images[0][2]) - {images[0][2][idx]})
    def nearest(image, symbol):
        return min(d for s, d in neighbor_distances(image, idx, distance_function) if s == symbol)
    values = {s: (nearest(images[0], s) + nearest(images[-1], s)) / 2 - nearest(images[peak], s) for s in species}
    anion_values = [v for s, v in values.items() if s == anion]
    cation_values = [v for s, v in values.items() if s != anion]
    return max(values.values()), max(anion_values), max(cation_values), values


def periodic_voronoi_volume(image, idx, replication):
    lattice, frac, _ = image
    half = replication // 2
    points, target = [], None
    for shift in itertools.product(range(-half, half + 1), repeat=3):
        block = (frac + np.asarray(shift)) @ lattice
        if shift == (0, 0, 0):
            target = len(points) + idx
        points.extend(block)
    vor = Voronoi(np.asarray(points))
    region = vor.regions[vor.point_region[target]]
    if not region or -1 in region:
        return np.nan
    return float(ConvexHull(vor.vertices[region]).volume)


def parse_composition(formula):
    result = {}
    for element, amount in re.findall(r"([A-Z][a-z]?)([0-9]*\.?[0-9]*)", str(formula)):
        result[element] = result.get(element, 0.0) + float(amount or 1.0)
    return result


def normalized_key(composition, remove_mobile=False):
    data = dict(composition)
    if remove_mobile:
        data.pop("Li", None)
        data.pop("Na", None)
    total = sum(data.values())
    return tuple(sorted((element, round(value / total, 10)) for element, value in data.items())) if total else ()


def audit_geometry():
    original = pd.read_csv(UMA_CSV)
    summaries = []
    corrected_rows = []
    any_material_change = False
    for sid, pid in p9.SELECTED:
        images = [p9.poscar(p9.STRUCTURES / f"{sid}_{pid}_{i}_relax") for i in range(7)]
        base = original[(original.structure_id == sid) & (original.migration_path_id == pid)].iloc[0].copy()
        ion = base.mobile_ion_species
        candidate_mobile = [i for i, label in enumerate(images[0][2]) if label == ion]
        old_endpoint = [p9.distance(images[0][0], images[0][1][i], images[-1][1][i]) for i in candidate_mobile]
        new_endpoint = [robust_distance(images[0][0], images[0][1][i], images[-1][1][i]) for i in candidate_mobile]
        old_idx = candidate_mobile[int(np.argmax(old_endpoint))]
        new_idx = candidate_mobile[int(np.argmax(new_endpoint))]
        if old_idx != new_idx:
            raise RuntimeError(f"Migrating-ion identity changed for {sid}/{pid}: {old_idx} -> {new_idx}")
        idx = new_idx
        peak = int(base.highest_energy_image)
        anion = base.host_anion_species

        pair_diffs = []
        for image in images:
            lattice, frac, _ = image
            for i in range(len(frac)):
                for j in range(i + 1, len(frac)):
                    pair_diffs.append(abs(p9.distance(lattice, frac[i], frac[j]) - robust_distance(lattice, frac[i], frac[j])))

        old_shells = [p9.shell(image, idx)[0] for image in images]
        new_shells = [shell_with_distance(image, idx, robust_distance)[0] for image in images]
        old_cn = [len(x) for x in old_shells]
        new_cn = [len(x) for x in new_shells]
        old_anion = [min(d for species, d in p9.neighbor_distances(image, idx) if species == anion) for image in images]
        new_anion = [min(d for species, d in neighbor_distances(image, idx, robust_distance) if species == anion) for image in images]
        old_framework = [min(d for _, d in p9.neighbor_distances(image, idx)) for image in images]
        new_framework = [min(d for _, d in neighbor_distances(image, idx, robust_distance)) for image in images]
        old_contraction = contraction_with_distance(images, idx, peak, anion, p9.distance)
        new_contraction = contraction_with_distance(images, idx, peak, anion, robust_distance)
        contraction_difference = max(abs(old_contraction[i] - new_contraction[i]) for i in range(3))
        species_contraction_difference = max(abs(old_contraction[3][s] - new_contraction[3][s]) for s in old_contraction[3])
        old_voronoi = [p9.voronoi_volume(image, idx) for image in images]
        new_voronoi = [periodic_voronoi_volume(image, idx, 5) for image in images]

        descriptor_changed = (
            abs(old_endpoint[candidate_mobile.index(idx)] - new_endpoint[candidate_mobile.index(idx)]) > 1e-9
            or max(abs(np.asarray(old_anion) - np.asarray(new_anion))) > 1e-9
            or max(abs(np.asarray(old_framework) - np.asarray(new_framework))) > 1e-9
            or contraction_difference > 1e-9
            or species_contraction_difference > 1e-9
            or old_cn != new_cn
            or [[s for s, _ in shell] for shell in old_shells] != [[s for s, _ in shell] for shell in new_shells]
        )
        any_material_change = any_material_change or descriptor_changed
        summaries.append({
            "structure_id": sid,
            "migration_path_id": pid,
            "max_pair_distance_difference_A": max(pair_diffs),
            "old_hop_distance_A": old_endpoint[candidate_mobile.index(idx)],
            "robust_hop_distance_A": new_endpoint[candidate_mobile.index(idx)],
            "max_nearest_anion_difference_A": max(abs(np.asarray(old_anion) - np.asarray(new_anion))),
            "max_nearest_framework_difference_A": max(abs(np.asarray(old_framework) - np.asarray(new_framework))),
            "max_contraction_descriptor_difference_A": max(contraction_difference, species_contraction_difference),
            "endpoint_coordination_unchanged": old_cn[0] == new_cn[0] and old_cn[-1] == new_cn[-1],
            "highest_image_coordination_unchanged": old_cn[peak] == new_cn[peak],
            "coordination_species_environments_unchanged": [[s for s, _ in shell] for shell in old_shells] == [[s for s, _ in shell] for shell in new_shells],
            "max_voronoi_3x3x3_vs_5x5x5_difference_A3": float(np.nanmax(abs(np.asarray(old_voronoi) - np.asarray(new_voronoi)))),
            "distance_descriptors_changed": descriptor_changed,
        })
        base["pre_hop_distance_A"] = new_endpoint[candidate_mobile.index(idx)]
        base["pre_initial_coordination_number_radial_gap"] = new_cn[0]
        base["pre_final_coordination_number_radial_gap"] = new_cn[-1]
        base["pre_coordination_number_difference"] = new_cn[-1] - new_cn[0]
        base["low_fidelity_highest_image_coordination_number_radial_gap"] = new_cn[peak]
        base["low_fidelity_minimum_coordination_number_along_path"] = min(new_cn)
        base["low_fidelity_minimum_anion_distance_A"] = min(new_anion)
        base["low_fidelity_highest_image_minimum_anion_distance_A"] = new_anion[peak]
        base["low_fidelity_minimum_mobile_to_framework_distance_A"] = min(new_framework)
        base["low_fidelity_minimum_voronoi_volume_A3"] = min(new_voronoi)
        base["low_fidelity_highest_image_voronoi_volume_A3"] = new_voronoi[peak]
        base["low_fidelity_relaxed_image_distance_contraction_total_A"] = new_contraction[0]
        base["low_fidelity_relaxed_image_distance_contraction_anion_A"] = new_contraction[1]
        base["low_fidelity_relaxed_image_distance_contraction_cation_A"] = new_contraction[2]
        base["low_fidelity_relaxed_image_species_contractions_A"] = json.dumps({k: round(v, 6) for k, v in new_contraction[3].items()}, sort_keys=True)
        corrected_rows.append(base)

    if any_material_change:
        pd.DataFrame(corrected_rows).to_csv(CORRECTED, index=False)
    elif CORRECTED.exists():
        CORRECTED.unlink()
    return pd.DataFrame(summaries), any_material_change


def build_crosswalk():
    uma = pd.read_csv(UMA_CSV)
    dft = pd.read_csv(DFT_CSV)
    rows = []
    for _, u in uma.iterrows():
        ucomp = parse_composition(u.formula)
        exact, normalized, host = [], [], []
        same_ion = dft[dft.mobile_ion.eq(u.mobile_ion_species)]
        for _, d in same_ion.iterrows():
            dcomp = parse_composition(d.material_formula)
            if ucomp == dcomp:
                exact.append(d.source_record_id)
            if normalized_key(ucomp) == normalized_key(dcomp):
                normalized.append(d.source_record_id)
            if normalized_key(ucomp, True) == normalized_key(dcomp, True):
                host.append(d.source_record_id)
        if exact or normalized or host:
            match_class = "3. Composition-only match"
            evidence = "Formula/composition agreement only; no shared structure or path identifier"
        else:
            match_class = "4. No match"
            evidence = "No exact, normalized whole-composition, or normalized host-composition match with the same mobile ion"
        rows.append({
            "uma_structure_id_type": "ICSD",
            "uma_structure_id": int(u.structure_id),
            "uma_migration_path_id": int(u.migration_path_id),
            "uma_formula": u.formula,
            "uma_mobile_ion": u.mobile_ion_species,
            "uma_fidelity": u.trajectory_fidelity,
            "dft_inventory_records_compared": len(dft),
            "same_mobile_ion_dft_records": len(same_ion),
            "exact_formula_match_count": len(exact),
            "normalized_composition_match_count": len(normalized),
            "normalized_host_composition_match_count": len(host),
            "candidate_dft_source_record_ids": ";".join(sorted(set(exact + normalized + host))),
            "shared_structure_identifier": False,
            "crystal_structure_correspondence_verified": False,
            "migration_endpoint_correspondence_verified": False,
            "migration_path_correspondence_verified": False,
            "linkage_class": match_class,
            "linkage_evidence": evidence,
            "direct_dft_training_expansion": False,
            "barrier_label_policy": "UMA and DFT labels remain separate",
        })
    return pd.DataFrame(rows)


def main():
    geometry, corrected = audit_geometry()
    crosswalk = build_crosswalk()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    crosswalk.to_csv(OUT, index=False)
    print("Periodic-distance audit")
    print(geometry.to_string(index=False))
    print(f"corrected descriptor file created: {corrected}")
    print(f"wrote {OUT}: {crosswalk.shape[0]} rows x {crosswalk.shape[1]} columns")
    print(crosswalk[["uma_structure_id", "uma_migration_path_id", "linkage_class", "direct_dft_training_expansion"]].to_string(index=False))


if __name__ == "__main__":
    main()
