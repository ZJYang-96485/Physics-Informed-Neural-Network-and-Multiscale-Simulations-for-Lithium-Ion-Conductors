#!/usr/bin/env python3
"""Checkpoint 12: consolidate and freeze the 71-path DFT cathode dataset.

This script performs deterministic joins and integrity checks only. It does not
train a model, transform targets, impute/scale features, recover structures, or
use composition-only MP/UMA records as structural substitutes.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
RESULTS = ROOT / "results/ml"

SOURCE_284 = DATA / "processed/cathode_migration_barrier_leads.csv"
MP_MATCH = DATA / "processed/cathode_barrier_mp_framework_matches.csv"
CP11_PATH = RESULTS / "dft_cathode_path_physics_descriptors.csv"
CP11_REGISTRY = RESULTS / "dft_descriptor_provenance_registry.csv"
CP11_LEAKAGE = RESULTS / "dft_feature_leakage_classification.csv"
CP11_COVERAGE = RESULTS / "dft_group_feature_coverage.csv"
CP4_PREDICTIONS = RESULTS / "checkpoint4_cross_validated_predictions.csv"

MODEL_OUTPUT = RESULTS / "dft_cathode_modeling_dataset_v1.csv"
REGISTRY_OUTPUT = RESULTS / "dft_cathode_feature_registry_v1.csv"
PATH_MANIFEST_OUTPUT = RESULTS / "dft_cathode_path_manifest_v1.csv"
GROUP_MANIFEST_OUTPUT = RESULTS / "dft_cathode_group_manifest_v1.csv"
STRUCTURE_OUTPUT = RESULTS / "dft_cathode_structure_recovery_status_v1.csv"
QUALITY_OUTPUT = RESULTS / "dft_cathode_data_quality_audit_v1.csv"

PIPELINE_VERSION = "checkpoint12_v1"
TARGET_COLUMN = "migration_barrier_eV"
TARGET_UNITS = "eV"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(path)
    return pd.read_csv(path)


def assert_unique(data: pd.DataFrame, column: str, label: str) -> None:
    duplicates = data[column].duplicated(keep=False)
    if duplicates.any():
        values = data.loc[duplicates, column].astype(str).tolist()[:10]
        raise ValueError(f"{label} has duplicate {column}: {values}")


def classify_registry(cp11_registry: pd.DataFrame, cp11_leakage: pd.DataFrame, features: list[str]) -> pd.DataFrame:
    provenance = cp11_registry.set_index("descriptor", drop=False)
    leakage = cp11_leakage.set_index("descriptor", drop=False)
    descriptors = cp11_leakage.descriptor.tolist()
    rows = []
    baseline = {
        "feat_mobile_ion_Na", "feat_hop_length_A", "feat_mobile_ion_density_1e22_cm3",
        *[name for name in features if name.startswith("feat_host_fraction_")],
    }
    recommended = set(cp11_registry.loc[cp11_registry.recommended_next_grouped_baseline, "descriptor"])
    if len(baseline) != 17 or len(recommended) != 18 or not baseline.issubset(recommended):
        raise ValueError("Expected 17 CP4 baseline and 18 CP11 recommended features")

    for descriptor in descriptors:
        prov = provenance.loc[descriptor] if descriptor in provenance.index else None
        leak = leakage.loc[descriptor]
        in_canonical = descriptor in features
        if in_canonical:
            category, field_role = "Predictive features", "canonical_feature"
        elif str(leak.feature_block).startswith("B."):
            category, field_role = "Independent low-fidelity features", "candidate_feature"
        elif str(leak.feature_block).startswith("C."):
            category, field_role = "Post-target mechanistic descriptors", "mechanistic_only"
        elif prov is not None and str(prov.availability_class).startswith("pre-target path geometry") and float(prov.coverage_pct) == 0:
            category, field_role = "Unavailable structural descriptors", "candidate_feature"
        else:
            category, field_role = "Metadata", "target" if descriptor == TARGET_COLUMN else "metadata_or_diagnostic"

        units = str(prov.units) if prov is not None else ("eV" if descriptor == TARGET_COLUMN else "not applicable")
        method = str(prov.calculation_method) if prov is not None else "See Checkpoint 11 leakage registry"
        required = str(prov.source_or_required_input) if prov is not None else "See source record and classification reason"
        coverage = float(prov.coverage_pct) if prov is not None else float(leak.availability_pct)
        eligible = bool(prov.current_xgboost_eligible) if prov is not None else False
        rows.append({
            "registry_version": "v1",
            "descriptor": descriptor,
            "field_role": field_role,
            "eligibility_category": category,
            "units": units,
            "calculation_method": method,
            "source_or_required_input": required,
            "present_in_canonical_dataset": in_canonical,
            "original_cp4_baseline_feature": descriptor in baseline,
            "checkpoint11_recommended_18": descriptor in recommended,
            "prospective_prediction_eligible": bool(in_canonical and eligible),
            "independent_low_fidelity_descriptor": category == "Independent low-fidelity features",
            "post_target_mechanistic_descriptor": category == "Post-target mechanistic descriptors",
            "unavailable_structural_descriptor": category == "Unavailable structural descriptors",
            "metadata_not_model_input": category == "Metadata",
            "available_for_all_71_paths": bool(coverage == 100.0),
            "coverage_pct": coverage,
            "leakage_risk": leak.leakage_risk,
            "classification_reason": leak.classification_reason,
            "checkpoint11_provenance_limitation": str(prov.provenance_or_limitation) if prov is not None else "not in provenance registry",
        })
    result = pd.DataFrame(rows)
    if result.descriptor.duplicated().any():
        raise ValueError("Unified registry contains duplicate descriptors")
    if result.loc[result.present_in_canonical_dataset, "descriptor"].tolist() != features:
        raise ValueError("Unified registry feature order differs from canonical feature order")
    return result


def build_structure_status(cp11: pd.DataFrame, original: pd.DataFrame, mp_matches: pd.DataFrame) -> pd.DataFrame:
    mp = mp_matches[mp_matches.source_record_id.isin(cp11.source_record_id)].copy()
    assert_unique(mp, "source_record_id", "MP composition candidate subset")
    lookup = mp.set_index("source_record_id")
    source_lookup = original.set_index("source_record_id")
    rows = []
    for row in cp11.itertuples(index=False):
        source = source_lookup.loc[row.source_record_id]
        has_mp = row.source_record_id in lookup.index
        match = lookup.loc[row.source_record_id] if has_mp else None
        if row.exact_initial_structure_available or row.exact_final_structure_available or row.exact_neb_path_available:
            raise ValueError("Checkpoint 11 unexpectedly reports an exact DFT structure")
        rows.append({
            "canonical_path_id": f"dft-cathode::{row.source_record_id}",
            "source_record_id": row.source_record_id,
            "mobile_ion": row.mobile_ion,
            "material_formula": row.material_formula,
            "source_doi": source.source_dataset_doi,
            "source_publication_key": row.source_bibtex_key,
            "source_dataset_url": source.source_dataset_url,
            "recovery_tier": "Tier D: composition-only correspondence",
            "tier_detail": "D1: composition-only MP candidate; unverified phase" if has_mp else "D0: source formula only; no external structure candidate",
            "exact_initial_structure_available": False,
            "exact_final_structure_available": False,
            "exact_neb_path_available": False,
            "verified_exact_phase_structure_available": False,
            "composition_only_mp_candidate_available": bool(has_mp),
            "composition_only_mp_phase_match_verified": bool(match.phase_match_verified) if has_mp else False,
            "composition_only_mp_charge_id": str(match.id_charge) if has_mp else "",
            "composition_only_mp_discharge_id": str(match.id_discharge) if has_mp else "",
            "available_structural_files": "none linked to the exact DFT path",
            "exactness_evidence": "No coordinates, endpoint indices, native path identifier, or exact phase crosswalk in the local DFT inventory",
            "remaining_recovery_requirements": "Recover original calculation structure(s), endpoint atom/site mapping, NEB image order, lattice/PBC, and paper/path provenance; verify formula, phase, cell, and path identity",
            "prohibited_substitutions": "Do not use formula-only MP candidates or unmatched UMA trajectories as exact structures",
        })
    return pd.DataFrame(rows)


def build_manifests(cp11: pd.DataFrame, cp4: pd.DataFrame, structure: pd.DataFrame):
    cp4_columns = ["source_record_id", "connected_group", "threefold_fold"]
    if not set(cp4_columns).issubset(cp4.columns):
        raise ValueError("CP4 predictions are missing group/fold columns")
    cp4_map = cp4[cp4_columns].copy()
    assert_unique(cp4_map, "source_record_id", "CP4 manifest")
    merged = cp11.merge(cp4_map, on="source_record_id", suffixes=("", "_cp4"), validate="one_to_one")
    if len(merged) != 71 or not merged.connected_group.eq(merged.connected_group_cp4).all():
        raise ValueError("Checkpoint 11 groups do not match CP4 assignments")
    merged["threefold_fold"] = merged.threefold_fold.astype(int)
    structure_cols = ["source_record_id", "recovery_tier", "tier_detail"]
    merged = merged.merge(structure[structure_cols], on="source_record_id", validate="one_to_one")
    group_sizes = merged.groupby("connected_group").size().rename("group_path_count")
    formula_paper_counts = merged.groupby(["material_formula", "source_bibtex_key"]).size().rename("same_formula_paper_record_count")
    merged = merged.merge(group_sizes, on="connected_group", validate="many_to_one")
    merged = merged.merge(formula_paper_counts, on=["material_formula", "source_bibtex_key"], validate="many_to_one")

    path_manifest = pd.DataFrame({
        "canonical_path_id": "dft-cathode::" + merged.source_record_id,
        "source_record_id": merged.source_record_id,
        "mobile_ion": merged.mobile_ion,
        "material_formula": merged.material_formula,
        "system_name": merged.system_name,
        "crystal_class": merged.crystal_class,
        "framework_key": merged.framework_key,
        "source_bibtex_key": merged.source_bibtex_key,
        "source_title": merged.source_title,
        "source_dataset_doi": merged.source_dataset_doi,
        "migration_barrier_eV": merged.migration_barrier_eV,
        "target_units": TARGET_UNITS,
        "target_provenance": "original 284-row DFT migration-barrier inventory",
        "target_complete_valid": np.isfinite(merged.migration_barrier_eV) & merged.migration_barrier_eV.gt(0),
        "connected_group": merged.connected_group,
        "group_path_count": merged.group_path_count,
        "cp4_threefold_fold": merged.threefold_fold,
        "cp4_logo_heldout_group": merged.connected_group,
        "same_formula_paper_record_count": merged.same_formula_paper_record_count,
        "path_distinctness_status": "distinct source path record/system name; exact endpoint/path geometry unavailable",
        "recovery_tier": merged.recovery_tier,
        "tier_detail": merged.tier_detail,
    })
    if path_manifest.system_name.duplicated().any():
        raise ValueError("Unexpected duplicate system_name in the 71-path population")

    summary = merged.groupby("connected_group", as_index=False).agg(
        group_path_count=("source_record_id", "size"),
        group_mobile_ions=("mobile_ion", lambda x: ";".join(sorted(set(x)))),
        group_framework_count=("framework_key", "nunique"),
        group_paper_count=("source_bibtex_key", "nunique"),
        group_frameworks=("framework_key", lambda x: ";".join(sorted(set(x)))),
        group_papers=("source_bibtex_key", lambda x: ";".join(sorted(set(x)))),
    )
    group_manifest = path_manifest[[
        "canonical_path_id", "source_record_id", "connected_group", "cp4_threefold_fold",
        "cp4_logo_heldout_group", "mobile_ion", "framework_key", "source_bibtex_key",
    ]].merge(summary, on="connected_group", validate="many_to_one")
    group_manifest["assignment_source"] = "Checkpoint 4 framework-paper connected components; not reconstructed by similarity"
    group_manifest["assignment_verified_against_cp4"] = True
    return path_manifest, group_manifest, merged


def build_canonical(cp11: pd.DataFrame, path_manifest: pd.DataFrame, structure: pd.DataFrame, features: list[str]) -> pd.DataFrame:
    manifest_fields = path_manifest[[
        "source_record_id", "canonical_path_id", "target_units", "target_provenance",
        "target_complete_valid", "cp4_threefold_fold", "cp4_logo_heldout_group",
        "same_formula_paper_record_count", "path_distinctness_status",
    ]]
    structure_fields = structure[["source_record_id", "recovery_tier", "tier_detail"]]
    result = cp11.merge(manifest_fields, on="source_record_id", validate="one_to_one")
    result = result.merge(structure_fields, on="source_record_id", validate="one_to_one")
    result["dataset_version"] = "v1"
    result["generation_pipeline"] = PIPELINE_VERSION
    result["feature_registry_path"] = "results/ml/dft_cathode_feature_registry_v1.csv"
    result["canonical_feature_count"] = len(features)
    result["original_cp4_baseline_feature_count"] = 17
    result["checkpoint11_recommended_feature_count"] = 18
    result["all_27_features_complete"] = result[features].notna().all(axis=1)
    prefix = [
        "dataset_version", "generation_pipeline", "canonical_path_id", "source_record_id",
        "mobile_ion", "material_formula", "system_name", "crystal_class", "framework_key",
        "source_bibtex_key", "source_title", "source_dataset_doi", "connected_group",
        "cp4_threefold_fold", "cp4_logo_heldout_group", TARGET_COLUMN, "target_units",
        "target_provenance", "target_complete_valid", "recovery_tier", "tier_detail",
        "same_formula_paper_record_count", "path_distinctness_status", "feature_registry_path",
        "canonical_feature_count", "original_cp4_baseline_feature_count",
        "checkpoint11_recommended_feature_count", "all_27_features_complete",
    ]
    return result[prefix + features]


def exact_duplicate_map(data: pd.DataFrame, features: list[str]) -> dict[str, str]:
    duplicate_of = {feature: "" for feature in features}
    for i, feature in enumerate(features):
        for prior in features[:i]:
            if data[feature].equals(data[prior]):
                duplicate_of[feature] = prior
                break
    return duplicate_of


def feature_validity(feature: str, series: pd.Series) -> pd.Series:
    numeric = pd.to_numeric(series, errors="coerce")
    valid = np.isfinite(numeric)
    if feature == "feat_mobile_ion_Na":
        valid &= numeric.isin([0, 1])
    elif feature.startswith("feat_host_fraction_") or feature == "feat_mobile_ion_atomic_fraction":
        valid &= numeric.between(0, 1, inclusive="both")
    else:
        valid &= numeric.gt(0)
    return valid


def build_quality_audit(
    canonical: pd.DataFrame,
    cp11: pd.DataFrame,
    registry: pd.DataFrame,
    path_manifest: pd.DataFrame,
    group_manifest: pd.DataFrame,
    structure: pd.DataFrame,
    source_inventory: list[dict],
    output_hashes: dict[str, str],
    features: list[str],
) -> pd.DataFrame:
    rows = []
    def add(scope, subject, check, status, observed, expected, details, **extra):
        row = {
            "audit_scope": scope, "subject_id": subject, "check_name": check,
            "status": status, "observed": observed, "expected": expected, "details": details,
            "dtype": "", "missing_count": np.nan, "infinite_count": np.nan,
            "invalid_count": np.nan, "n_unique": np.nan, "dominant_value_fraction": np.nan,
            "constant_feature": "", "near_constant_feature": "", "exact_duplicate_of": "",
            "groups_with_complete_coverage": np.nan, "sha256": "", "relative_path": "",
        }
        row.update(extra); rows.append(row)

    add("global", "canonical_dataset", "row_count", "PASS" if len(canonical) == 71 else "FAIL", len(canonical), 71, "All provisional cathode paths retained")
    add("global", "canonical_dataset", "unique_path_ids", "PASS" if canonical.canonical_path_id.nunique() == 71 else "FAIL", canonical.canonical_path_id.nunique(), 71, "Canonical path IDs are unique")
    add("global", "canonical_dataset", "unique_source_record_ids", "PASS" if canonical.source_record_id.nunique() == 71 else "FAIL", canonical.source_record_id.nunique(), 71, "Original source IDs preserved")
    add("target", TARGET_COLUMN, "target_units", "PASS", TARGET_UNITS, "eV", "No diffusivity/conductivity conversion or target transform")
    target_valid = np.isfinite(canonical[TARGET_COLUMN]) & canonical[TARGET_COLUMN].gt(0)
    add("target", TARGET_COLUMN, "complete_positive_finite", "PASS" if target_valid.all() else "FAIL", int(target_valid.sum()), 71, "Migration barriers remain positive finite eV values")
    add("validation", "connected_group", "group_count", "PASS" if canonical.connected_group.nunique() == 11 else "FAIL", canonical.connected_group.nunique(), 11, "Original CP4 groups preserved")
    add("validation", "cp4_threefold_fold", "fold_count", "PASS" if canonical.cp4_threefold_fold.nunique() == 3 else "FAIL", canonical.cp4_threefold_fold.nunique(), 3, "Saved CP4 fold assignments retained")
    add("join", "cp11_to_canonical", "one_to_one_row_preservation", "PASS" if set(canonical.source_record_id) == set(cp11.source_record_id) else "FAIL", len(canonical), len(cp11), "Joined on unique source_record_id; no unmatched records")
    add("structure", "all_paths", "exact_structure_coverage", "WARN", int(structure.exact_initial_structure_available.sum()), 71, "0/71 exact endpoints; all records remain Tier D")
    add("features", "canonical_feature_block", "feature_count", "PASS" if len(features) == 27 else "FAIL", len(features), 27, "All Checkpoint 11 feature columns retained")
    add("features", "recommended_block", "recommended_count", "PASS" if registry.checkpoint11_recommended_18.sum() == 18 else "FAIL", int(registry.checkpoint11_recommended_18.sum()), 18, "Checkpoint 11 recommendation preserved")
    add("features", "cp4_baseline_block", "baseline_count", "PASS" if registry.original_cp4_baseline_feature.sum() == 17 else "FAIL", int(registry.original_cp4_baseline_feature.sum()), 17, "Original CP4 feature semantics mapped to feat_ names")

    for row in canonical.itertuples(index=False):
        valid_features = all(np.isfinite(float(getattr(row, feature))) for feature in features)
        add(
            "record", row.source_record_id, "record_integrity",
            "PASS" if row.target_complete_valid and row.all_27_features_complete and valid_features else "FAIL",
            "target+27 features valid" if valid_features else "invalid feature",
            "complete finite target and features",
            f"canonical_path_id={row.canonical_path_id}; group={row.connected_group}; distinct source/system record; exact endpoints unavailable",
        )

    duplicate_map = exact_duplicate_map(canonical, features)
    cp11_lookup = cp11.set_index("source_record_id")
    group_coverage = canonical.groupby("connected_group")[features].apply(lambda frame: frame.notna().all()).sum(axis=0)
    for feature in features:
        series = canonical[feature]
        numeric = pd.to_numeric(series, errors="coerce")
        missing = int(series.isna().sum())
        infinite = int(np.isinf(numeric).sum())
        invalid = int((~feature_validity(feature, series)).sum())
        counts = series.value_counts(dropna=False, normalize=True)
        dominant = float(counts.iloc[0]) if len(counts) else np.nan
        n_unique = int(series.nunique(dropna=True))
        near_constant = bool(dominant >= 0.95 and n_unique > 1)
        original_values = cp11_lookup.loc[canonical.source_record_id, feature].to_numpy()
        exact_consistency = np.array_equal(series.to_numpy(), original_values, equal_nan=True)
        status = "PASS" if missing == infinite == invalid == 0 and exact_consistency else "FAIL"
        add(
            "feature", feature, "feature_integrity", status,
            f"missing={missing}; infinite={infinite}; invalid={invalid}; unique={n_unique}",
            "0 missing/infinite/invalid; exact CP11 equality; 11 groups covered",
            "Feature retained even if constant, near-constant, redundant, or not recommended",
            dtype=str(series.dtype), missing_count=missing, infinite_count=infinite,
            invalid_count=invalid, n_unique=n_unique, dominant_value_fraction=dominant,
            constant_feature=bool(n_unique <= 1), near_constant_feature=near_constant,
            exact_duplicate_of=duplicate_map[feature],
            groups_with_complete_coverage=int(group_coverage[feature]),
        )

    for item in source_inventory:
        add(
            "source_inventory", item["relative_path"], "source_file_inventory", "PASS",
            item["dimensions"], "available and readable", item["role"],
            sha256=item["sha256"], relative_path=item["relative_path"],
        )
    for relative_path, digest in output_hashes.items():
        add(
            "file_hash", relative_path, "output_sha256", "PASS", digest,
            "deterministic SHA-256 recorded", "Hash calculated after output creation",
            sha256=digest, relative_path=relative_path,
        )
    return pd.DataFrame(rows)


def source_inventory_rows() -> list[dict]:
    specs = [
        (SOURCE_284, "csv", "original source", "Original DFT path inventory; authoritative source IDs and targets"),
        (CP11_PATH, "csv", "derived dataset", "Primary Checkpoint 11 descriptor values and record metadata"),
        (CP11_REGISTRY, "csv", "analysis output", "Checkpoint 11 descriptor definitions, units, coverage, and recommendation"),
        (CP11_LEAKAGE, "csv", "analysis output", "Checkpoint 11 predictive/low-fidelity/post-target leakage classes"),
        (CP11_COVERAGE, "csv", "analysis output", "Checkpoint 11 group-wise feature coverage and distributions"),
        (CP4_PREDICTIONS, "csv", "analysis output", "Saved CP4 connected groups and three-fold assignments"),
        (MP_MATCH, "csv", "derived dataset", "Composition-only MP candidates; explicitly not structural matches"),
        (RESULTS / "checkpoint4_xgboost_baseline.py", "script", "analysis code", "Authoritative CP4 feature and grouping workflow"),
        (RESULTS / "checkpoint11_dft_physics_feature_engineering.py", "script", "analysis code", "Authoritative Checkpoint 11 feature-generation workflow"),
        (RESULTS / "Day9_DFT_Physics_Feature_Engineering.md", "report", "analysis output", "Latest validated Checkpoint 11 conclusions and limitations"),
    ]
    rows = []
    for path, kind, source_type, role in specs:
        if not path.exists():
            raise FileNotFoundError(path)
        dimensions = "x".join(map(str, pd.read_csv(path).shape)) if kind == "csv" else kind
        rows.append({
            "relative_path": str(path.relative_to(ROOT)), "dimensions": dimensions,
            "source_type": source_type, "role": role, "sha256": sha256(path),
        })
    return rows


def main() -> None:
    source = read_csv(SOURCE_284)
    cp11 = read_csv(CP11_PATH)
    cp11_registry = read_csv(CP11_REGISTRY)
    cp11_leakage = read_csv(CP11_LEAKAGE)
    cp11_coverage = read_csv(CP11_COVERAGE)
    cp4 = read_csv(CP4_PREDICTIONS)
    mp_matches = read_csv(MP_MATCH)

    assert_unique(source, "source_record_id", "Original 284-row source")
    assert_unique(cp11, "source_record_id", "Checkpoint 11 path table")
    features = [column for column in cp11 if column.startswith("feat_")]
    if len(source) != 284 or len(cp11) != 71 or len(features) != 27:
        raise ValueError("Expected 284 source rows, 71 cathode rows, and 27 features")
    provisional = source[source.auxiliary_barrier_training_status.eq("provisional_cathode_role")]
    if set(provisional.source_record_id) != set(cp11.source_record_id):
        raise ValueError("Checkpoint 11 rows do not exactly match the provisional source subset")
    source_lookup = source.set_index("source_record_id")
    aligned_source = source_lookup.loc[cp11.source_record_id]
    if not np.array_equal(cp11.migration_barrier_eV.to_numpy(), aligned_source.migration_barrier_eV.to_numpy()):
        raise ValueError("Checkpoint 11 target values differ from the original source")
    if cp11_coverage.connected_group.nunique() != 11 or len(cp11_coverage) != 297:
        raise ValueError("Checkpoint 11 group coverage table is inconsistent")

    registry = classify_registry(cp11_registry, cp11_leakage, features)
    structure = build_structure_status(cp11, source, mp_matches)
    path_manifest, group_manifest, _ = build_manifests(cp11, cp4, structure)
    canonical = build_canonical(cp11, path_manifest, structure, features)

    if canonical[features].isna().any().any() or not np.isfinite(canonical[features].to_numpy(float)).all():
        raise ValueError("Canonical feature block has missing or non-finite values")
    if canonical[TARGET_COLUMN].isna().any() or not np.isfinite(canonical[TARGET_COLUMN]).all():
        raise ValueError("Canonical target has missing or non-finite values")
    if any(np.array_equal(canonical[feature].to_numpy(), canonical[TARGET_COLUMN].to_numpy()) for feature in features):
        raise ValueError("A feature column exactly duplicates the target")

    RESULTS.mkdir(parents=True, exist_ok=True)
    canonical.to_csv(MODEL_OUTPUT, index=False)
    registry.to_csv(REGISTRY_OUTPUT, index=False)
    path_manifest.to_csv(PATH_MANIFEST_OUTPUT, index=False)
    group_manifest.to_csv(GROUP_MANIFEST_OUTPUT, index=False)
    structure.to_csv(STRUCTURE_OUTPUT, index=False)

    output_paths = [MODEL_OUTPUT, REGISTRY_OUTPUT, PATH_MANIFEST_OUTPUT, GROUP_MANIFEST_OUTPUT, STRUCTURE_OUTPUT]
    output_hashes = {str(path.relative_to(ROOT)): sha256(path) for path in output_paths}
    inventory = source_inventory_rows()
    quality = build_quality_audit(
        canonical, cp11, registry, path_manifest, group_manifest, structure,
        inventory, output_hashes, features,
    )
    quality.to_csv(QUALITY_OUTPUT, index=False)

    print("canonical", canonical.shape, "features", len(features), "groups", canonical.connected_group.nunique())
    print("registry", registry.shape, "baseline", int(registry.original_cp4_baseline_feature.sum()), "recommended", int(registry.checkpoint11_recommended_18.sum()))
    print("manifests", path_manifest.shape, group_manifest.shape, structure.shape)
    print("quality", quality.shape, quality.status.value_counts().to_dict())
    print("group sizes", canonical.connected_group.value_counts().sort_index().to_dict())
    print("structure tiers", structure.recovery_tier.value_counts().to_dict(), structure.tier_detail.value_counts().to_dict())
    print("exact duplicate features", quality.loc[(quality.audit_scope == "feature") & quality.exact_duplicate_of.fillna("").ne(""), ["subject_id", "exact_duplicate_of"]].to_dict("records"))
    print("near-constant features", quality.loc[(quality.audit_scope == "feature") & quality.near_constant_feature.eq(True), "subject_id"].tolist())
    print("important hashes")
    for item in inventory:
        print(item["relative_path"], item["sha256"])
    for path in [*output_paths, QUALITY_OUTPUT]:
        print("wrote", path.relative_to(ROOT), pd.read_csv(path).shape, sha256(path))


if __name__ == "__main__":
    main()
