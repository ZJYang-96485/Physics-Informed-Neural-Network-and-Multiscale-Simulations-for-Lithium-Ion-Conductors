#!/usr/bin/env python3
"""Checkpoint 14: source, structure, role, protocol, and feature readiness audit.

This script performs no model training. It links the frozen 71-path Checkpoint
12 table to the upstream migration-barrier JSON by JID, audits endpoint
structures and calculation metadata, reviews source-paper/material roles using
prespecified primary-source evidence, and writes seven audit CSVs plus a report.

Reproduction requires the upstream ``EM-COMPLETE-DATASET.json`` file. Pass its
path with ``--upstream-json``; the file used for this checkpoint is identified
by SHA-256 in every provenance-sensitive output.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "results/ml"
CANONICAL = RESULTS / "dft_cathode_modeling_dataset_v1.csv"
REGISTRY = RESULTS / "dft_cathode_feature_registry_v1.csv"
GROUPS = RESULTS / "dft_cathode_group_manifest_v1.csv"
OUTLIERS = RESULTS / "eda_outlier_sensitivity.csv"
PREDICTIONS = RESULTS / "checkpoint4_cross_validated_predictions.csv"

UPSTREAM_URL = "https://github.com/sai-mat-group/migration-barrier-dataset"
UPSTREAM_RAW_URL = (
    "https://raw.githubusercontent.com/sai-mat-group/"
    "migration-barrier-dataset/main/EM-COMPLETE-DATASET.json"
)
UPSTREAM_README_URL = f"{UPSTREAM_URL}/blob/main/README.md"
EXPECTED_UPSTREAM_SHA256 = "fe8347abbbdb6d941805f645b7d5651eb919ecd3649c12f44535b948a737d8cd"

STRUCTURE_OUT = RESULTS / "xgboost_source_structure_recovery_audit.csv"
PAPER_OUT = RESULTS / "xgboost_source_paper_review.csv"
ROLE_OUT = RESULTS / "xgboost_record_role_review.csv"
PROTOCOL_OUT = RESULTS / "xgboost_dft_protocol_audit.csv"
COLLISION_OUT = RESULTS / "xgboost_feature_collision_audit.csv"
FEATURE_OUT = RESULTS / "xgboost_feature_readiness.csv"
GROUP_OUT = RESULTS / "xgboost_group_coverage.csv"
REPORT_OUT = RESULTS / "Day12_XGBoost_Data_Readiness_Audit.md"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def structure_hash(structure: dict) -> str:
    payload = json.dumps(structure, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def bibtex_key(text: str) -> str:
    match = re.search(r"@\w+\s*\{\s*([^,]+)", text or "")
    return match.group(1).strip() if match else ""


def normalize_formula(text: str) -> str:
    return re.sub(r"\s+", "", str(text))


def robust_mic(delta_frac: np.ndarray, lattice: np.ndarray) -> tuple[float, np.ndarray]:
    """Exact local image search for a fractional displacement in a 3-D cell.

    The search is centered on the component-wise nearest image and checks the
    adjacent 27 translations. This is robust for the endpoint displacements in
    this dataset and does not assume an orthogonal cell.
    """
    center = -np.rint(delta_frac).astype(int)
    candidates = []
    for offset in itertools.product((-1, 0, 1), repeat=3):
        candidate = delta_frac + center + np.asarray(offset, dtype=int)
        candidates.append((float(np.linalg.norm(candidate @ lattice)), candidate))
    return min(candidates, key=lambda item: item[0])


PAPER_REVIEW = {
    "aksyonov2018understanding": {
        "doi": "10.1016/j.commatsci.2018.07.057",
        "chemistry": "Li/Na/K monovalent-ion cathode comparison",
        "paper_role": "cathode study",
        "record_role": "confirmed_cathode",
        "evidence": "Publisher abstract and methods describe Na/K migration relative to Li in AMn2O4, AMPO4, and AVPO4F cathodes.",
        "location": "publisher abstract; Computational methodology; migration-barrier results",
        "url": "https://doi.org/10.1016/j.commatsci.2018.07.057",
    },
    "alfaruqi2020density": {
        "doi": "10.1021/acsami.9b23367",
        "chemistry": "Li-ion",
        "paper_role": "cathode study",
        "record_role": "confirmed_cathode",
        "evidence": "Title and publisher record identify olivine/tavorite Li-ion cathode materials.",
        "location": "title and publisher article record",
        "url": "https://doi.org/10.1021/acsami.9b23367",
    },
    "canepa2017odyssey": {
        "doi": "10.1021/acs.chemrev.6b00614",
        "chemistry": "multivalent cathodes with Li reference pathways",
        "paper_role": "review of cathode materials",
        "record_role": "candidate_cathode",
        "evidence": "The review treats intercalation cathodes, but the seven selected Li paths require table-level verification against the cited primary calculations.",
        "location": "publisher abstract; chemistry-specific cathode sections",
        "url": "https://doi.org/10.1021/acs.chemrev.6b00614",
    },
    "essehli2020selective": {
        "doi": "10.1016/j.ensm.2019.07.040",
        "chemistry": "Na-ion",
        "paper_role": "positive-electrode/cathode study",
        "record_role": "confirmed_cathode",
        "evidence": "The original article identifies Na2-xFe3(PO4)3 as a positive electrode and reports selective Na diffusion channels.",
        "location": "title, abstract, and DFT diffusion section",
        "url": "https://doi.org/10.1016/j.ensm.2019.07.040",
    },
    "huang2014detailed": {
        "doi": "10.1038/srep04188",
        "chemistry": "Na-ion",
        "paper_role": "cathode study",
        "record_role": "confirmed_cathode",
        "evidence": "The open article identifies Na3FePO4CO3 as a Na-ion cathode and reports two Na migration paths.",
        "location": "abstract and first-principles migration discussion",
        "url": "https://doi.org/10.1038/srep04188",
    },
    "li2021search": {
        "doi": "10.1016/j.jechem.2020.06.003",
        "chemistry": "K-ion screening with Li-containing reference/precursor records",
        "paper_role": "K-ion cathode screening",
        "record_role": "candidate_cathode",
        "evidence": "The article screens K-ion cathodes; the three selected records move Li in Li-bearing structures, so their Li/Na-task role is secondary rather than the paper's primary chemistry.",
        "location": "abstract, calculation details, and screening workflow",
        "url": "https://doi.org/10.1016/j.jechem.2020.06.003",
    },
    "lin2017comparison": {
        "doi": "10.1039/C7TA04558A",
        "chemistry": "rechargeable Li/Na alkali-ion",
        "paper_role": "cathode study",
        "record_role": "confirmed_cathode",
        "evidence": "The original paper compares VOPO4 polymorphs as Li/Na multi-electron cathodes and attributes kinetic differences to the frameworks.",
        "location": "publisher abstract and supplementary migration analysis",
        "url": "https://doi.org/10.1039/C7TA04558A",
    },
    "ling2013phase": {
        "doi": "10.1021/cm401250c",
        "chemistry": "Li/Na/Mg",
        "paper_role": "cathode study",
        "record_role": "confirmed_cathode",
        "evidence": "The original paper evaluates post-spinel AMn2O4 phases and their cathode application, including NaMn2O4.",
        "location": "publisher abstract and mobility discussion",
        "url": "https://doi.org/10.1021/cm401250c",
    },
    "luong2021tavorite": {
        "doi": "10.1016/j.jallcom.2021.159963",
        "chemistry": "Li/Na",
        "paper_role": "cathode study",
        "record_role": "confirmed_cathode",
        "evidence": "The article investigates AVPO4F (A=Li,Na) high-voltage cathodes and their diffusion mechanisms.",
        "location": "publisher abstract and computational results",
        "url": "https://doi.org/10.1016/j.jallcom.2021.159963",
    },
    "mueller2011evaluation": {
        "doi": "10.1021/cm200753g",
        "chemistry": "Li-ion",
        "paper_role": "cathode study",
        "record_role": "confirmed_cathode",
        "evidence": "The original study evaluates tavorite Li cathodes and explicitly calculates Li diffusion activation energies.",
        "location": "publisher abstract and diffusion section",
        "url": "https://doi.org/10.1021/cm200753g",
    },
    "seo2011first": {
        "doi": "10.1103/PhysRevB.83.205127",
        "chemistry": "Li-ion",
        "paper_role": "cathode study",
        "record_role": "confirmed_cathode",
        "evidence": "The original article studies LiMBO3 cathodes and Li mobility along one-dimensional tunnels.",
        "location": "publisher abstract and Li-mobility analysis",
        "url": "https://doi.org/10.1103/PhysRevB.83.205127",
    },
    "torres2021enlisting": {
        "doi": "10.1021/acs.chemmater.0c04741",
        "chemistry": "Ca-ion",
        "paper_role": "Ca cathode screening",
        "record_role": "ambiguous",
        "evidence": "The paper's target chemistry is Ca migration. The two selected upstream records move Na in beta-NaVP2O7 structures; the paper/path table correspondence needs full-text or supplement verification before treating them as Li/Na cathode barriers.",
        "location": "publisher abstract, conclusions, and NEB supporting-information description",
        "url": "https://doi.org/10.1021/acs.chemmater.0c04741",
    },
    "wang2021experimental": {
        "doi": "10.1016/j.cej.2021.130680",
        "chemistry": "Na-ion",
        "paper_role": "cathode study",
        "record_role": "confirmed_cathode",
        "evidence": "The original article synthesizes Na4MnAl(PO4)3 as a Na-ion cathode and reports the Na(1)-Na(2)-Na(3) diffusion path.",
        "location": "publisher highlights, abstract, and diffusion discussion",
        "url": "https://doi.org/10.1016/j.cej.2021.130680",
    },
    "zheng2018na2mno3": {
        "doi": "10.1016/j.ssi.2018.02.039",
        "chemistry": "Na-ion",
        "paper_role": "cathode study",
        "record_role": "confirmed_cathode",
        "evidence": "The original study evaluates Na2MnO3 as a Na-ion cathode and reports Na migration dynamics and barriers.",
        "location": "publisher highlights and abstract",
        "url": "https://doi.org/10.1016/j.ssi.2018.02.039",
    },
}


PHYSICAL_INTERPRETATION = {
    "feat_mobile_ion_Na": "Binary mobile-ion identity (Na=1, Li=0).",
    "feat_hop_length_A": "Endpoint-to-endpoint mobile-ion displacement under periodic boundary conditions.",
    "feat_cell_volume_A3": "Absolute periodic simulation-cell volume; depends on supercell choice.",
    "feat_mobile_ion_count_in_cell": "Nominal occupied Li/Na site count in the supplied cell, not carrier concentration.",
    "feat_mobile_ion_density_1e22_cm3": "Nominal occupied Li/Na number density, not vacancy or mobile-carrier density.",
    "feat_mobile_ion_atomic_fraction": "Stoichiometric mobile-ion fraction among all atoms.",
    "feat_total_atom_count_in_cell": "Simulation-cell size descriptor, sensitive to supercell construction.",
    "feat_host_atom_count_in_cell": "Non-mobile-ion atom count in the simulation cell.",
    "feat_volume_per_atom_A3": "Bulk volume normalized by total atom count.",
    "feat_volume_per_host_atom_A3": "Bulk volume normalized by non-mobile-ion atom count.",
    "feat_mobile_ion_mean_spacing_proxy_A": "Density-derived mean-spacing proxy; algebraically linked to nominal ion density.",
    "feat_cell_length_scale_A": "Cube root of cell volume; algebraically linked to cell volume.",
    "feat_hop_to_cell_scale_ratio": "Hop length normalized by cell-volume cube root; requires an enumerated path.",
}


def structure_row(record: pd.Series, upstream: dict, upstream_hash: str) -> dict:
    jid = int(str(record.source_record_id).split(":")[-1])
    row = upstream.get(jid)
    base = {
        "canonical_path_id": record.canonical_path_id,
        "source_record_id": record.source_record_id,
        "upstream_jid": jid,
        "upstream_json_url": UPSTREAM_RAW_URL,
        "upstream_json_sha256": upstream_hash,
        "jid_match": row is not None,
    }
    if row is None:
        return {**base, "recovery_status": "unmatched_jid"}

    ini, fin = row.get("structure_ini"), row.get("structure_fin")
    parseable = all(isinstance(item, dict) for item in (ini, fin))
    required = {"lattice_mat", "coords", "elements", "cartesian"}
    parseable = parseable and required.issubset(ini) and required.issubset(fin)
    formula_match = normalize_formula(row.get("formula", "")) == normalize_formula(record.material_formula)
    system_match = str(row.get("sys_name", "")) == str(record.system_name)
    target_match = math.isclose(float(row.get("target", np.nan)), float(record.migration_barrier_eV), abs_tol=1e-10)
    crystal_match = str(row.get("crystal_class", "")) == str(record.crystal_class)
    bib_match = bibtex_key(str(row.get("bibtex", ""))) == str(record.source_bibtex_key)

    output = {
        **base,
        "formula_local": record.material_formula,
        "formula_upstream": normalize_formula(row.get("formula", "")),
        "formula_match": formula_match,
        "system_name_local": record.system_name,
        "system_name_upstream": row.get("sys_name", ""),
        "system_name_match": system_match,
        "target_local_eV": record.migration_barrier_eV,
        "target_upstream_eV": row.get("target", np.nan),
        "target_match": target_match,
        "crystal_class_local": record.crystal_class,
        "crystal_class_upstream": row.get("crystal_class", ""),
        "crystal_class_match": crystal_match,
        "bibtex_key_local": record.source_bibtex_key,
        "bibtex_key_upstream": bibtex_key(str(row.get("bibtex", ""))),
        "bibtex_match": bib_match,
        "initial_structure_populated": isinstance(ini, dict) and bool(ini),
        "final_structure_populated": isinstance(fin, dict) and bool(fin),
        "endpoint_structures_parseable": parseable,
        "exact_neb_images_available": False,
        "transition_state_available": False,
    }
    if not parseable:
        return {**output, "recovery_status": "unparseable_endpoint_structure"}

    lattice_i = np.asarray(ini["lattice_mat"], dtype=float)
    lattice_f = np.asarray(fin["lattice_mat"], dtype=float)
    coords_i = np.asarray(ini["coords"], dtype=float)
    coords_f = np.asarray(fin["coords"], dtype=float)
    elements_i = np.asarray(ini["elements"], dtype=str)
    elements_f = np.asarray(fin["elements"], dtype=str)
    same_count = len(coords_i) == len(coords_f) == len(elements_i) == len(elements_f)
    same_order = bool(same_count and np.array_equal(elements_i, elements_f))
    same_lattice = bool(lattice_i.shape == (3, 3) and lattice_f.shape == (3, 3) and np.allclose(lattice_i, lattice_f, atol=1e-10))
    fractional = ini.get("cartesian") is False and fin.get("cartesian") is False

    distances = np.full(len(coords_i), np.nan)
    component_rounded_distances = np.full(len(coords_i), np.nan)
    image_deltas = np.full_like(coords_i, np.nan)
    # The source occasionally stores separately relaxed endpoint lattices. The
    # canonical hop was derived from the fractional endpoint displacement in
    # the initial periodic cell, so reproduce that definition while retaining
    # lattice equality as a separate audit field.
    if same_count and fractional:
        for index, delta in enumerate(coords_f - coords_i):
            distances[index], image_deltas[index] = robust_mic(delta, lattice_i)
            component_delta = delta - np.round(delta)
            component_rounded_distances[index] = float(np.linalg.norm(component_delta @ lattice_i))
    mobile_indices = np.flatnonzero(elements_i == str(record.mobile_ion))
    mover_index = int(mobile_indices[np.nanargmax(distances[mobile_indices])]) if len(mobile_indices) else -1
    mobile_distance = float(distances[mover_index]) if mover_index >= 0 else np.nan
    component_mobile_distance = float(np.nanmax(component_rounded_distances[mobile_indices])) if len(mobile_indices) else np.nan
    sorted_mobile_distances = np.sort(distances[mobile_indices]) if len(mobile_indices) else np.array([])
    second_mobile_distance = float(sorted_mobile_distances[-2]) if len(sorted_mobile_distances) > 1 else 0.0
    mover_margin = mobile_distance - second_mobile_distance
    nonmobile = distances[elements_i != str(record.mobile_ion)]
    nonmobile_max = float(np.nanmax(nonmobile)) if len(nonmobile) else 0.0
    moved_mobile_count = int(np.sum(distances[mobile_indices] > 1e-6)) if len(mobile_indices) else 0
    hop_match = math.isclose(mobile_distance, float(record.feat_hop_length_A), rel_tol=1e-7, abs_tol=1e-7)
    component_hop_match = math.isclose(component_mobile_distance, float(record.feat_hop_length_A), rel_tol=1e-7, abs_tol=1e-7)
    all_identity = formula_match and system_match and target_match and crystal_match and bib_match

    output.update({
        "initial_structure_sha256": structure_hash(ini),
        "final_structure_sha256": structure_hash(fin),
        "initial_atom_count": len(coords_i),
        "final_atom_count": len(coords_f),
        "atom_counts_match": same_count,
        "species_order_match": same_order,
        "lattice_match_between_endpoints": same_lattice,
        "lattice_determinant_A3": abs(float(np.linalg.det(lattice_i))),
        "fractional_coordinates": fractional,
        "periodic_lattice_present": lattice_i.shape == (3, 3) and abs(np.linalg.det(lattice_i)) > 0,
        "pbc_flags_explicitly_encoded": False,
        "pbc_interpretation": "periodic fractional structure implied by lattice; explicit axis flags absent",
        "mobile_ion": record.mobile_ion,
        "mobile_ion_site_count": len(mobile_indices),
        "moved_mobile_site_count_gt_1e-6_A": moved_mobile_count,
        "mobile_ion_mover_index_zero_based": mover_index,
        "verified_mobile_displacement_A": mobile_distance,
        "second_largest_mobile_displacement_A": second_mobile_distance,
        "mobile_mover_distance_margin_A": mover_margin,
        "mobile_ion_path_identifiable": mover_index >= 0 and mover_margin > 1e-5,
        "component_rounded_mobile_displacement_A": component_mobile_distance,
        "local_hop_length_A": record.feat_hop_length_A,
        "robust_mic_hop_length_match": hop_match,
        "component_rounding_hop_length_match": component_hop_match,
        "robust_minus_canonical_hop_A": mobile_distance - float(record.feat_hop_length_A),
        "largest_nonmobile_displacement_A": nonmobile_max,
        "single_mobile_ion_move": moved_mobile_count == 1 and nonmobile_max <= 1e-6,
        "endpoint_identity_checks_all_pass": all_identity,
        "recovery_status": "exact_upstream_endpoints_recovered" if all_identity and parseable else "endpoint_identity_mismatch",
        "endpoint_target_relationship": "upstream JID binds these exact endpoints to the reported target; no intermediate/saddle images are supplied",
        "predictive_geometry_scope": "supports endpoint hop and initial/final local environments; not transition-state or path bottleneck geometry",
    })
    return output


def build_structure_audit(data: pd.DataFrame, upstream: dict, upstream_hash: str) -> pd.DataFrame:
    return pd.DataFrame([structure_row(row, upstream, upstream_hash) for _, row in data.iterrows()])


def build_paper_and_role_review(data: pd.DataFrame, upstream: dict, structure: pd.DataFrame, upstream_hash: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    paper_rows = []
    for key, subset in data.groupby("source_bibtex_key", sort=True):
        review = PAPER_REVIEW[key]
        jid = int(subset.iloc[0].source_record_id.split(":")[-1])
        bib = upstream[jid].get("bibtex", "")
        paper_rows.append({
            "source_bibtex_key": key,
            "record_count": len(subset),
            "source_title": subset.iloc[0].source_title,
            "source_doi": review["doi"],
            "source_url": review["url"],
            "upstream_bibtex": " ".join(str(bib).split()),
            "battery_chemistry": review["chemistry"],
            "paper_material_role": review["paper_role"],
            "paper_level_classification": review["record_role"],
            "material_role_evidence": review["evidence"],
            "evidence_location": review["location"],
            "review_status": "primary publisher/DOI metadata reviewed; row-level endpoint audit completed",
            "upstream_json_sha256": upstream_hash,
        })
    papers = pd.DataFrame(paper_rows)

    structure_index = structure.set_index("source_record_id")
    role_rows = []
    for _, row in data.iterrows():
        review = PAPER_REVIEW[row.source_bibtex_key]
        endpoint = structure_index.loc[row.source_record_id]
        role_rows.append({
            "canonical_path_id": row.canonical_path_id,
            "source_record_id": row.source_record_id,
            "upstream_jid": int(row.source_record_id.split(":")[-1]),
            "material_formula": row.material_formula,
            "system_name": row.system_name,
            "mobile_ion": row.mobile_ion,
            "source_bibtex_key": row.source_bibtex_key,
            "source_title": row.source_title,
            "source_doi": review["doi"],
            "record_role_classification": review["record_role"],
            "mobile_ion_verified": bool(endpoint["mobile_ion_path_identifiable"] and endpoint["component_rounding_hop_length_match"]),
            "mobile_ion_evidence": "upstream endpoints identify the recorded Li/Na mover and reproduce the frozen hop under its component-rounding convention; robust MIC differences are audited separately",
            "material_role_evidence": review["evidence"],
            "evidence_location": review["location"],
            "review_status": "verified" if review["record_role"] == "confirmed_cathode" else "requires path/table-level paper verification",
            "reason_for_classification": review["evidence"],
            "recommended_use": "primary cathode-path population" if review["record_role"] == "confirmed_cathode" else "retain with role flag; exclude from cathode-specific claim sensitivity set",
            "upstream_json_sha256": upstream_hash,
        })
    return papers, pd.DataFrame(role_rows)


def build_protocol_audit(data: pd.DataFrame, upstream: dict, papers: pd.DataFrame, upstream_hash: str) -> pd.DataFrame:
    doi_map = papers.set_index("source_bibtex_key")["source_doi"].to_dict()
    rows = []
    for _, record in data.iterrows():
        jid = int(record.source_record_id.split(":")[-1])
        row = upstream[jid]
        metadata = row.get("calc_metadata")
        rows.append({
            "canonical_path_id": record.canonical_path_id,
            "source_record_id": record.source_record_id,
            "upstream_jid": jid,
            "connected_group": record.connected_group,
            "source_bibtex_key": record.source_bibtex_key,
            "source_doi": doi_map[record.source_bibtex_key],
            "XC": row.get("XC", ""),
            "calc_metadata_field_present": "calc_metadata" in row,
            "calc_metadata_value": json.dumps(metadata, sort_keys=True) if metadata is not None else "",
            "hubbard_U": "not reported in upstream JSON",
            "software_version": "not reported in upstream JSON",
            "pseudopotential": "not reported in upstream JSON",
            "energy_cutoff": "not reported in upstream JSON",
            "kpoint_density": "not reported in upstream JSON",
            "relaxation_convergence": "not reported in upstream JSON",
            "neb_convergence": "not reported in upstream JSON",
            "neb_image_count": "not reported in upstream JSON",
            "magnetic_configuration": "not reported in upstream JSON",
            "supercell_information": "endpoint cell recoverable; construction not reported in metadata",
            "barrier_definition": "target is reported Em; forward/reverse/KRA convention not encoded",
            "protocol_comparability_status": "insufficient_metadata",
            "comparability_reason": "XC is available, but the README-documented calc_metadata field is absent from every current JSON entry",
            "upstream_json_field_count": len(row),
            "upstream_json_sha256": upstream_hash,
        })
    return pd.DataFrame(rows)


def collision_feature_sets(data: pd.DataFrame, registry: pd.DataFrame) -> dict[str, list[str]]:
    canonical = [c for c in data.columns if c.startswith("feat_")]
    cp4 = registry.loc[registry.original_cp4_baseline_feature.astype(bool), "descriptor"].tolist()
    cp11 = registry.loc[registry.checkpoint11_recommended_18.astype(bool), "descriptor"].tolist()
    return {"CP4_17": cp4, "CP11_18": cp11, "CP12_27": canonical}


def build_collision_audit(data: pd.DataFrame, registry: pd.DataFrame, structure: pd.DataFrame) -> pd.DataFrame:
    structures = structure.set_index("source_record_id")
    rows = []
    for set_name, features in collision_feature_sets(data, registry).items():
        for _, duplicate_block in data.groupby(features, dropna=False, sort=False):
            if len(duplicate_block) < 2:
                continue
            for (_, left), (_, right) in itertools.combinations(duplicate_block.iterrows(), 2):
                a = structures.loc[left.source_record_id]
                b = structures.loc[right.source_record_id]
                same_ini = a.initial_structure_sha256 == b.initial_structure_sha256
                same_fin = a.final_structure_sha256 == b.final_structure_sha256
                if same_ini and same_fin:
                    conclusion = "exact endpoint duplicate candidate"
                elif left.material_formula == right.material_formula and math.isclose(float(a.verified_mobile_displacement_A), float(b.verified_mobile_displacement_A), abs_tol=1e-8):
                    conclusion = "distinct endpoint/path records not distinguished by this feature set"
                else:
                    conclusion = "feature collision across distinct compositions or structures"
                rows.append({
                    "feature_set": set_name,
                    "feature_count": len(features),
                    "record_1": left.source_record_id,
                    "record_2": right.source_record_id,
                    "formula_1": left.material_formula,
                    "formula_2": right.material_formula,
                    "system_name_1": left.system_name,
                    "system_name_2": right.system_name,
                    "connected_group_1": left.connected_group,
                    "connected_group_2": right.connected_group,
                    "target_1_eV": left.migration_barrier_eV,
                    "target_2_eV": right.migration_barrier_eV,
                    "absolute_target_difference_eV": abs(left.migration_barrier_eV - right.migration_barrier_eV),
                    "initial_structure_hash_equal": same_ini,
                    "final_structure_hash_equal": same_fin,
                    "mover_index_1": a.mobile_ion_mover_index_zero_based,
                    "mover_index_2": b.mobile_ion_mover_index_zero_based,
                    "verified_hop_1_A": a.verified_mobile_displacement_A,
                    "verified_hop_2_A": b.verified_mobile_displacement_A,
                    "source_metadata_equal": left.source_bibtex_key == right.source_bibtex_key,
                    "system_names_equal": left.system_name == right.system_name,
                    "classification": conclusion,
                    "action": "retain both; current descriptors are insufficient to distinguish path-local environments",
                })
    return pd.DataFrame(rows).sort_values(["feature_set", "record_1", "record_2"]).reset_index(drop=True)


def availability_for_tasks(feature: str) -> tuple[bool, bool, str]:
    composition_features = feature.startswith("feat_host_fraction_") or feature in {
        "feat_mobile_ion_Na", "feat_mobile_ion_atomic_fraction"
    }
    path_required = feature in {"feat_hop_length_A", "feat_hop_to_cell_scale_ratio"}
    if path_required:
        return True, False, "Task A requires enumerated endpoints; unavailable for composition-only Task B."
    if composition_features:
        return True, True, "Available from mobile-ion identity and stoichiometric composition."
    return True, False, "Requires a specific periodic structure/cell; not available from composition alone."


def build_feature_readiness(data: pd.DataFrame, registry: pd.DataFrame) -> pd.DataFrame:
    features = [c for c in data.columns if c.startswith("feat_")]
    reg = registry.set_index("descriptor")
    corr = data[features].corr(method="spearman")
    rows = []
    for feature in features:
        values = pd.to_numeric(data[feature], errors="coerce")
        group_unique = data.assign(_value=values).groupby("connected_group")["_value"].nunique(dropna=True)
        task_a, task_b, note = availability_for_tasks(feature)
        other = corr[feature].drop(index=feature)
        strongest = other.abs().idxmax()
        interpretation = PHYSICAL_INTERPRETATION.get(
            feature,
            f"Normalized host fraction of {feature.replace('feat_host_fraction_', '')}; composition fractions are closed and sparse.",
        )
        rows.append({
            "descriptor": feature,
            "feature_population": ";".join([
                "CP4_17" if bool(reg.loc[feature, "original_cp4_baseline_feature"]) else "",
                "CP11_18" if bool(reg.loc[feature, "checkpoint11_recommended_18"]) else "",
                "CP12_27",
            ]).strip(";"),
            "coverage_pct": round(values.notna().mean() * 100, 3),
            "valid_count": int(values.notna().sum()),
            "unique_value_count": int(values.nunique(dropna=True)),
            "zero_fraction": round(float((values == 0).mean()), 6),
            "groups_with_within_group_variation": int((group_unique > 1).sum()),
            "groups_total": int(data.connected_group.nunique()),
            "li_mean": float(values[data.mobile_ion == "Li"].mean()),
            "na_mean": float(values[data.mobile_ion == "Na"].mean()),
            "strongest_absolute_spearman_other_feature": strongest,
            "strongest_absolute_spearman_rho": float(other.loc[strongest]),
            "physical_interpretation": interpretation,
            "prospective_availability_task_A_known_path": task_a,
            "prospective_availability_task_B_composition_only": task_b,
            "inference_availability_note": note,
            "provenance": reg.loc[feature, "source_or_required_input"],
            "calculation_method": reg.loc[feature, "calculation_method"],
            "potential_leakage": reg.loc[feature, "leakage_risk"],
            "recommended_for_task_A": feature in reg.index and bool(reg.loc[feature, "checkpoint11_recommended_18"]),
            "recommended_for_task_B": task_b and feature != "feat_hop_length_A",
            "readiness_comment": (
                "Frozen values use component-wise fractional rounding; robust triclinic MIC differs for JIDs 151 and 338. Use corrected values only in a prespecified sensitivity analysis."
                if feature == "feat_hop_length_A" else
                "Tree models tolerate correlated predictors, but importance must be interpreted by physical feature block."
                if abs(other.loc[strongest]) > 0.9 else
                "Retain or remove only through prespecified grouped sensitivity analysis."
            ),
        })
    return pd.DataFrame(rows)


def build_group_coverage(data: pd.DataFrame, roles: pd.DataFrame, protocol: pd.DataFrame) -> pd.DataFrame:
    merged = data.merge(roles[["source_record_id", "record_role_classification"]], on="source_record_id")
    merged = merged.merge(protocol[["source_record_id", "XC"]], on="source_record_id")
    predictions = pd.read_csv(PREDICTIONS)
    rows = []
    for group, subset in merged.groupby("connected_group", sort=True):
        pred = predictions[predictions.connected_group == group]
        role_counts = subset.record_role_classification.value_counts()
        rows.append({
            "connected_group": group,
            "path_count": len(subset),
            "dataset_fraction_pct": round(100 * len(subset) / len(data), 3),
            "small_group_n_lt_4": len(subset) < 4,
            "mobile_ions": ";".join(sorted(subset.mobile_ion.unique())),
            "li_path_count": int((subset.mobile_ion == "Li").sum()),
            "na_path_count": int((subset.mobile_ion == "Na").sum()),
            "framework_count": subset.framework_key.nunique(),
            "paper_count": subset.source_bibtex_key.nunique(),
            "source_papers": ";".join(sorted(subset.source_bibtex_key.unique())),
            "cp4_threefold_fold": int(subset.cp4_threefold_fold.iloc[0]),
            "confirmed_cathode_count": int(role_counts.get("confirmed_cathode", 0)),
            "candidate_cathode_count": int(role_counts.get("candidate_cathode", 0)),
            "ambiguous_count": int(role_counts.get("ambiguous", 0)),
            "xc_values": ";".join(sorted(subset.XC.fillna("missing").unique())),
            "target_mean_eV": float(subset.migration_barrier_eV.mean()),
            "target_median_eV": float(subset.migration_barrier_eV.median()),
            "target_min_eV": float(subset.migration_barrier_eV.min()),
            "target_max_eV": float(subset.migration_barrier_eV.max()),
            "cp4_xgb_mae_3fold_eV": float(pred.xgb_residual_3fold_eV.abs().mean()),
            "cp4_dummy_mae_3fold_eV": float(pred.dummy_residual_3fold_eV.abs().mean()),
            "cp4_xgb_mae_logo_eV": float(pred.xgb_residual_logo_eV.abs().mean()),
            "cp4_dummy_mae_logo_eV": float(pred.dummy_residual_logo_eV.abs().mean()),
            "validation_note": "Original framework/paper connected group retained; never split across train/test.",
        })
    return pd.DataFrame(rows).sort_values("path_count", ascending=False).reset_index(drop=True)


def write_report(data, structure, papers, roles, protocol, collisions, features, groups, upstream_hash):
    role_counts = roles.record_role_classification.value_counts().to_dict()
    xc_counts = protocol.XC.value_counts().to_dict()
    flagged = pd.read_csv(OUTLIERS)
    flagged = flagged[(flagged.analysis_level == "record") & (flagged.target_iqr_outlier.astype(str).str.lower() == "true")]
    collision_counts = collisions.groupby("feature_set").size().to_dict()
    lines = [
        "# Checkpoint 14 - XGBoost Data Readiness Audit",
        "",
        "## Executive decision",
        "",
        "**Overall: CONDITIONAL for an exploratory known-path migration-barrier baseline; NO-GO for a new cathode-specific or composition-screening claim.** The numerical table and grouped validation are usable, and exact upstream endpoint structures are now recovered for all 71 JIDs. However, two Ca-paper/Na-path records remain role-ambiguous, ten review/K-screening records are only candidate cathode examples, detailed DFT protocol metadata are absent, and the existing model did not generalize beyond the grouped median baseline.",
        "",
        "No model was trained or tuned in this checkpoint. The target remains a literature DFT migration barrier, not ionic conductivity.",
        "",
        "## 1. Provenance and endpoint recovery",
        "",
        f"The authoritative upstream JSON was matched by JID for **{int(structure.jid_match.sum())}/71** records. Formula, system name, target, crystal class, and BibTeX key all match for **{int(structure.endpoint_identity_checks_all_pass.sum())}/71** records. Both endpoint structures are populated and parseable for **{int(structure.endpoint_structures_parseable.sum())}/71** records. The frozen hop is reproduced for **{int(structure.component_rounding_hop_length_match.sum())}/71** records under its original component-rounding convention, while a robust triclinic minimum-image search agrees for **{int(structure.robust_mic_hop_length_match.sum())}/71**; JIDs 151 and 338 require corrected-hop sensitivity analysis.",
        "",
        "This corrects the earlier local-only conclusion of zero exact endpoints. The recovered objects include lattice matrices, fractional coordinates, ordered species, and an identifiable Li/Na mover; 11 endpoint pairs also contain relaxation/lattice changes that are recorded explicitly. They do **not** include intermediate NEB images or a transition-state structure; therefore transition-state coordination and bottleneck descriptors remain unavailable.",
        "",
        f"Upstream file: `{UPSTREAM_RAW_URL}`  ",
        f"SHA-256: `{upstream_hash}`  ",
        f"Upstream README: `{UPSTREAM_README_URL}`",
        "",
        "## 2. Source-paper and cathode-role audit",
        "",
        f"The 14 papers resolve to {role_counts.get('confirmed_cathode', 0)} confirmed-cathode paths, {role_counts.get('candidate_cathode', 0)} candidate-cathode paths, and {role_counts.get('ambiguous', 0)} ambiguous paths. All 71 upstream endpoint pairs move the recorded Li or Na species and reproduce the canonical hop length, but endpoint identity alone does not prove that every record supports a Li/Na cathode-specific claim.",
        "",
        "The seven Canepa-review paths and three Li-bearing records from the K-ion screening paper are retained as candidate cathode records, not silently promoted to confirmed examples. JIDs 110 and 488 come from a Ca-cathode paper yet move Na in beta-NaVP2O7 endpoints; they remain ambiguous until the exact table/supplement path assignment is verified. A sensitivity population restricted to the 59 confirmed records should be prespecified before any cathode-specific follow-up model.",
        "",
        "## 3. DFT protocol comparability",
        "",
        f"The upstream `XC` field is populated ({xc_counts}), but `calc_metadata` is absent from all 619 current JSON entries despite being documented in the README. Consequently Hubbard U values, software/version, pseudopotentials, cutoffs, k-point density, relaxation/NEB convergence, image counts, magnetism, supercell construction, and the precise barrier convention cannot be audited consistently.",
        "",
        "The labels should therefore be treated as heterogeneous literature DFT barriers. Source-paper/connected-group effects may encode protocol as well as chemistry; no cross-paper correction is justified from the available metadata.",
        "",
        "## 4. Duplicate and feature-collision audit",
        "",
        f"Exact feature-vector pair counts are {collision_counts}. Devi2025:110 and Devi2025:488 have identical canonical descriptors and the same 4.265967 Å hop length, but their initial and final structure hashes differ, their system names differ, and their targets are 0.25 and 0.17 eV. They are therefore distinct endpoint/path records that the current bulk/composition feature representation cannot distinguish—not evidence-based duplicates. Both are retained.",
        "",
        "Feature collisions demonstrate missing path-local environment information. They do not justify averaging targets or deleting observations.",
        "",
        "## 5. Feature readiness",
        "",
        f"All 27 canonical descriptors have complete coverage. The matrix rank/condition-number observation from Checkpoint 13 is not an automatic problem for XGBoost, but exact/near-exact constructions split importance: density versus spacing proxy, volume versus cell-length scale, and volume/count-derived ratios should be interpreted as physical blocks. Sparse elemental fractions also obey compositional closure.",
        "",
        "For **Task A (known enumerated path)**, the CP11 18-feature set is a defensible prespecified baseline: ion identity, endpoint hop, nominal occupied-ion density, 14 host fractions, and volume per atom. For **Task B (composition-only screening)**, hop length, cell geometry, density, and all endpoint-derived quantities are unavailable; only ion identity, host fractions, and stoichiometric ion fraction are genuinely composition-time features. The current path-level model must not be described as arbitrary composition screening.",
        "",
        "Nominal occupied-ion density is not a vacancy concentration, mobile-carrier density, diffusivity, or ionic conductivity.",
        "",
        "## 6. Validation readiness",
        "",
        "The original 11 framework/paper connected groups and three-fold assignments are preserved. A-C01 contains 32/71 paths; six groups contain fewer than four paths. Any next experiment must retain grouped three-fold comparison and LOGO sensitivity, report path-weighted and group-level errors, and avoid tuning on the same small grouped results used for final reporting.",
        "",
        "The reference result remains weak: grouped three-fold MAE 0.273 eV versus 0.275 eV for the median baseline; LOGO MAE 0.278 versus 0.273 eV. Excluding A-C01, XGBoost MAE was 0.240 eV versus 0.226 eV for the baseline. This is not evidence of useful generalization.",
        "",
        "## 7. Target and outlier integrity",
        "",
        f"All five IQR flags were re-matched to identical upstream JID targets: {', '.join(flagged.source_record_id)}. The two robust-z flags are Devi2025:153 and Devi2025:476. No target was removed or altered. A later, prespecified robust-loss sensitivity experiment may be reasonable, but it must not be selected after inspecting test-fold performance.",
        "",
        "## 8. Readiness matrix",
        "",
        "| Dimension | Decision | Basis |",
        "|---|---|---|",
        "| Numerical data integrity | CONDITIONAL | 71/71 JID/identity/target checks pass; robust MIC changes two hop values. |",
        "| Source and target provenance | GO | Exact upstream JID and BibTeX lineage are recovered. |",
        "| Cathode-role validity | CONDITIONAL | 59 confirmed, 10 candidate, 2 ambiguous records. |",
        "| Exact endpoint/path availability | CONDITIONAL | Exact endpoints recovered; no NEB images or transition state. |",
        "| DFT protocol comparability | NO-GO for strong cross-paper claim | XC only; `calc_metadata` absent. |",
        "| Feature availability at inference | CONDITIONAL | Suitable for known paths; not composition-only screening. |",
        "| Group-aware validation | GO with restrictions | Original 11 groups/folds preserved; high imbalance and tiny groups remain. |",
        "| Generalization to unseen frameworks | NO-GO | Existing grouped performance does not beat the median consistently. |",
        "",
        "## Required resolution before another training checkpoint",
        "",
        "1. Prespecify the modeling population: 71-path battery-material exploratory set versus 59 confirmed-cathode sensitivity set.",
        "2. Freeze a robust triclinic minimum-image hop definition and run a prespecified two-record corrected-hop sensitivity analysis without overwriting the canonical dataset.",
        "3. Use recovered endpoints to compute leakage-safe initial/final local coordination and endpoint-environment descriptors; do not claim transition-state geometry.",
        "4. Manually verify JIDs 110 and 488 against the Torres paper/supplement and verify the ten candidate records at table/path level.",
        "5. Attempt protocol recovery from original methods/supplements for the 14 papers, recording missingness rather than imputing settings.",
        "6. Freeze a grouped evaluation plan and feature set before retraining; retain the Checkpoint 4 median and XGBoost results as references.",
        "",
        "## Generated-output hashes",
        "",
        *[
            f"- `{path.relative_to(ROOT)}`: `{sha256(path)}`"
            for path in [STRUCTURE_OUT, PAPER_OUT, ROLE_OUT, PROTOCOL_OUT, COLLISION_OUT, FEATURE_OUT, GROUP_OUT, Path(__file__).resolve()]
        ],
        "",
        "## Reproducibility",
        "",
        "```bash",
        "python results/ml/checkpoint14_xgboost_readiness_audit.py --upstream-json /path/to/EM-COMPLETE-DATASET.json",
        "```",
        "",
        "Outputs were generated without modifying frozen Checkpoint 12/13/13B files and without model training.",
        "",
    ]
    REPORT_OUT.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--upstream-json", type=Path, default=Path("/tmp/EM-COMPLETE-DATASET.json"))
    args = parser.parse_args()
    if not args.upstream_json.exists():
        raise FileNotFoundError(f"Upstream JSON not found: {args.upstream_json}")
    upstream_hash = sha256(args.upstream_json)
    if upstream_hash != EXPECTED_UPSTREAM_SHA256:
        raise ValueError(f"Unexpected upstream JSON SHA-256: {upstream_hash}")

    data = pd.read_csv(CANONICAL)
    registry = pd.read_csv(REGISTRY)
    if data.shape != (71, 55) or data.connected_group.nunique() != 11:
        raise ValueError("Frozen canonical dataset shape/group count changed")
    upstream_list = json.loads(args.upstream_json.read_text(encoding="utf-8"))
    if len(upstream_list) != 619:
        raise ValueError("Unexpected upstream JSON record count")
    upstream = {int(row["jid"]): row for row in upstream_list}

    structure = build_structure_audit(data, upstream, upstream_hash)
    papers, roles = build_paper_and_role_review(data, upstream, structure, upstream_hash)
    protocol = build_protocol_audit(data, upstream, papers, upstream_hash)
    collisions = build_collision_audit(data, registry, structure)
    features = build_feature_readiness(data, registry)
    groups = build_group_coverage(data, roles, protocol)

    structure.to_csv(STRUCTURE_OUT, index=False)
    papers.to_csv(PAPER_OUT, index=False)
    roles.to_csv(ROLE_OUT, index=False)
    protocol.to_csv(PROTOCOL_OUT, index=False)
    collisions.to_csv(COLLISION_OUT, index=False)
    features.to_csv(FEATURE_OUT, index=False)
    groups.to_csv(GROUP_OUT, index=False)
    write_report(data, structure, papers, roles, protocol, collisions, features, groups, upstream_hash)

    expected_shapes = {
        STRUCTURE_OUT: 71, PAPER_OUT: 14, ROLE_OUT: 71, PROTOCOL_OUT: 71,
        FEATURE_OUT: 27, GROUP_OUT: 11,
    }
    for path, rows in expected_shapes.items():
        loaded = pd.read_csv(path)
        if len(loaded) != rows:
            raise ValueError(f"Unexpected output row count for {path}: {len(loaded)}")
    if not (structure.endpoint_identity_checks_all_pass.all() and structure.component_rounding_hop_length_match.all()):
        raise ValueError("One or more exact endpoint identity/component-hop checks failed")
    if set(roles.record_role_classification) - {"confirmed_cathode", "candidate_cathode", "ambiguous"}:
        raise ValueError("Unexpected role classification")

    print("Checkpoint 14 readiness audit complete")
    for path in [STRUCTURE_OUT, PAPER_OUT, ROLE_OUT, PROTOCOL_OUT, COLLISION_OUT, FEATURE_OUT, GROUP_OUT, REPORT_OUT]:
        print(f"{path.relative_to(ROOT)} | {sha256(path)}")


if __name__ == "__main__":
    main()
