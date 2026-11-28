#!/usr/bin/env python3
"""Checkpoint 11: leakage-safe feature readiness for 71 cathode DFT paths.

No model is trained. Exact DFT endpoint/path structures are not present in the
repository, so local structural descriptors are registered as unavailable and
are never imputed from composition-matched MP records or unmatched UMA paths.
"""
from __future__ import annotations

import itertools
import math
import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "data/processed/cathode_migration_barrier_leads.csv"
MP_MATCH = ROOT / "data/processed/cathode_barrier_mp_framework_matches.csv"
OUT_DIR = ROOT / "results/ml"
PATH_OUTPUT = OUT_DIR / "dft_cathode_path_physics_descriptors.csv"
REGISTRY_OUTPUT = OUT_DIR / "dft_descriptor_provenance_registry.csv"
LEAKAGE_OUTPUT = OUT_DIR / "dft_feature_leakage_classification.csv"
GROUP_OUTPUT = OUT_DIR / "dft_group_feature_coverage.csv"

ANION_ELEMENTS = {"O", "F", "S", "Se", "Cl", "Br", "I", "N"}


@dataclass
class UnionFind:
    parent: dict[str, str] = field(default_factory=dict)

    def find(self, node: str) -> str:
        self.parent.setdefault(node, node)
        if self.parent[node] != node:
            self.parent[node] = self.find(self.parent[node])
        return self.parent[node]

    def union(self, left: str, right: str) -> None:
        a, b = self.find(left), self.find(right)
        if a != b:
            self.parent[b] = a


def add_connected_groups(data: pd.DataFrame) -> pd.DataFrame:
    """Reproduce the 11 Checkpoint 3/4 framework-paper components exactly."""
    uf, framework_nodes = UnionFind(), []
    for row in data.itertuples(index=False):
        if pd.isna(row.source_bibtex_key):
            raise ValueError("Provisional cathode row has a missing paper key")
        fnode = f"F:{row.mobile_ion}|{row.framework_key}"
        pnode = f"P:{row.source_bibtex_key}"
        uf.union(fnode, pnode)
        framework_nodes.append(fnode)
    result = data.copy()
    result["component_root"] = [uf.find(node) for node in framework_nodes]
    components = []
    for root, group in result.groupby("component_root"):
        frameworks = sorted((group.mobile_ion + " | " + group.framework_key).unique())
        components.append({"root": root, "n": len(group), "frameworks": "; ".join(frameworks)})
    component_table = pd.DataFrame(components).sort_values(["n", "frameworks"], ascending=[False, True])
    component_table["connected_group"] = [f"A-C{i:02d}" for i in range(1, len(component_table) + 1)]
    result["connected_group"] = result.component_root.map(component_table.set_index("root").connected_group)
    return result.drop(columns="component_root")


def parse_formula(formula: str) -> dict[str, float]:
    pieces = re.findall(r"([A-Z][a-z]?)([0-9]*\.?[0-9]*)", str(formula))
    if not pieces or "".join(element + amount for element, amount in pieces) != str(formula).replace(" ", ""):
        raise ValueError(f"Unsupported formula syntax: {formula}")
    result: dict[str, float] = {}
    for element, amount in pieces:
        result[element] = result.get(element, 0.0) + float(amount or 1.0)
    return result


def parse_framework_key(value: str) -> dict[str, float]:
    result = {}
    for item in str(value).split("|"):
        element, fraction = item.split(":")
        result[element] = float(fraction)
    if not math.isclose(sum(result.values()), 1.0, abs_tol=0.002):
        raise ValueError(f"Framework fractions do not sum to one: {value}")
    return result


def robust_minimum_image(lattice: np.ndarray, frac_a: np.ndarray, frac_b: np.ndarray):
    """Exact triclinic minimum image using a singular-value-bounded search."""
    delta = np.asarray(frac_b, dtype=float) - np.asarray(frac_a, dtype=float)
    rounded = delta - np.round(delta)
    upper = float(np.linalg.norm(rounded @ lattice))
    sigma_min = float(np.linalg.svd(lattice, compute_uv=False).min())
    bound = upper / sigma_min + 1e-12
    ranges = [range(math.floor(x - bound), math.ceil(x + bound) + 1) for x in delta]
    best_distance, best_vector = upper, rounded @ lattice
    for shift in itertools.product(*ranges):
        vector = (delta - np.asarray(shift, dtype=float)) @ lattice
        distance = float(np.linalg.norm(vector))
        if distance < best_distance - 1e-13:
            best_distance, best_vector = distance, vector
    return best_distance, best_vector


def radial_gap_coordination(lattice, fractional_coordinates, center_index, cutoff_A=5.0):
    """Dependency-light first-shell coordination using robust PBC distances."""
    center = fractional_coordinates[center_index]
    distances = sorted(
        robust_minimum_image(lattice, center, site)[0]
        for index, site in enumerate(fractional_coordinates)
        if index != center_index
    )
    near = [distance for distance in distances if distance <= cutoff_A]
    if not near:
        return 0, np.nan
    shell_cutoff = min(near[0] + 0.8, 1.35 * near[0])
    for left, right in zip(near, near[1:]):
        if right - left >= 0.15:
            shell_cutoff = min(shell_cutoff, (left + right) / 2)
            break
    return sum(distance <= shell_cutoff + 1e-9 for distance in near), shell_cutoff


def validate_geometry_kernel() -> dict[str, float]:
    """Validate the reusable kernel without claiming DFT-structure coverage."""
    lattice = np.array([[3.2, 0.0, 0.0], [2.2, 2.9, 0.0], [1.1, 0.8, 4.1]])
    rng = np.random.default_rng(404)
    maximum_error = 0.0
    for _ in range(256):
        a, b = rng.random(3), rng.random(3)
        robust, _ = robust_minimum_image(lattice, a, b)
        delta = b - a
        brute = min(
            np.linalg.norm((delta - np.asarray(shift)) @ lattice)
            for shift in itertools.product(range(-3, 4), repeat=3)
        )
        maximum_error = max(maximum_error, abs(robust - brute))
    coordinates = np.array([[0, 0, 0], [0.25, 0, 0], [0, 0.25, 0], [0, 0, 0.25]])
    cn, cutoff = radial_gap_coordination(np.eye(3) * 8.0, coordinates, 0)
    if maximum_error > 1e-12 or cn != 3:
        raise RuntimeError("Periodic geometry kernel self-test failed")
    return {"random_pair_tests": 256, "maximum_distance_error_A": maximum_error, "coordination_test_cn": cn, "coordination_test_cutoff_A": cutoff}


def structure_availability(data: pd.DataFrame) -> pd.DataFrame:
    """Audit record-level structure evidence without formula-based substitution."""
    mp = pd.read_csv(MP_MATCH) if MP_MATCH.exists() else pd.DataFrame()
    mp = mp[mp.source_record_id.isin(data.source_record_id)].copy() if not mp.empty else mp
    if not mp.empty and mp.source_record_id.duplicated().any():
        raise ValueError("MP candidate table unexpectedly has duplicate source_record_id values")
    lookup = mp.set_index("source_record_id") if not mp.empty else pd.DataFrame()
    rows = []
    for record_id in data.source_record_id:
        has_candidate = not lookup.empty and record_id in lookup.index
        match = lookup.loc[record_id] if has_candidate else None
        rows.append({
            "source_record_id": record_id,
            "exact_initial_structure_available": False,
            "exact_final_structure_available": False,
            "exact_neb_path_available": False,
            "migration_endpoints_identified": False,
            "exact_structure_or_path_identifier_available": False,
            "formula_only_mp_candidate_available": bool(has_candidate),
            "formula_only_mp_phase_match_verified": bool(match.phase_match_verified) if has_candidate else False,
            "formula_only_mp_match_basis": str(match.match_basis) if has_candidate else "no candidate row",
            "structure_availability_reason": "DFT inventory has no coordinates, endpoint indices, native path identifier, or record-linked structure files",
        })
    return pd.DataFrame(rows)


def build_path_table(data: pd.DataFrame, availability: pd.DataFrame):
    formulae = data.material_formula.map(parse_formula)
    frameworks = data.framework_key.map(parse_framework_key)
    elements = sorted({element for composition in frameworks for element in composition})
    if len(elements) != 14:
        raise ValueError(f"Expected 14 framework elements, found {len(elements)}")

    table = data[[
        "source_record_id", "mobile_ion", "material_formula", "system_name", "crystal_class",
        "framework_key", "source_bibtex_key", "source_title", "source_dataset_doi",
        "connected_group", "migration_barrier_eV",
    ]].copy()
    table["target_role"] = "DFT migration-barrier label; never an input feature"
    table = table.merge(availability, on="source_record_id", validate="one_to_one")
    if table.source_record_id.tolist() != data.source_record_id.tolist():
        raise RuntimeError("Availability merge changed path-row order")
    table["feat_mobile_ion_Na"] = data.mobile_ion.eq("Na").astype(int).to_numpy()
    table["feat_hop_length_A"] = data.hop_length_A.astype(float).to_numpy()
    table["feat_cell_volume_A3"] = data.cell_volume_A3.astype(float).to_numpy()
    table["feat_mobile_ion_count_in_cell"] = data.mobile_ion_count_in_cell.astype(int).to_numpy()
    table["feat_mobile_ion_density_1e22_cm3"] = (data.mobile_ion_number_density_cm3 / 1e22).to_numpy()
    table["feat_mobile_ion_atomic_fraction"] = data.mobile_ion_atomic_fraction.astype(float).to_numpy()
    total_atoms = formulae.map(lambda comp: sum(comp.values())).astype(float)
    mobile_counts = pd.Series([comp[ion] for comp, ion in zip(formulae, data.mobile_ion)], index=data.index)
    if not np.allclose(mobile_counts, data.mobile_ion_count_in_cell):
        raise ValueError("Parsed mobile-ion counts disagree with source values")
    host_atoms = total_atoms - mobile_counts
    table["feat_total_atom_count_in_cell"] = total_atoms.to_numpy()
    table["feat_host_atom_count_in_cell"] = host_atoms.to_numpy()
    table["feat_volume_per_atom_A3"] = (data.cell_volume_A3 / total_atoms).to_numpy()
    table["feat_volume_per_host_atom_A3"] = (data.cell_volume_A3 / host_atoms).to_numpy()
    table["feat_mobile_ion_mean_spacing_proxy_A"] = ((data.mobile_ion_number_density_cm3 ** (-1 / 3)) * 1e8).to_numpy()
    table["feat_cell_length_scale_A"] = np.cbrt(data.cell_volume_A3.to_numpy())
    table["feat_hop_to_cell_scale_ratio"] = table.feat_hop_length_A / table.feat_cell_length_scale_A
    for element in elements:
        table[f"feat_host_fraction_{element}"] = frameworks.map(lambda comp, e=element: comp.get(e, 0.0)).to_numpy()
    return table, elements


def registry_rows(path_table: pd.DataFrame, elements: list[str]):
    rows = []
    def add(name, units, method, source, category, eligible, recommended, limitation):
        valid = int(path_table[name].notna().sum()) if name in path_table else 0
        rows.append({
            "descriptor": name, "units": units, "calculation_method": method,
            "source_or_required_input": source, "availability_class": category,
            "valid_records_of_71": valid, "coverage_pct": 100 * valid / 71,
            "current_xgboost_eligible": eligible, "recommended_next_grouped_baseline": recommended,
            "provenance_or_limitation": limitation,
        })
    add("feat_mobile_ion_Na", "dimensionless", "1 for Na; 0 for Li", "mobile_ion", "pre-target tabular", True, True, "Identity, not a local structural descriptor")
    add("feat_hop_length_A", "angstrom", "source-provided path hop length", "hop_length_A", "pre-target path geometry", True, True, "Endpoint coordinates are absent, so independent recomputation is impossible")
    add("feat_cell_volume_A3", "angstrom^3", "source-provided cell volume", "cell_volume_A3", "pre-target bulk geometry", True, False, "Absolute supercell size; retain for provenance, not recommended")
    add("feat_mobile_ion_count_in_cell", "count", "source mobile-ion count", "mobile_ion_count_in_cell", "pre-target composition", True, False, "Supercell-size dependent")
    add("feat_mobile_ion_density_1e22_cm3", "1e22 cm^-3", "mobile-ion count divided by cell volume", "count and cell volume", "pre-target bulk geometry", True, True, "Occupied-ion density, not vacancy or mobile-carrier density")
    add("feat_mobile_ion_atomic_fraction", "fraction", "mobile-ion count divided by total atom count", "material_formula", "pre-target composition", True, False, "Redundant with composition and often correlated with density")
    add("feat_total_atom_count_in_cell", "count", "sum of parsed formula counts", "material_formula", "pre-target composition", True, False, "Supercell-size proxy")
    add("feat_host_atom_count_in_cell", "count", "total atoms minus Li/Na count", "material_formula", "pre-target composition", True, False, "Supercell-size proxy")
    add("feat_volume_per_atom_A3", "angstrom^3/atom", "cell volume divided by total atom count", "formula and cell volume", "pre-target bulk packing", True, True, "Bulk packing only; no local bottleneck information")
    add("feat_volume_per_host_atom_A3", "angstrom^3/host atom", "cell volume divided by non-mobile atom count", "formula and cell volume", "pre-target bulk packing", True, False, "Closely related to volume per atom")
    add("feat_mobile_ion_mean_spacing_proxy_A", "angstrom", "number density^(-1/3)", "mobile-ion density", "pre-target derived proxy", True, False, "Deterministic transform of density")
    add("feat_cell_length_scale_A", "angstrom", "cube root of cell volume", "cell volume", "pre-target derived proxy", True, False, "Deterministic supercell-size transform")
    add("feat_hop_to_cell_scale_ratio", "dimensionless", "hop length divided by cube root of cell volume", "hop length and cell volume", "pre-target derived proxy", True, False, "Inherits arbitrary supercell-size dependence")
    for element in elements:
        add(f"feat_host_fraction_{element}", "fraction", "normalized non-mobile elemental fraction", "framework_key", "pre-target composition", True, True, "Composition cannot distinguish polymorphs or local paths")
    unavailable = [
        ("initial_site_coordination_number", "count", "exact initial endpoint structure", "pre-target path geometry"),
        ("final_site_coordination_number", "count", "exact final endpoint structure", "pre-target path geometry"),
        ("coordination_change_final_minus_initial", "count", "both exact endpoint structures", "pre-target path geometry"),
        ("initial_mobile_to_anion_min_distance_A", "angstrom", "exact initial endpoint structure", "pre-target path geometry"),
        ("final_mobile_to_anion_min_distance_A", "angstrom", "exact final endpoint structure", "pre-target path geometry"),
        ("endpoint_anion_distance_asymmetry_A", "angstrom", "both exact endpoint structures", "pre-target path geometry"),
        ("endpoint_geometric_bottleneck_distance_A", "angstrom", "exact endpoints plus documented path construction", "pre-target path geometry"),
        ("endpoint_local_voronoi_volume_A3", "angstrom^3", "exact endpoint structure", "pre-target path geometry"),
    ]
    for name, units, required, category in unavailable:
        rows.append({
            "descriptor": name, "units": units,
            "calculation_method": "robust triclinic PBC distance / radial-gap coordination when structures become available",
            "source_or_required_input": required, "availability_class": category,
            "valid_records_of_71": 0, "coverage_pct": 0.0,
            "current_xgboost_eligible": False, "recommended_next_grouped_baseline": False,
            "provenance_or_limitation": "Unavailable: no exact record-linked DFT endpoints; formula-matched MP and UMA structures are prohibited substitutes",
        })
    return pd.DataFrame(rows)


def leakage_table(registry: pd.DataFrame):
    rows = []
    for row in registry.itertuples(index=False):
        rows.append({
            "descriptor": row.descriptor,
            "feature_block": "A. predictive pre-target",
            "availability_pct": row.coverage_pct,
            "use_as_predictor_now": bool(row.current_xgboost_eligible),
            "leakage_risk": "low if groups remain intact" if row.current_xgboost_eligible else "not available",
            "classification_reason": row.provenance_or_limitation,
        })
    rows.extend([
        {"descriptor":"independent_UMA_path_minimum_anion_distance_A","feature_block":"B. independent low-fidelity","availability_pct":0.0,"use_as_predictor_now":False,"leakage_risk":"unmatched fidelity/identity","classification_reason":"Would require a separately generated and exactly path-matched UMA trajectory; the five pilots do not match these DFT records"},
        {"descriptor":"independent_BVSE_path_barrier_eV","feature_block":"B. independent low-fidelity","availability_pct":0.0,"use_as_predictor_now":False,"leakage_risk":"requires exact path pairing and grouped generation","classification_reason":"May be usable only after independent candidate-time computation and exact path matching"},
        {"descriptor":"DFT_highest_energy_image_coordination","feature_block":"C. post-target mechanistic","availability_pct":0.0,"use_as_predictor_now":False,"leakage_risk":"prohibited target leakage","classification_reason":"Requires the same target DFT-NEB pathway"},
        {"descriptor":"DFT_transition_state_bottleneck_distance_A","feature_block":"C. post-target mechanistic","availability_pct":0.0,"use_as_predictor_now":False,"leakage_risk":"prohibited target leakage","classification_reason":"Requires the target transition-state image"},
        {"descriptor":"DFT_path_minimum_anion_distance_A","feature_block":"C. post-target mechanistic","availability_pct":0.0,"use_as_predictor_now":False,"leakage_risk":"prohibited target leakage","classification_reason":"Requires completed target DFT-NEB images"},
        {"descriptor":"migration_barrier_eV","feature_block":"target only","availability_pct":100.0,"use_as_predictor_now":False,"leakage_risk":"target","classification_reason":"Prediction label only"},
        {"descriptor":"source_record_id / source paper / connected_group","feature_block":"metadata and validation","availability_pct":100.0,"use_as_predictor_now":False,"leakage_risk":"identity leakage","classification_reason":"Retain for provenance and grouped splitting; never encode as model inputs"},
        {"descriptor":"largest_mobile_displacement_fractional / displacement_margin_fractional","feature_block":"excluded diagnostic","availability_pct":100.0,"use_as_predictor_now":False,"leakage_risk":"candidate-time provenance unresolved","classification_reason":"Checkpoint 3 exclusion retained until extraction meaning and deployment-time availability are verified"},
    ])
    return pd.DataFrame(rows)


def group_coverage(path_table: pd.DataFrame, feature_columns: list[str]):
    rows = []
    for group_id, group in path_table.groupby("connected_group", sort=True):
        for feature in feature_columns:
            values = pd.to_numeric(group[feature], errors="coerce")
            valid = values.dropna()
            rows.append({
                "connected_group": group_id, "feature": feature, "n_group_paths": len(group),
                "n_valid": len(valid), "coverage_pct": 100 * len(valid) / len(group),
                "mean": valid.mean() if len(valid) else np.nan,
                "std": valid.std(ddof=1) if len(valid) > 1 else np.nan,
                "minimum": valid.min() if len(valid) else np.nan,
                "median": valid.median() if len(valid) else np.nan,
                "maximum": valid.max() if len(valid) else np.nan,
                "n_unique": valid.nunique() if len(valid) else 0,
                "within_group_constant": bool(valid.nunique() <= 1) if len(valid) else False,
            })
    return pd.DataFrame(rows)


def main():
    kernel = validate_geometry_kernel()
    source = pd.read_csv(SOURCE)
    data = source[source.auxiliary_barrier_training_status.eq("provisional_cathode_role")].copy()
    if len(data) != 71 or data.source_record_id.nunique() != 71:
        raise ValueError("Expected 71 unique provisional cathode paths")
    data = add_connected_groups(data).reset_index(drop=True)
    if data.connected_group.nunique() != 11:
        raise ValueError("Expected 11 connected validation groups")
    availability = structure_availability(data)
    path_table, elements = build_path_table(data, availability)
    feature_columns = [column for column in path_table if column.startswith("feat_")]
    if path_table[feature_columns].isna().any().any():
        raise ValueError("Current tabular feature block unexpectedly contains missing values")
    registry = registry_rows(path_table, elements)
    leakage = leakage_table(registry)
    coverage = group_coverage(path_table, feature_columns)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path_table.to_csv(PATH_OUTPUT, index=False)
    registry.to_csv(REGISTRY_OUTPUT, index=False)
    leakage.to_csv(LEAKAGE_OUTPUT, index=False)
    coverage.to_csv(GROUP_OUTPUT, index=False)

    numeric = path_table[feature_columns].astype(float)
    correlations = numeric.corr(method="spearman")
    pairs = []
    for i, left in enumerate(feature_columns):
        for right in feature_columns[i + 1:]:
            rho = correlations.loc[left, right]
            if np.isfinite(rho) and abs(rho) >= 0.95:
                pairs.append((left, right, rho))
    constant_counts = coverage.groupby("feature").within_group_constant.sum().sort_values(ascending=False)
    print("geometry_kernel", kernel)
    print("paths/groups", len(path_table), path_table.connected_group.nunique())
    print("exact initial/final/path availability", availability[["exact_initial_structure_available","exact_final_structure_available","exact_neb_path_available"]].sum().to_dict())
    print("formula-only MP candidates", int(availability.formula_only_mp_candidate_available.sum()), "verified", int(availability.formula_only_mp_phase_match_verified.sum()))
    print("feature columns", len(feature_columns), "complete", not path_table[feature_columns].isna().any().any())
    print("high absolute Spearman pairs", len(pairs))
    for left, right, rho in sorted(pairs, key=lambda x: -abs(x[2]))[:20]:
        print(f"  {left} ~ {right}: rho={rho:.6f}")
    print("most group-constant features")
    print(constant_counts.head(15).to_string())
    for path in [PATH_OUTPUT, REGISTRY_OUTPUT, LEAKAGE_OUTPUT, GROUP_OUTPUT]:
        print("wrote", path.relative_to(ROOT), pd.read_csv(path).shape)


if __name__ == "__main__":
    main()
