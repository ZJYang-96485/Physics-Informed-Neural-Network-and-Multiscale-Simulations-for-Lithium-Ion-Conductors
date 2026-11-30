#!/usr/bin/env python3
"""Checkpoint 15: leakage-safe endpoint-structure descriptor engineering.

The workflow links the frozen 71-path dataset to exact upstream endpoint
structures by JID, calculates certified triclinic periodic-neighbor and
straight-line path descriptors, documents the NaVP2O7 source correction, and
creates report figures. It performs no model training or target-based feature
selection.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import os
import platform
import re
from pathlib import Path

MPL_CACHE = Path("/tmp/codex-matplotlib-cache")
MPL_CACHE.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(MPL_CACHE))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd
import seaborn as sns


ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "results/ml"
FIGURES = RESULTS / "figures/checkpoint15"
SCRIPT = Path(__file__).resolve()
VERSION = "checkpoint15_v1.0"

CANONICAL = RESULTS / "dft_cathode_modeling_dataset_v1.csv"
REGISTRY_V1 = RESULTS / "dft_cathode_feature_registry_v1.csv"
GROUPS = RESULTS / "dft_cathode_group_manifest_v1.csv"
STRUCTURE_CP14 = RESULTS / "xgboost_source_structure_recovery_audit.csv"
ROLES_CP14 = RESULTS / "xgboost_record_role_review.csv"
PAPERS_CP14 = RESULTS / "xgboost_source_paper_review.csv"
CP14_SCRIPT = RESULTS / "checkpoint14_xgboost_readiness_audit.py"

SOURCE_CORRECTION_OUT = RESULTS / "checkpoint15_source_correction_audit.csv"
PAPER_REVIEW_OUT = RESULTS / "checkpoint15_source_paper_review_v2.csv"
ROLE_REVIEW_OUT = RESULTS / "checkpoint15_record_role_review_v2.csv"
DESCRIPTOR_OUT = RESULTS / "checkpoint15_endpoint_descriptor_dataset_v1.csv"
INTEGRITY_OUT = RESULTS / "checkpoint15_endpoint_structure_integrity_audit.csv"
COLLISION_OUT = RESULTS / "checkpoint15_descriptor_collision_audit.csv"
REGISTRY_OUT = RESULTS / "checkpoint15_endpoint_descriptor_registry_v2.csv"
AVAILABILITY_OUT = RESULTS / "checkpoint15_feature_availability_matrix.csv"
POPULATION_OUT = RESULTS / "checkpoint15_population_manifest.csv"
REPORT_OUT = RESULTS / "Day13_Endpoint_Structure_Descriptor_Engineering.md"

UPSTREAM_URL = "https://raw.githubusercontent.com/sai-mat-group/migration-barrier-dataset/main/EM-COMPLETE-DATASET.json"
UPSTREAM_SHA256 = "fe8347abbbdb6d941805f645b7d5651eb919ecd3649c12f44535b948a737d8cd"
DROZHZHIN_DOI = "10.1021/acs.chemmater.9b02124"
DROZHZHIN_URL = "https://doi.org/10.1021/acs.chemmater.9b02124"
DROZHZHIN_PREPRINT = "https://chemrxiv.org/engage/api-gateway/chemrxiv/assets/orp/resource/item/60c742090f50db75d4395c15/original/b-na-vp2o7-as-a-superior-electrode-material-for-na-ion-batteries.pdf"
ORIGINAL_TORRES_DOI = "10.1021/acs.chemmater.0c04741"

ANIONS = {"O", "F", "S", "N", "Cl", "Br", "I"}
CUTOFFS = [2.50, 2.75, 3.00, 3.25, 3.50]
DISTANCE_ATOL = 1e-10
COLLISION_ATOL = 1e-8
COLLISION_RTOL = 1e-8
MAX_IMAGE_SHELL = 12
NAVY = "#13294B"
ORANGE = "#FF5F05"
BLUE = "#1D58A7"
LIGHT_BLUE = "#A9C7E8"
LIGHT_ORANGE = "#FDD5BF"
DARK_GRAY = "#4B4F54"
LIGHT_GRAY = "#D9D9D9"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def stable_structure_hash(structure: dict) -> str:
    text = json.dumps(structure, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()


def bibtex_key(text: str) -> str:
    match = re.search(r"@\w+\s*\{\s*([^,]+)", str(text))
    return match.group(1).strip() if match else ""


def translations(shell: int) -> np.ndarray:
    return np.asarray(list(itertools.product(range(-shell, shell + 1), repeat=3)), dtype=float)


def reduced_fractional(delta: np.ndarray) -> np.ndarray:
    return np.asarray(delta, dtype=float) - np.round(np.asarray(delta, dtype=float))


def certified_minimum_image(delta_frac: np.ndarray, lattice: np.ndarray) -> dict:
    """Shortest triclinic image with a singular-value lower-bound certificate."""
    delta = reduced_fractional(delta_frac)
    sigma_min = float(np.linalg.svd(lattice, compute_uv=False).min())
    best_distance = np.inf
    best_frac = None
    used_shell = None
    lower_bound = np.nan
    for shell in range(0, MAX_IMAGE_SHELL + 1):
        frac = delta[None, :] + translations(shell)
        cart = frac @ lattice
        norms = np.linalg.norm(cart, axis=1)
        index = int(np.argmin(norms))
        if norms[index] < best_distance:
            best_distance = float(norms[index])
            best_frac = frac[index].copy()
        lower_bound = sigma_min * (shell + 0.5)
        if best_distance < lower_bound - DISTANCE_ATOL:
            used_shell = shell
            break
    if used_shell is None:
        raise RuntimeError("Minimum-image search did not converge")
    return {
        "distance": best_distance,
        "fractional_vector": best_frac,
        "cartesian_vector": best_frac @ lattice,
        "shell": used_shell,
        "unseen_lower_bound_A": lower_bound,
        "certified": True,
        "sigma_min_A": sigma_min,
    }


def certified_neighbors(
    structure: dict,
    site_index: int,
    candidate_indices: list[int],
    required_k: int,
    cutoff_A: float,
) -> dict:
    """Periodic neighbors with expanding image shells and a distance certificate."""
    lattice = np.asarray(structure["lattice_mat"], dtype=float)
    coords = np.asarray(structure["coords"], dtype=float)
    elements = np.asarray(structure["elements"], dtype=str)
    site = coords[site_index]
    sigma_min = float(np.linalg.svd(lattice, compute_uv=False).min())
    if len(candidate_indices) == 0:
        return {"neighbors": [], "shell": 0, "unseen_lower_bound_A": np.nan, "certified": False, "reason": "no recognized candidates"}
    base = np.asarray([reduced_fractional(coords[index] - site) for index in candidate_indices])
    best_neighbors = None
    lower_bound = np.nan
    used_shell = None
    for shell in range(0, MAX_IMAGE_SHELL + 1):
        trans = translations(shell)
        frac = base[:, None, :] + trans[None, :, :]
        cart = frac @ lattice
        dist = np.linalg.norm(cart, axis=2)
        atom_grid = np.repeat(np.asarray(candidate_indices)[:, None], len(trans), axis=1)
        trans_grid = np.repeat(trans[None, :, :], len(candidate_indices), axis=0)
        flat_order = np.argsort(dist, axis=None)
        neighbors = []
        for flat in flat_order:
            ai, ti = np.unravel_index(int(flat), dist.shape)
            neighbors.append({
                "distance_A": float(dist[ai, ti]),
                "atom_index": int(atom_grid[ai, ti]),
                "element": str(elements[atom_grid[ai, ti]]),
                "fractional_vector": frac[ai, ti].copy(),
                "cartesian_vector": cart[ai, ti].copy(),
                "translation": trans_grid[ai, ti].astype(int),
            })
        lower_bound = sigma_min * (shell + 0.5)
        kth = neighbors[required_k - 1]["distance_A"] if len(neighbors) >= required_k else np.inf
        threshold = max(float(cutoff_A), float(kth))
        if threshold < lower_bound - DISTANCE_ATOL:
            best_neighbors = neighbors
            used_shell = shell
            break
    if best_neighbors is None:
        raise RuntimeError("Periodic-neighbor search did not converge")
    return {
        "neighbors": best_neighbors,
        "shell": used_shell,
        "unseen_lower_bound_A": lower_bound,
        "certified": True,
        "reason": "",
        "sigma_min_A": sigma_min,
    }


def segment_distance(point: np.ndarray, segment: np.ndarray) -> tuple[float, float]:
    norm2 = float(np.dot(segment, segment))
    if norm2 <= 0:
        return float(np.linalg.norm(point)), 0.0
    t = float(np.clip(np.dot(point, segment) / norm2, 0.0, 1.0))
    return float(np.linalg.norm(point - t * segment)), t


def certified_path_clearance(structure: dict, site_index: int, hop_cart: np.ndarray, anion_indices: list[int]) -> dict:
    lattice = np.asarray(structure["lattice_mat"], dtype=float)
    coords = np.asarray(structure["coords"], dtype=float)
    elements = np.asarray(structure["elements"], dtype=str)
    site = coords[site_index]
    sigma_min = float(np.linalg.svd(lattice, compute_uv=False).min())
    hop_length = float(np.linalg.norm(hop_cart))
    base = np.asarray([reduced_fractional(coords[index] - site) for index in anion_indices])
    if len(base) == 0:
        return {"clearance_A": np.nan, "fraction": np.nan, "shell": 0, "certified": False, "reason": "no recognized anions"}
    best = (np.inf, np.nan, -1, "", None)
    lower_bound = np.nan
    used_shell = None
    for shell in range(0, MAX_IMAGE_SHELL + 1):
        trans = translations(shell)
        for position, atom_index in enumerate(anion_indices):
            frac = base[position][None, :] + trans
            cart = frac @ lattice
            for vector, frac_vector in zip(cart, frac):
                distance, fraction = segment_distance(vector, hop_cart)
                if distance < best[0]:
                    best = (distance, fraction, atom_index, str(elements[atom_index]), frac_vector.copy())
        lower_bound = sigma_min * (shell + 0.5) - hop_length
        if best[0] < lower_bound - DISTANCE_ATOL:
            used_shell = shell
            break
    if used_shell is None:
        raise RuntimeError("Path-clearance image search did not converge")
    return {
        "clearance_A": float(best[0]),
        "fraction": float(best[1]),
        "anion_atom_index": int(best[2]),
        "anion_element": best[3],
        "anion_fractional_vector": best[4],
        "shell": used_shell,
        "unseen_lower_bound_A": lower_bound,
        "certified": True,
        "reason": "",
        "sigma_min_A": sigma_min,
    }


def local_environment(structure: dict, site_index: int, mobile_ion: str, prefix: str) -> tuple[dict, dict]:
    elements = np.asarray(structure["elements"], dtype=str)
    anion_indices = [i for i, element in enumerate(elements) if element in ANIONS]
    cation_indices = [i for i, element in enumerate(elements) if element not in ANIONS and element != mobile_ion]
    anion_search = certified_neighbors(structure, site_index, anion_indices, 6, max(CUTOFFS))
    cation_search = certified_neighbors(structure, site_index, cation_indices, 3, 0.0)
    anions = anion_search["neighbors"][:6]
    cations = cation_search["neighbors"][:3]
    out: dict[str, float] = {}
    for index, neighbor in enumerate(anions, 1):
        out[f"{prefix}_anion_distance_{index}_A"] = neighbor["distance_A"]
    anion_distances = np.asarray([item["distance_A"] for item in anions])
    for count in (4, 6):
        out[f"{prefix}_nearest_{count}_anion_distance_mean_A"] = float(np.mean(anion_distances[:count]))
        out[f"{prefix}_nearest_{count}_anion_distance_std_A"] = float(np.std(anion_distances[:count], ddof=0))
    all_anion_distances = np.asarray([item["distance_A"] for item in anion_search["neighbors"]])
    for cutoff in CUTOFFS:
        token = f"{cutoff:.2f}".replace(".", "p")
        out[f"{prefix}_anion_count_within_{token}_A"] = int(np.sum(all_anion_distances <= cutoff + DISTANCE_ATOL))
    for index, neighbor in enumerate(cations, 1):
        out[f"{prefix}_framework_cation_distance_{index}_A"] = neighbor["distance_A"]
    vectors = np.asarray([item["cartesian_vector"] / item["distance_A"] for item in anions])
    pair_cosines = []
    for first, second in itertools.combinations(range(6), 2):
        cosine = float(np.clip(np.dot(vectors[first], vectors[second]), -1.0, 1.0))
        out[f"{prefix}_anion_pair_cosine_{first + 1}_{second + 1}"] = cosine
        pair_cosines.append(cosine)
    pair_cosines_array = np.asarray(pair_cosines)
    out[f"{prefix}_anion_pair_cosine_mean"] = float(pair_cosines_array.mean())
    out[f"{prefix}_anion_pair_cosine_std"] = float(pair_cosines_array.std(ddof=0))
    out[f"{prefix}_anion_pair_cosine_min"] = float(pair_cosines_array.min())
    out[f"{prefix}_anion_pair_cosine_max"] = float(pair_cosines_array.max())
    audit = {
        f"{prefix}_recognized_anion_count": len(anion_indices),
        f"{prefix}_framework_cation_count": len(cation_indices),
        f"{prefix}_anion_neighbor_shell": anion_search["shell"],
        f"{prefix}_anion_unseen_lower_bound_A": anion_search["unseen_lower_bound_A"],
        f"{prefix}_anion_search_certified": anion_search["certified"],
        f"{prefix}_cation_neighbor_shell": cation_search["shell"],
        f"{prefix}_cation_unseen_lower_bound_A": cation_search["unseen_lower_bound_A"],
        f"{prefix}_cation_search_certified": cation_search["certified"],
        f"{prefix}_anion_elements": ";".join(sorted(set(elements[anion_indices]))),
    }
    return out, {**audit, "nearest_anions": anions, "nearest_cations": cations}


def source_correction(data: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for source_id in ("Devi2025:110", "Devi2025:488"):
        record = data.loc[data.source_record_id == source_id].iloc[0]
        rows.append({
            "source_record_id": source_id,
            "canonical_path_id": record.canonical_path_id,
            "system_name": record.system_name,
            "material_formula": record.material_formula,
            "migration_barrier_eV": record.migration_barrier_eV,
            "original_upstream_bibtex_key": record.source_bibtex_key,
            "original_upstream_doi": ORIGINAL_TORRES_DOI,
            "original_upstream_source_preserved": True,
            "corrected_source_title": "β-NaVP2O7 as a Superior Electrode Material for Na-Ion Batteries",
            "corrected_source_bibtex_key": "drozhzhin2019beta",
            "corrected_source_doi": DROZHZHIN_DOI,
            "corrected_source_url": DROZHZHIN_URL,
            "evidence_location": "main article/preprint, Section 3.1 and Figure 2 discussion; publisher Supporting Information checked for structure tables",
            "material_role_evidence": "β-NaVP2O7 is synthesized and evaluated as a Na-ion positive electrode/cathode",
            "path_pair_evidence": "two [001] Na-vacancy hops with nearly equal reported distances and barriers 0.25 and 0.17 eV",
            "article_reported_path_direction": "[001]",
            "article_reported_hop_distance_A": 4.12,
            "material_level_cathode_confirmed": True,
            "barrier_pair_confirmed": True,
            "individual_upstream_label_mapping_confirmed": False,
            "individual_mapping_uncertainty": "article does not assign the 0.25/0.17 eV values to upstream system labels b-NaVP2O7_2 and b-NaVP2O7_1",
            "provenance_correction_confidence": "high for material and barrier pair; unresolved for individual path-label assignment",
            "connected_group_preserved": record.connected_group,
            "cp4_threefold_fold_preserved": record.cp4_threefold_fold,
            "cp4_logo_group_preserved": record.cp4_logo_heldout_group,
            "review_status": "documented provenance correction; original upstream attribution retained",
        })
    return pd.DataFrame(rows)


def updated_roles(data: pd.DataFrame, correction: pd.DataFrame) -> pd.DataFrame:
    old = pd.read_csv(ROLES_CP14)
    out = old.rename(columns={"record_role_classification": "checkpoint14_role_classification", "review_status": "checkpoint14_review_status"}).copy()
    corrected_ids = set(correction.source_record_id)
    out["checkpoint15_role_classification"] = out["checkpoint14_role_classification"]
    out.loc[out.source_record_id.isin(corrected_ids), "checkpoint15_role_classification"] = "confirmed_cathode"
    out["corrected_source_doi"] = ""
    out["corrected_source_bibtex_key"] = ""
    out["source_correction_applied"] = out.source_record_id.isin(corrected_ids)
    out.loc[out.source_record_id.isin(corrected_ids), "corrected_source_doi"] = DROZHZHIN_DOI
    out.loc[out.source_record_id.isin(corrected_ids), "corrected_source_bibtex_key"] = "drozhzhin2019beta"
    out["checkpoint15_review_status"] = np.where(
        out.source_record_id.isin(corrected_ids),
        "confirmed cathode at material/path-pair level; individual upstream path label remains unresolved",
        out.checkpoint14_review_status,
    )
    out["strict_cathode_population_eligible"] = out.checkpoint15_role_classification.eq("confirmed_cathode")
    return out


def updated_papers(correction: pd.DataFrame) -> pd.DataFrame:
    old = pd.read_csv(PAPERS_CP14).copy()
    old["source_relationship"] = "original_upstream_bibliography"
    old["corrected_source_for_records"] = ""
    old.loc[old.source_bibtex_key == "torres2021enlisting", "corrected_source_for_records"] = "Devi2025:110;Devi2025:488"
    extra = {column: "" for column in old.columns}
    extra.update({
        "source_bibtex_key": "drozhzhin2019beta",
        "record_count": 2,
        "source_title": "β-NaVP2O7 as a Superior Electrode Material for Na-Ion Batteries",
        "source_doi": DROZHZHIN_DOI,
        "source_url": DROZHZHIN_URL,
        "upstream_bibtex": "not present in upstream JSON; documented Checkpoint 15 correction",
        "battery_chemistry": "Na-ion",
        "paper_material_role": "positive-electrode/cathode study",
        "paper_level_classification": "confirmed_cathode",
        "material_role_evidence": "publisher abstract and article Section 3.2 confirm β-NaVP2O7 as a Na-ion positive electrode",
        "evidence_location": "main article/preprint Sections 3.1-3.2, Figure 2; publisher SI structure tables",
        "review_status": "primary article and publisher SI description reviewed; exact barrier pair confirmed",
        "upstream_json_sha256": UPSTREAM_SHA256,
        "source_relationship": "documented_corrected_source",
        "corrected_source_for_records": "Devi2025:110;Devi2025:488",
    })
    return pd.concat([old, pd.DataFrame([extra])], ignore_index=True)


def descriptor_record(record: pd.Series, upstream: dict, cp14: pd.Series) -> tuple[dict, dict]:
    jid = int(record.source_record_id.split(":")[-1])
    raw = upstream[jid]
    initial = raw["structure_ini"]
    final = raw["structure_fin"]
    mover = int(cp14.mobile_ion_mover_index_zero_based)
    elements_i = np.asarray(initial["elements"], dtype=str)
    elements_f = np.asarray(final["elements"], dtype=str)
    coords_i = np.asarray(initial["coords"], dtype=float)
    coords_f = np.asarray(final["coords"], dtype=float)
    lattice_i = np.asarray(initial["lattice_mat"], dtype=float)
    species_order_match = np.array_equal(elements_i, elements_f)
    atom_count_match = len(elements_i) == len(elements_f) == len(coords_i) == len(coords_f)
    mover_species_match = elements_i[mover] == record.mobile_ion and elements_f[mover] == record.mobile_ion

    initial_desc, initial_audit = local_environment(initial, mover, record.mobile_ion, "initial")
    final_desc, final_audit = local_environment(final, mover, record.mobile_ion, "final")
    hop = certified_minimum_image(coords_f[mover] - coords_i[mover], lattice_i)
    hop_unit = hop["cartesian_vector"] / hop["distance"]
    direction_cosines = []
    path_desc = {
        "original_hop_length_A": float(record.feat_hop_length_A),
        "robust_hop_length_A": hop["distance"],
        "robust_hop_fractional_a": hop["fractional_vector"][0],
        "robust_hop_fractional_b": hop["fractional_vector"][1],
        "robust_hop_fractional_c": hop["fractional_vector"][2],
        "robust_hop_cartesian_x_A": hop["cartesian_vector"][0],
        "robust_hop_cartesian_y_A": hop["cartesian_vector"][1],
        "robust_hop_cartesian_z_A": hop["cartesian_vector"][2],
        "robust_minus_original_hop_A": hop["distance"] - float(record.feat_hop_length_A),
        "corrected_hop_sensitivity_flag": jid in {151, 338},
    }
    for index, neighbor in enumerate(initial_audit["nearest_anions"], 1):
        unit = neighbor["cartesian_vector"] / neighbor["distance_A"]
        cosine = float(np.clip(np.dot(hop_unit, unit), -1.0, 1.0))
        path_desc[f"hop_direction_cosine_to_initial_anion_{index}"] = cosine
        direction_cosines.append(cosine)
    direction_cosines = np.asarray(direction_cosines)
    path_desc.update({
        "hop_direction_cosine_mean": float(direction_cosines.mean()),
        "hop_direction_cosine_std": float(direction_cosines.std(ddof=0)),
        "hop_direction_cosine_min": float(direction_cosines.min()),
        "hop_direction_cosine_max": float(direction_cosines.max()),
        "hop_direction_max_absolute_cosine": float(np.abs(direction_cosines).max()),
    })
    anion_indices = [i for i, element in enumerate(elements_i) if element in ANIONS]
    clearance = certified_path_clearance(initial, mover, hop["cartesian_vector"], anion_indices)
    path_desc["straight_line_path_min_anion_clearance_A"] = clearance["clearance_A"]
    path_desc["straight_line_path_min_anion_clearance_fraction"] = clearance["fraction"]

    changes = {
        "change_nearest_anion_distance_A": final_desc["final_anion_distance_1_A"] - initial_desc["initial_anion_distance_1_A"],
        "change_nearest_4_anion_distance_mean_A": final_desc["final_nearest_4_anion_distance_mean_A"] - initial_desc["initial_nearest_4_anion_distance_mean_A"],
        "change_anion_count_within_3p00_A": final_desc["final_anion_count_within_3p00_A"] - initial_desc["initial_anion_count_within_3p00_A"],
        "change_anion_pair_cosine_mean": final_desc["final_anion_pair_cosine_mean"] - initial_desc["initial_anion_pair_cosine_mean"],
        "change_anion_pair_cosine_std": final_desc["final_anion_pair_cosine_std"] - initial_desc["initial_anion_pair_cosine_std"],
        "change_nearest_framework_cation_distance_A": final_desc["final_framework_cation_distance_1_A"] - initial_desc["initial_framework_cation_distance_1_A"],
    }
    descriptor = {
        "canonical_path_id": record.canonical_path_id,
        "source_record_id": record.source_record_id,
        "upstream_jid": jid,
        "mobile_ion": record.mobile_ion,
        "material_formula": record.material_formula,
        "system_name": record.system_name,
        "connected_group": record.connected_group,
        **initial_desc,
        **final_desc,
        **changes,
        **path_desc,
    }
    numeric_values = [value for key, value in descriptor.items() if key not in {"canonical_path_id", "source_record_id", "mobile_ion", "material_formula", "system_name", "connected_group"}]
    nearest_anion_ordered_initial = all(initial_desc[f"initial_anion_distance_{i}_A"] <= initial_desc[f"initial_anion_distance_{i+1}_A"] + DISTANCE_ATOL for i in range(1, 6))
    nearest_anion_ordered_final = all(final_desc[f"final_anion_distance_{i}_A"] <= final_desc[f"final_anion_distance_{i+1}_A"] + DISTANCE_ATOL for i in range(1, 6))
    nearest_cation_ordered_initial = all(initial_desc[f"initial_framework_cation_distance_{i}_A"] <= initial_desc[f"initial_framework_cation_distance_{i+1}_A"] + DISTANCE_ATOL for i in range(1, 3))
    nearest_cation_ordered_final = all(final_desc[f"final_framework_cation_distance_{i}_A"] <= final_desc[f"final_framework_cation_distance_{i+1}_A"] + DISTANCE_ATOL for i in range(1, 3))
    physical_distances = [
        value for source in (initial_desc, final_desc)
        for key, value in source.items() if "distance" in key
    ] + [path_desc["robust_hop_length_A"], path_desc["original_hop_length_A"], path_desc["straight_line_path_min_anion_clearance_A"]]
    all_numeric_finite = bool(np.isfinite(np.asarray(numeric_values, dtype=float)).all())
    all_periodic_distances_nonnegative = bool(np.all(np.asarray(physical_distances, dtype=float) >= -DISTANCE_ATOL))
    jid_match = int(raw["jid"]) == jid
    integrity_pass = bool(
        jid_match and atom_count_match and species_order_match and mover_species_match
        and hop["certified"] and clearance["certified"]
        and initial_audit["initial_anion_search_certified"] and initial_audit["initial_cation_search_certified"]
        and final_audit["final_anion_search_certified"] and final_audit["final_cation_search_certified"]
        and all_numeric_finite and all_periodic_distances_nonnegative
        and nearest_anion_ordered_initial and nearest_anion_ordered_final
        and nearest_cation_ordered_initial and nearest_cation_ordered_final
    )
    integrity = {
        "canonical_path_id": record.canonical_path_id,
        "source_record_id": record.source_record_id,
        "upstream_jid": jid,
        "jid_match": jid_match,
        "initial_structure_sha256": stable_structure_hash(initial),
        "final_structure_sha256": stable_structure_hash(final),
        "initial_structure_parse_success": True,
        "final_structure_parse_success": True,
        "initial_atom_count": len(elements_i),
        "final_atom_count": len(elements_f),
        "atom_count_match": atom_count_match,
        "species_order_match": species_order_match,
        "mover_index_zero_based": mover,
        "mover_species_initial": elements_i[mover],
        "mover_species_final": elements_f[mover],
        "mover_species_match": mover_species_match,
        "recognized_anion_classification": ";".join(sorted(ANIONS)),
        "recognized_anions_present": initial_audit["initial_recognized_anion_count"] >= 6 and final_audit["final_recognized_anion_count"] >= 6,
        **{key: value for key, value in initial_audit.items() if key != "nearest_anions" and key != "nearest_cations"},
        **{key: value for key, value in final_audit.items() if key != "nearest_anions" and key != "nearest_cations"},
        "hop_search_shell": hop["shell"],
        "hop_search_unseen_lower_bound_A": hop["unseen_lower_bound_A"],
        "hop_search_certified": hop["certified"],
        "path_clearance_search_shell": clearance["shell"],
        "path_clearance_unseen_lower_bound_A": clearance["unseen_lower_bound_A"],
        "path_clearance_search_certified": clearance["certified"],
        "path_clearance_anion_atom_index": clearance["anion_atom_index"],
        "path_clearance_anion_element": clearance["anion_element"],
        "all_numeric_descriptors_finite": all_numeric_finite,
        "all_periodic_distances_nonnegative": all_periodic_distances_nonnegative,
        "nearest_anion_distances_ordered_initial": nearest_anion_ordered_initial,
        "nearest_anion_distances_ordered_final": nearest_anion_ordered_final,
        "nearest_framework_cation_distances_ordered_initial": nearest_cation_ordered_initial,
        "nearest_framework_cation_distances_ordered_final": nearest_cation_ordered_final,
        "missing_descriptor_reason": "",
        "integrity_pass": integrity_pass,
    }
    return descriptor, integrity


def descriptor_families(columns: list[str]) -> dict[str, list[str]]:
    metadata = {"canonical_path_id", "source_record_id", "upstream_jid", "mobile_ion", "material_formula", "system_name", "connected_group"}
    numeric = [column for column in columns if column not in metadata]
    radial = [c for c in numeric if ("anion_distance" in c or "anion_count" in c or "framework_cation_distance" in c) and "pair_cosine" not in c]
    angular = [c for c in numeric if "pair_cosine" in c]
    path = [c for c in numeric if c.startswith("robust_hop_length") or c.startswith("hop_direction_cosine") or c == "hop_direction_max_absolute_cosine" or c.startswith("straight_line_path")]
    diagnostic = [c for c in numeric if c.startswith("robust_hop_fractional") or c.startswith("robust_hop_cartesian") or c in {"original_hop_length_A", "robust_minus_original_hop_A", "corrected_hop_sensitivity_flag"}]
    combined = sorted(set(radial + angular + path))
    return {"endpoint_radial": radial, "angular": angular, "path_geometry": path, "combined_endpoint": combined, "path_vector_diagnostics": diagnostic}


def collision_audit(canonical: pd.DataFrame, descriptors: pd.DataFrame, registry: pd.DataFrame) -> pd.DataFrame:
    cp4 = registry.loc[registry.original_cp4_baseline_feature.astype(bool), "descriptor"].tolist()
    cp11 = registry.loc[registry.checkpoint11_recommended_18.astype(bool), "descriptor"].tolist()
    cp12 = [column for column in canonical if column.startswith("feat_")]
    families = descriptor_families(descriptors.columns.tolist())
    representations = {"CP4_17": (canonical, cp4), "CP11_18": (canonical, cp11), "CP12_27": (canonical, cp12)}
    representations.update({name: (descriptors, columns) for name, columns in families.items() if name != "path_vector_diagnostics"})
    metadata = canonical.set_index("source_record_id")
    rows = []
    for name, (frame, features) in representations.items():
        values = frame.set_index("source_record_id")[features].astype(float)
        pair_rows = {"exact": [], "tolerance": []}
        ids = values.index.tolist()
        for left_index, right_index in itertools.combinations(range(len(ids)), 2):
            left_id, right_id = ids[left_index], ids[right_index]
            left = values.iloc[left_index].to_numpy(dtype=float)
            right = values.iloc[right_index].to_numpy(dtype=float)
            exact = bool(np.array_equal(left, right))
            tolerance = bool(np.allclose(left, right, atol=COLLISION_ATOL, rtol=COLLISION_RTOL, equal_nan=False))
            for collision_type, matched in (("exact", exact), ("tolerance", tolerance)):
                if matched:
                    pair_rows[collision_type].append((left_id, right_id, float(np.max(np.abs(left-right)))))
        for collision_type in ("exact", "tolerance"):
            rows.append({
                "row_type": "summary", "representation": name, "collision_type": collision_type,
                "feature_count": len(features), "collision_pair_count": len(pair_rows[collision_type]),
                "record_1": "", "record_2": "", "target_1_eV": np.nan, "target_2_eV": np.nan,
                "absolute_target_difference_eV": np.nan, "maximum_absolute_feature_difference": np.nan,
                "na_vp2o7_pair": False, "interpretation": "summary of all 71 choose 2 comparisons",
                "absolute_tolerance": COLLISION_ATOL, "relative_tolerance": COLLISION_RTOL,
            })
            for left_id, right_id, max_difference in pair_rows[collision_type]:
                left_meta, right_meta = metadata.loc[left_id], metadata.loc[right_id]
                is_nvpo = {left_id, right_id} == {"Devi2025:110", "Devi2025:488"}
                rows.append({
                    "row_type": "pair", "representation": name, "collision_type": collision_type,
                    "feature_count": len(features), "collision_pair_count": np.nan,
                    "record_1": left_id, "record_2": right_id,
                    "target_1_eV": left_meta.migration_barrier_eV, "target_2_eV": right_meta.migration_barrier_eV,
                    "absolute_target_difference_eV": abs(left_meta.migration_barrier_eV-right_meta.migration_barrier_eV),
                    "maximum_absolute_feature_difference": max_difference,
                    "na_vp2o7_pair": is_nvpo,
                    "interpretation": "endpoint-local representation remains unable to distinguish the two verified β-NaVP2O7 hops" if is_nvpo else "feature collision retained; no target averaging or record removal",
                    "absolute_tolerance": COLLISION_ATOL, "relative_tolerance": COLLISION_RTOL,
                })
    return pd.DataFrame(rows)


def registry_and_availability(canonical: pd.DataFrame, descriptors: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    registry = pd.read_csv(REGISTRY_V1).copy()
    registry["checkpoint15_feature_family"] = np.where(registry.descriptor.str.startswith("feat_host_fraction_"), "composition_only", "existing_v1")
    registry["task_A_known_path_available"] = registry.present_in_canonical_dataset.astype(bool)
    registry["task_B_composition_only_available"] = registry.descriptor.str.startswith("feat_host_fraction_") | registry.descriptor.isin(["feat_mobile_ion_Na", "feat_mobile_ion_atomic_fraction"])
    registry["checkpoint15_predictor_eligible"] = registry.present_in_canonical_dataset.astype(bool)
    registry["checkpoint15_update_note"] = "unchanged from v1"
    registry["checkpoint15_physical_definition"] = registry.classification_reason
    recoverable = {
        "initial_mobile_to_anion_min_distance_A": "initial_anion_distance_1_A",
        "final_mobile_to_anion_min_distance_A": "final_anion_distance_1_A",
        "endpoint_anion_distance_asymmetry_A": "change_nearest_anion_distance_A",
    }
    for old_name, replacement in recoverable.items():
        mask = registry.descriptor.eq(old_name)
        registry.loc[mask, "eligibility_category"] = "Known-path endpoint descriptors"
        registry.loc[mask, "prospective_prediction_eligible"] = True
        registry.loc[mask, "unavailable_structural_descriptor"] = False
        registry.loc[mask, "available_for_all_71_paths"] = True
        registry.loc[mask, "coverage_pct"] = 100.0
        registry.loc[mask, "checkpoint15_feature_family"] = "known_path_endpoint"
        registry.loc[mask, "task_A_known_path_available"] = True
        registry.loc[mask, "task_B_composition_only_available"] = False
        registry.loc[mask, "checkpoint15_predictor_eligible"] = False
        registry.loc[mask, "checkpoint15_update_note"] = f"exact endpoints recovered; use explicit replacement `{replacement}`"
    families = descriptor_families(descriptors.columns.tolist())
    feature_to_family = {feature: family for family, features in families.items() for feature in features}
    descriptor_columns = sorted(set(sum([families["endpoint_radial"], families["angular"], families["path_geometry"], families["path_vector_diagnostics"]], [])))

    def physical_definition(feature: str) -> str:
        if re.search(r"_(initial|final)_", feature):
            pass
        if "anion_distance_" in feature and re.search(r"_[1-6]_A$", feature):
            return "Ordered periodic distance from the endpoint mobile-ion site to the indicated nearest recognized anion."
        if "nearest_4_anion_distance_mean" in feature:
            return "Arithmetic mean of the four shortest recognized-anion distances at the indicated endpoint."
        if "nearest_4_anion_distance_std" in feature:
            return "Population standard deviation of the four shortest recognized-anion distances at the indicated endpoint."
        if "nearest_6_anion_distance_mean" in feature:
            return "Arithmetic mean of the six shortest recognized-anion distances at the indicated endpoint."
        if "nearest_6_anion_distance_std" in feature:
            return "Population standard deviation of the six shortest recognized-anion distances at the indicated endpoint."
        if "anion_count_within" in feature:
            return "Number of recognized-anion periodic images within the explicit radial cutoff named in the descriptor."
        if "framework_cation_distance" in feature:
            return "Ordered periodic distance to the indicated nearest non-anion, non-mobile-ion framework atom."
        if "anion_pair_cosine" in feature and re.search(r"_[1-6]_[1-6]$", feature):
            return "Cosine between the indicated pair of normalized mobile-ion-to-anion bond vectors among the six nearest anions."
        if "anion_pair_cosine_mean" in feature:
            return "Mean of all 15 pairwise bond-vector cosines among the six nearest recognized anions."
        if "anion_pair_cosine_std" in feature:
            return "Population standard deviation of all 15 pairwise bond-vector cosines among the six nearest recognized anions."
        if "anion_pair_cosine_min" in feature or "anion_pair_cosine_max" in feature:
            return "Minimum or maximum of the 15 pairwise bond-vector cosines among the six nearest recognized anions."
        if feature.startswith("change_"):
            return "Final endpoint value minus the corresponding initial endpoint value named in the descriptor."
        if feature == "robust_hop_length_A":
            return "Certified shortest triclinic minimum-image displacement between the identified mobile-ion endpoints."
        if feature.startswith("hop_direction_cosine_to_initial_anion_"):
            return "Cosine between the robust hop unit vector and the indicated initial-site nearest-anion bond unit vector."
        if feature.startswith("hop_direction_cosine_") or feature == "hop_direction_max_absolute_cosine":
            return "Summary statistic of the six hop-to-initial-anion bond-direction cosines."
        if feature == "straight_line_path_min_anion_clearance_A":
            return "Certified minimum distance from the straight endpoint-to-endpoint segment to any recognized anion image in the initial framework."
        if feature == "straight_line_path_min_anion_clearance_fraction":
            return "Fractional segment position in [0,1] at which the straight-line minimum anion clearance occurs."
        if feature.startswith("robust_hop_fractional_"):
            return "Component of the certified minimum-image hop in the initial lattice fractional basis; diagnostic, basis-dependent."
        if feature.startswith("robust_hop_cartesian_"):
            return "Cartesian component of the certified minimum-image hop in the repository coordinate frame; diagnostic, not rotation invariant."
        if feature == "original_hop_length_A":
            return "Frozen canonical hop length copied without modification for side-by-side sensitivity auditing."
        if feature == "robust_minus_original_hop_A":
            return "Certified robust hop length minus the frozen canonical hop length."
        if feature == "corrected_hop_sensitivity_flag":
            return "Boolean diagnostic identifying JIDs 151 and 338, whose robust triclinic hop differs from component-wise rounding."
        return "Explicit Checkpoint 15 endpoint-geometry descriptor; see calculation method and source fields."
    rows = []
    for feature in descriptor_columns:
        family = feature_to_family[feature]
        is_path = family == "path_geometry"
        is_diagnostic = family == "path_vector_diagnostics"
        rows.append({
            "registry_version": "v2", "descriptor": feature, "field_role": "candidate_feature",
            "eligibility_category": "Metadata and diagnostics" if is_diagnostic else ("Straight-line geometric path proxies" if is_path else "Known-path endpoint descriptors"),
            "units": "angstrom" if feature.endswith("_A") or "cartesian_" in feature else "dimensionless",
            "calculation_method": "certified triclinic periodic geometry from exact upstream endpoints",
            "source_or_required_input": "exact initial/final endpoint structures and identified mobile-ion site",
            "present_in_canonical_dataset": False, "original_cp4_baseline_feature": False,
            "checkpoint11_recommended_18": False, "prospective_prediction_eligible": not is_diagnostic,
            "independent_low_fidelity_descriptor": False, "post_target_mechanistic_descriptor": False,
            "unavailable_structural_descriptor": False, "metadata_not_model_input": is_diagnostic,
            "available_for_all_71_paths": True, "coverage_pct": 100.0,
            "leakage_risk": "diagnostic/basis-dependent; exclude from predictor matrix" if is_diagnostic else "low for known-path prediction; unavailable for composition-only screening",
            "classification_reason": "diagnostic only; not a rotation-invariant prospective feature" if is_diagnostic else "uses endpoints only; no target NEB images or barrier-derived values",
            "checkpoint11_provenance_limitation": "resolved by exact JID-linked endpoints in Checkpoints 14-15",
            "checkpoint15_feature_family": "path_vector_diagnostic" if is_diagnostic else ("straight_line_path_proxy" if is_path else ("known_path_angular" if family == "angular" else "known_path_radial")),
            "task_A_known_path_available": True, "task_B_composition_only_available": False,
            "checkpoint15_predictor_eligible": not is_diagnostic,
            "checkpoint15_update_note": "new explicit Checkpoint 15 descriptor",
            "checkpoint15_physical_definition": physical_definition(feature),
        })
    registry_v2 = pd.concat([registry, pd.DataFrame(rows)], ignore_index=True)

    availability_rows = []
    for _, row in registry_v2.iterrows():
        feature = row.descriptor
        if feature in descriptors.columns:
            coverage = float(descriptors[feature].notna().mean() * 100)
        elif feature in canonical.columns:
            coverage = float(canonical[feature].notna().mean() * 100)
        else:
            coverage = float(row.coverage_pct)
        prohibited = bool(row.post_target_mechanistic_descriptor) or feature in {
            "DFT_transition_state_bottleneck_distance_A", "DFT_highest_energy_image_coordination", "DFT_path_minimum_anion_distance_A"
        }
        availability_rows.append({
            "descriptor": feature,
            "feature_family": row.checkpoint15_feature_family,
            "coverage_pct_population_A": coverage,
            "coverage_pct_population_B": coverage,
            "composition_only_available": bool(row.task_B_composition_only_available),
            "known_path_endpoint_available": bool(row.task_A_known_path_available),
            "requires_exact_endpoints": feature in descriptors.columns,
            "requires_target_neb_or_transition_state": prohibited,
            "predictive_feature_allowed_checkpoint16": bool(row.checkpoint15_predictor_eligible) and not prohibited and not bool(row.metadata_not_model_input),
            "identifier_or_metadata": bool(row.metadata_not_model_input) or feature in {"migration_barrier_eV", "source_record_id / source paper / connected_group"},
            "leakage_risk": row.leakage_risk,
            "missing_reason": "" if coverage == 100 else row.classification_reason,
            "inference_scope": "composition-only and known-path" if bool(row.task_B_composition_only_available) else ("known-path only" if bool(row.task_A_known_path_available) else "not prospectively available"),
        })
    return registry_v2, pd.DataFrame(availability_rows)


def population_manifest(data: pd.DataFrame, roles: pd.DataFrame) -> pd.DataFrame:
    role_cols = roles[["source_record_id", "checkpoint14_role_classification", "checkpoint15_role_classification", "corrected_source_doi", "corrected_source_bibtex_key", "source_correction_applied", "checkpoint15_review_status"]]
    out = data[["canonical_path_id", "source_record_id", "mobile_ion", "material_formula", "system_name", "source_bibtex_key", "source_title", "connected_group", "cp4_threefold_fold", "cp4_logo_heldout_group"]].merge(role_cols, on="source_record_id", how="left")
    out = out.rename(columns={"source_bibtex_key": "original_source_bibtex_key", "source_title": "original_source_title"})
    out["original_source_doi"] = np.where(out.source_correction_applied, ORIGINAL_TORRES_DOI, "see Checkpoint 14 paper review")
    out["population_A_exploratory_battery_material"] = True
    out["population_B_confirmed_cathode"] = out.checkpoint15_role_classification.eq("confirmed_cathode")
    out["candidate_records_excluded_from_strict_claim"] = out.checkpoint15_role_classification.eq("candidate_cathode")
    out["group_assignment_preserved"] = True
    return out


def setup_style() -> None:
    sns.set_theme(style="whitegrid", context="paper")
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 8, "axes.titlesize": 10,
        "axes.labelsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
        "legend.fontsize": 7, "axes.edgecolor": DARK_GRAY, "axes.linewidth": 0.7,
        "grid.color": "#E6E6E6", "grid.linewidth": 0.6, "savefig.dpi": 300,
        "pdf.fonttype": 42, "svg.fonttype": "none", "svg.hashsalt": "checkpoint15",
    })


def save_figure(fig: plt.Figure, base: str) -> dict[str, Path]:
    paths = {ext: FIGURES / f"{base}.{ext}" for ext in ("png", "pdf", "svg")}
    fig.savefig(paths["png"], dpi=300, facecolor="white", bbox_inches=None, pad_inches=0, metadata={"Software": SCRIPT.name})
    fig.savefig(paths["pdf"], facecolor="white", bbox_inches=None, pad_inches=0, metadata={"Creator": SCRIPT.name, "CreationDate": None, "ModDate": None})
    fig.savefig(paths["svg"], facecolor="white", bbox_inches=None, pad_inches=0, metadata={"Creator": SCRIPT.name, "Date": None})
    plt.close(fig)
    return paths


def make_figures(descriptors: pd.DataFrame, canonical: pd.DataFrame) -> list[dict]:
    setup_style()
    merged = descriptors.merge(canonical[["source_record_id", "migration_barrier_eV"]], on="source_record_id")
    records = []
    styles = {"Li": (BLUE, "o"), "Na": (ORANGE, "^")}

    fig, axes = plt.subplots(1, 2, figsize=(6.75, 3.15))
    panels = [
        ("initial_anion_distance_1_A", "final_anion_distance_1_A", "Nearest anion distance (Å)"),
        ("initial_nearest_4_anion_distance_mean_A", "final_nearest_4_anion_distance_mean_A", "Mean four-nearest anion distance (Å)"),
    ]
    for label, ax, (xcol, ycol, title) in zip(["(a)", "(b)"], axes, panels):
        limits = [min(merged[xcol].min(), merged[ycol].min()) - 0.05, max(merged[xcol].max(), merged[ycol].max()) + 0.05]
        ax.plot(limits, limits, color=DARK_GRAY, linestyle="--", linewidth=1, label="Initial = final")
        for ion, (color, marker) in styles.items():
            subset = merged[merged.mobile_ion == ion]
            ax.scatter(subset[xcol], subset[ycol], color=color, marker=marker, s=24, alpha=0.72, edgecolor="white", linewidth=0.35, label=ion)
        lower_title = title.replace("Nearest", "nearest").replace("Mean", "mean")
        ax.set(xlabel=f"Initial {lower_title}", ylabel=f"Final {lower_title}", xlim=limits, ylim=limits)
        ax.text(-0.12, 1.05, label, transform=ax.transAxes, fontsize=10, fontweight="bold", color=NAVY)
    axes[1].legend(frameon=False, loc="lower right")
    fig.suptitle("Endpoint local anion environments", color=NAVY, fontsize=11, fontweight="bold", y=0.98)
    fig.text(0.5, 0.02, "Each point is one exact JID-linked migration path; distances use each endpoint's own lattice.", ha="center", fontsize=6.8, color=DARK_GRAY)
    fig.subplots_adjust(left=0.10, right=0.985, bottom=0.20, top=0.86, wspace=0.32)
    paths = save_figure(fig, "Figure_01_Endpoint_Local_Anion_Environments")
    records.append({"figure": 1, "base": "Figure_01_Endpoint_Local_Anion_Environments", **{f"{k}_sha256": sha256(v) for k, v in paths.items()}})

    fig, ax = plt.subplots(figsize=(6.75, 3.35))
    for ion, (color, marker) in styles.items():
        subset = merged[merged.mobile_ion == ion]
        ax.scatter(subset.robust_hop_length_A, subset.straight_line_path_min_anion_clearance_A, color=color, marker=marker, s=27, alpha=0.72, edgecolor="white", linewidth=0.35, label=ion)
    special = merged[merged.source_record_id.isin(["Devi2025:110", "Devi2025:488"])]
    ax.scatter(special.robust_hop_length_A, special.straight_line_path_min_anion_clearance_A, facecolors="none", edgecolors=NAVY, linewidths=1.2, s=60, label="β-NaVP$_2$O$_7$ pair")
    ax.set(xlabel="Robust minimum-image hop length (Å)", ylabel="Straight-line minimum anion clearance (Å)")
    ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.01))
    ax.set_title("Straight-line path clearance is a geometric proxy", color=NAVY, fontsize=10.5, fontweight="bold", pad=27)
    fig.text(0.5, 0.02, "The segment proxy is not a NEB saddle-point or true migration bottleneck descriptor.", ha="center", fontsize=6.8, color=DARK_GRAY)
    fig.subplots_adjust(left=0.11, right=0.985, bottom=0.19, top=0.82)
    paths = save_figure(fig, "Figure_02_Straight_Line_Clearance_vs_Hop_Length")
    records.append({"figure": 2, "base": "Figure_02_Straight_Line_Clearance_vs_Hop_Length", **{f"{k}_sha256": sha256(v) for k, v in paths.items()}})

    selected = [
        ("initial_anion_distance_1_A", "Initial d1"), ("final_anion_distance_1_A", "Final d1"),
        ("initial_nearest_4_anion_distance_mean_A", "Initial mean d1-4"), ("final_nearest_4_anion_distance_mean_A", "Final mean d1-4"),
        ("initial_anion_pair_cosine_std", "Initial angle spread"), ("final_anion_pair_cosine_std", "Final angle spread"),
        ("robust_hop_length_A", "Robust hop"), ("straight_line_path_min_anion_clearance_A", "Line clearance"),
        ("straight_line_path_min_anion_clearance_fraction", "Clearance position"), ("hop_direction_max_absolute_cosine", "Max |hop-bond cos|")
    ]
    matrix = merged[[x[0] for x in selected]].corr(method="spearman")
    fig, ax = plt.subplots(figsize=(6.75, 5.55))
    mask = np.triu(np.ones_like(matrix, dtype=bool), k=1)
    cmap = sns.diverging_palette(245, 15, as_cmap=True)
    sns.heatmap(matrix, mask=mask, cmap=cmap, vmin=-1, vmax=1, center=0, annot=True, fmt=".2f", square=True,
                linewidths=0.5, linecolor="white", xticklabels=[x[1] for x in selected], yticklabels=[x[1] for x in selected],
                annot_kws={"fontsize": 6.4}, cbar_kws={"label": "Spearman ρ", "shrink": 0.72, "pad": 0.025}, ax=ax)
    ax.tick_params(axis="x", rotation=38, labelsize=6.8); ax.tick_params(axis="y", rotation=0, labelsize=6.8)
    ax.set_title("Correlation among selected endpoint descriptor families", color=NAVY, fontsize=10.5, fontweight="bold", pad=12)
    fig.text(0.5, 0.02, "Lower-triangular Spearman correlations; redundancy does not establish physical causation.", ha="center", fontsize=6.8, color=DARK_GRAY)
    fig.subplots_adjust(left=0.19, right=0.91, bottom=0.19, top=0.91)
    paths = save_figure(fig, "Figure_03_Endpoint_Descriptor_Correlation")
    records.append({"figure": 3, "base": "Figure_03_Endpoint_Descriptor_Correlation", **{f"{k}_sha256": sha256(v) for k, v in paths.items()}})
    return records


def write_report(
    data: pd.DataFrame,
    descriptors: pd.DataFrame,
    integrity: pd.DataFrame,
    correction: pd.DataFrame,
    roles: pd.DataFrame,
    collisions: pd.DataFrame,
    registry: pd.DataFrame,
    availability: pd.DataFrame,
    populations: pd.DataFrame,
    figure_records: list[dict],
    input_hashes: dict[Path, str],
    upstream_hash: str,
) -> None:
    population_b = int(populations.population_B_confirmed_cathode.sum())
    candidate_count = int((roles.checkpoint15_role_classification == "candidate_cathode").sum())
    families = descriptor_families(descriptors.columns.tolist())
    summary = collisions[collisions.row_type == "summary"].pivot(index="representation", columns="collision_type", values="collision_pair_count")
    nvpo = collisions[(collisions.row_type == "pair") & collisions.na_vp2o7_pair]
    outputs_for_hash = [SOURCE_CORRECTION_OUT, PAPER_REVIEW_OUT, ROLE_REVIEW_OUT, DESCRIPTOR_OUT, INTEGRITY_OUT, COLLISION_OUT, REGISTRY_OUT, AVAILABILITY_OUT, POPULATION_OUT, SCRIPT]
    lines = [
        "# Checkpoint 15 - Endpoint-Structure Descriptor Engineering", "",
        "## Executive summary", "",
        f"Exact JID-linked endpoint descriptors were generated for **71/71 paths** with certified triclinic periodic searches. Population A retains all 71 exploratory battery-material paths; Population B contains **{population_b} confirmed cathode paths**, while {candidate_count} candidate records remain excluded from strict cathode-specific claims.", "",
        "No model was trained, no target was modified, and no frozen Checkpoint 12-14 file was overwritten. Endpoint descriptors are suitable only for known-path prediction after endpoint generation; they do not enable composition-only screening.", "",
        "## 1. Source correction for β-NaVP2O7", "",
        f"The original upstream attribution (`torres2021enlisting`, DOI `{ORIGINAL_TORRES_DOI}`) is preserved. A separately documented correction links Devi2025:110 and :488 to Drozhzhin et al. (DOI [{DROZHZHIN_DOI}]({DROZHZHIN_URL})). The article identifies β-NaVP2O7 as a Na-ion positive electrode and reports two [001] vacancy hops with barriers 0.25 and 0.17 eV.", "",
        f"The material identity and barrier pair are confirmed, but the paper does not map the two barrier values to the upstream `_1` and `_2` labels. Both records are therefore upgraded to `confirmed_cathode` at material/path-pair level while retaining explicit individual-label uncertainty. The endpoint-derived robust hop is {correction.robust_hop_length_A.iloc[0]:.3f} Å for both records versus the article's approximate 4.12 Å hop description; this supports the path pair but does not resolve the individual labels. Group A-C10 and the frozen fold assignments are unchanged.", "",
        "## 2. Descriptor definitions", "",
        f"The recognized anion set is `{', '.join(sorted(ANIONS))}`. Each endpoint includes six ordered anion distances, nearest-four/six radial summaries, explicit anion counts at {', '.join(f'{x:.2f}' for x in CUTOFFS)} Å, three framework-cation distances, and all 15 pairwise cosines among the six normalized anion bond vectors.", "",
        "Final-minus-initial changes are retained for nearest-anion distance, mean nearest-four distance, the 3.00 Å anion count, angular cosine mean/standard deviation, and nearest framework-cation distance. The straight-line path descriptors comprise the robust hop, hop-to-local-anion directional cosines, minimum segment-to-anion clearance, and the fractional position of that minimum.", "",
        "`straight_line_path_min_anion_clearance_A` is only a geometric proxy. It is not an actual NEB bottleneck, saddle-point distance, or transition-state descriptor. Local Voronoi volume remains deferred.", "",
        "## 3. Periodic-boundary methodology", "",
        "All distances use the full triclinic lattice. Image shells expand in integer lattice translations. With the fractional displacement reduced to [-0.5, 0.5] and σmin the smallest singular value of the lattice, every unseen image outside shell R is at least `σmin(R+0.5)` from the site. Searches stop only when this lower bound exceeds the required kth-neighbor/cutoff distance. For the path segment, the certified unseen lower bound is `σmin(R+0.5) - hop_length`.", "",
        "Initial and final local environments use their own endpoint lattices. The path segment is expressed in the initial lattice using the certified robust minimum-image hop. Raw Cartesian/fractional hop components are retained as diagnostics, not recommended rotationally invariant predictors.", "",
        "## 4. Geometry integrity and coverage", "",
        f"All {len(integrity)} records pass JID, parsing, atom-count, species-order, mover-species, finite-value, neighbor-ordering, hop-certificate, and path-clearance-certificate checks. Recognized anions are present for all paths. The robust hop correction remains isolated for JIDs 151 and 338; the original canonical hop column is preserved unchanged.", "",
        f"The new known-path descriptor families contain {len(families['endpoint_radial'])} radial/change features, {len(families['angular'])} angular features, and {len(families['path_geometry'])} prospective straight-line/path features. Missing descriptors are not imputed; unavailable post-target descriptors remain prohibited in the v2 registry.", "",
        "## 5. Collision analysis", "",
    ]
    for representation, row in summary.iterrows():
        lines.append(f"- `{representation}`: {int(row.get('exact', 0))} exact and {int(row.get('tolerance', 0))} tolerance-based collision pairs.")
    lines.extend(["", f"The β-NaVP2O7 pair remains colliding in {', '.join(sorted(nvpo.representation.unique()))}. Thus endpoint-local radial, angular, hop-direction, and straight-line-clearance geometry cannot explain the 0.08 eV target difference. The records are retained separately; targets are neither averaged nor deleted.", "",
        "## 6. Population definitions", "",
        "- **Population A:** all 71 paths with their original roles, connected groups, three-fold assignments, and LOGO assignments.",
        f"- **Population B:** {population_b} confirmed cathode paths after the documented NaVP2O7 correction.",
        f"- **Candidate records:** {candidate_count} paths remain identifiable and excluded from strict cathode-specific claims.", "",
        "## 7. Inference-time availability and leakage", "",
        "Composition-only features remain limited to mobile-ion identity, stoichiometric fractions, and host elemental fractions. Endpoint radial/angular descriptors require exact initial/final structures and an identified path. Straight-line proxies additionally require the enumerated endpoint hop. Actual transition-state coordination, true NEB bottleneck geometry, highest-energy-image descriptors, and DFT path-minimum distances remain unavailable and prohibited.", "",
        "Metadata, source IDs, paper IDs, group labels, fold assignments, and targets are retained only for provenance/validation; none is marked as an eligible predictor.", "",
        "## 8. Figures", "",
        "1. Endpoint local anion environments compare initial and final nearest/mean-four distances for Li and Na.",
        "2. Straight-line clearance versus robust hop length emphasizes that the clearance is a geometric proxy.",
        "3. The selected-family heatmap shows correlation/redundancy without implying causation.", "",
        "## 9. Limitations and Checkpoint 16 recommendation", "",
        "The 71 paths still represent only 11 connected groups, DFT protocol metadata remain incomplete, and endpoint geometry does not resolve the NaVP2O7 barrier collision. Checkpoint 16 may run a **prespecified grouped XGBoost feature-ablation experiment** comparing CP11 features, radial endpoints, angular endpoints, and path proxies. It must report the 71-path exploratory population and 61-path confirmed-cathode sensitivity population separately, preserve the original folds/LOGO groups, and keep the median baseline.", "",
        "Do not claim arbitrary composition screening, conductivity prediction, or transition-state reconstruction.", "",
        "## Reproducibility", "",
        "```bash", "python results/ml/checkpoint15_endpoint_descriptor_engineering.py --upstream-json /path/to/EM-COMPLETE-DATASET.json", "```", "",
        f"Script version: `{VERSION}`. Python `{platform.python_version()}`, pandas `{pd.__version__}`, NumPy `{np.__version__}`, Matplotlib `{matplotlib.__version__}`, seaborn `{sns.__version__}`.", "",
        f"Numerical settings: neighbor distance tolerance `{DISTANCE_ATOL}` Å; collision tolerances `atol={COLLISION_ATOL}`, `rtol={COLLISION_RTOL}`; maximum image shell `{MAX_IMAGE_SHELL}`.", "",
        "### Input hashes", "",
    ])
    for path, digest in sorted(input_hashes.items(), key=lambda item: str(item[0])):
        lines.append(f"- `{path.relative_to(ROOT)}`: `{digest}`")
    lines.extend([f"- Upstream JSON: `{upstream_hash}`", "", "### Output hashes", ""])
    for path in outputs_for_hash:
        lines.append(f"- `{path.relative_to(ROOT)}`: `{sha256(path)}`")
    for record in figure_records:
        lines.append(f"- Figure {record['figure']} `{record['base']}`: PNG `{record['png_sha256']}`; PDF `{record['pdf_sha256']}`; SVG `{record['svg_sha256']}`")
    lines.append("")
    REPORT_OUT.write_text("\n".join(lines), encoding="utf-8")


def validate_outputs(data, descriptors, integrity, correction, papers, roles, collisions, registry, availability, populations) -> None:
    if len(data) != 71 or data.source_record_id.nunique() != 71:
        raise ValueError("Canonical population is not 71 unique paths")
    if len(descriptors) != 71 or descriptors.source_record_id.nunique() != 71:
        raise ValueError("Descriptor dataset is not 71 unique paths")
    if not integrity.integrity_pass.all():
        raise ValueError("One or more endpoint integrity checks failed")
    if not integrity.all_numeric_descriptors_finite.all():
        raise ValueError("Non-finite structural descriptors detected")
    if len(correction) != 2 or not correction.barrier_pair_confirmed.all():
        raise ValueError("NaVP2O7 correction audit failed")
    if len(papers) != 15 or len(roles) != 71:
        raise ValueError("Unexpected paper/role output size")
    if int(populations.population_B_confirmed_cathode.sum()) != 61:
        raise ValueError("Confirmed cathode population is not 61")
    if int(populations.population_A_exploratory_battery_material.sum()) != 71:
        raise ValueError("Exploratory population is not 71")
    if registry.descriptor.duplicated().any():
        raise ValueError("Duplicate registry descriptor")
    if availability.descriptor.duplicated().any():
        raise ValueError("Duplicate feature availability descriptor")
    if not {"exact", "tolerance"}.issubset(set(collisions.collision_type)):
        raise ValueError("Collision modes missing")
    forbidden = ["migration_barrier_eV", "connected_group", "source_record_id", "canonical_path_id"]
    eligible = availability.loc[availability.predictive_feature_allowed_checkpoint16, "descriptor"].tolist()
    if any(value in eligible for value in forbidden):
        raise ValueError("Identifier/target entered eligible predictor registry")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--upstream-json", type=Path, required=True)
    args = parser.parse_args()
    if sha256(args.upstream_json) != UPSTREAM_SHA256:
        raise ValueError("Upstream JSON SHA-256 does not match Checkpoint 14")
    input_paths = [CANONICAL, REGISTRY_V1, GROUPS, STRUCTURE_CP14, ROLES_CP14, PAPERS_CP14, CP14_SCRIPT]
    input_hashes = {path: sha256(path) for path in input_paths}
    data = pd.read_csv(CANONICAL)
    registry_v1 = pd.read_csv(REGISTRY_V1)
    cp14_structure = pd.read_csv(STRUCTURE_CP14).set_index("source_record_id")
    upstream_list = json.loads(args.upstream_json.read_text(encoding="utf-8"))
    upstream = {int(row["jid"]): row for row in upstream_list}
    if len(upstream) != 619:
        raise ValueError("Unexpected upstream record count")

    correction = source_correction(data)
    roles = updated_roles(data, correction)
    papers = updated_papers(correction)
    descriptor_rows, integrity_rows = [], []
    for _, record in data.iterrows():
        descriptor, audit = descriptor_record(record, upstream, cp14_structure.loc[record.source_record_id])
        descriptor_rows.append(descriptor); integrity_rows.append(audit)
    descriptors = pd.DataFrame(descriptor_rows)
    integrity = pd.DataFrame(integrity_rows)
    correction = correction.merge(
        descriptors[["source_record_id", "robust_hop_length_A"]],
        on="source_record_id",
        how="left",
        validate="one_to_one",
    )
    correction["endpoint_minus_article_hop_distance_A"] = (
        correction["robust_hop_length_A"] - correction["article_reported_hop_distance_A"]
    )
    collisions = collision_audit(data, descriptors, registry_v1)
    registry, availability = registry_and_availability(data, descriptors)
    populations = population_manifest(data, roles)

    FIGURES.mkdir(parents=True, exist_ok=True)
    correction.to_csv(SOURCE_CORRECTION_OUT, index=False)
    papers.to_csv(PAPER_REVIEW_OUT, index=False)
    roles.to_csv(ROLE_REVIEW_OUT, index=False)
    descriptors.to_csv(DESCRIPTOR_OUT, index=False)
    integrity.to_csv(INTEGRITY_OUT, index=False)
    collisions.to_csv(COLLISION_OUT, index=False)
    registry.to_csv(REGISTRY_OUT, index=False)
    availability.to_csv(AVAILABILITY_OUT, index=False)
    populations.to_csv(POPULATION_OUT, index=False)
    figure_records = make_figures(descriptors, data)
    validate_outputs(data, descriptors, integrity, correction, papers, roles, collisions, registry, availability, populations)
    write_report(data, descriptors, integrity, correction, roles, collisions, registry, availability, populations, figure_records, input_hashes, sha256(args.upstream_json))

    frozen_after = {path: sha256(path) for path in input_paths}
    if frozen_after != input_hashes:
        raise ValueError("A frozen input changed during Checkpoint 15")
    expected = [SOURCE_CORRECTION_OUT, PAPER_REVIEW_OUT, ROLE_REVIEW_OUT, DESCRIPTOR_OUT, INTEGRITY_OUT, COLLISION_OUT, REGISTRY_OUT, AVAILABILITY_OUT, POPULATION_OUT, REPORT_OUT]
    print("Checkpoint 15 endpoint descriptor engineering complete")
    for path in expected:
        print(f"{path.relative_to(ROOT)} | {sha256(path)}")
    for record in figure_records:
        print(record)


if __name__ == "__main__":
    main()
