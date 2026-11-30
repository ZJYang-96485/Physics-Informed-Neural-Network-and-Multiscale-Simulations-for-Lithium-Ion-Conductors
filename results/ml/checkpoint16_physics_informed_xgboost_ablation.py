#!/usr/bin/env python3
"""Checkpoint 16: controlled physics-informed XGBoost feature ablation.

This script preserves the frozen Checkpoint 12--15 inputs, corrects descriptor
metadata in a new registry, consolidates exact path-level data, and evaluates
prespecified feature blocks with the original grouped validation assignments.
It performs no hyperparameter search and never modifies source artifacts.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import subprocess
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn
import xgboost
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from xgboost import XGBRegressor


ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "results" / "ml"
FIGURES = RESULTS / "figures" / "checkpoint16"

CANONICAL = RESULTS / "dft_cathode_modeling_dataset_v1.csv"
REGISTRY_V1 = RESULTS / "dft_cathode_feature_registry_v1.csv"
GROUPS_V1 = RESULTS / "dft_cathode_group_manifest_v1.csv"
ENDPOINTS = RESULTS / "checkpoint15_endpoint_descriptor_dataset_v1.csv"
REGISTRY_V2 = RESULTS / "checkpoint15_endpoint_descriptor_registry_v2.csv"
AVAILABILITY_V2 = RESULTS / "checkpoint15_feature_availability_matrix.csv"
POPULATION_V2 = RESULTS / "checkpoint15_population_manifest.csv"
ROLES_V2 = RESULTS / "checkpoint15_record_role_review_v2.csv"
CP4_PREDICTIONS = RESULTS / "checkpoint4_cross_validated_predictions.csv"
CP4_SCRIPT = RESULTS / "checkpoint4_xgboost_baseline.py"
CP14_SCRIPT = RESULTS / "checkpoint14_xgboost_readiness_audit.py"
CP15_SCRIPT = RESULTS / "checkpoint15_endpoint_descriptor_engineering.py"
CP12_REPORT = RESULTS / "Day12_XGBoost_Data_Readiness_Audit.md"
CP15_REPORT = RESULTS / "Day13_Endpoint_Structure_Descriptor_Engineering.md"

SCRIPT = Path(__file__).resolve()
TAXONOMY_OUT = RESULTS / "checkpoint16_descriptor_taxonomy_v3.csv"
FEATURE_MANIFEST_OUT = RESULTS / "checkpoint16_feature_set_manifest.csv"
POPULATION_FOLD_OUT = RESULTS / "checkpoint16_population_fold_manifest.csv"
RESULTS_OUT = RESULTS / "checkpoint16_grouped_ablation_results.csv"
PREDICTIONS_OUT = RESULTS / "checkpoint16_oof_predictions.csv"
GROUP_ERRORS_OUT = RESULTS / "checkpoint16_group_error_summary.csv"
HOP_SENSITIVITY_OUT = RESULTS / "checkpoint16_hop_sensitivity.csv"
POPULATION_SENSITIVITY_OUT = RESULTS / "checkpoint16_population_sensitivity.csv"
RUN_MANIFEST_OUT = RESULTS / "checkpoint16_run_manifest.json"
REPORT_OUT = RESULTS / "Day14_Physics_Informed_XGBoost_Ablation.md"

VERSION = "1.0.0"
RANDOM_SEED = 404
ILLINI_BLUE = "#13294B"
ILLINI_ORANGE = "#FF5F05"
ALT_BLUE = "#1D58A7"
LIGHT_BLUE = "#6FA3CF"
GRAY = "#A5A8AA"
DARK_GRAY = "#4A4A4A"
PALE_ORANGE = "#FDBF83"

MODEL_CONFIG = {
    "objective": "reg:squarederror",
    "n_estimators": 120,
    "learning_rate": 0.03,
    "max_depth": 2,
    "min_child_weight": 3,
    "subsample": 0.80,
    "colsample_bytree": 0.80,
    "reg_alpha": 0.10,
    "reg_lambda": 5.0,
    "gamma": 0.0,
    "tree_method": "hist",
    "importance_type": "gain",
    "random_state": RANDOM_SEED,
    "n_jobs": 1,
    "verbosity": 0,
}

MODEL_LABELS = {
    "M0": "Training-fold median",
    "M1": "CP4 17",
    "M2": "CP11 18",
    "M3": "CP12 27",
    "M4": "CP11 + radial",
    "M5": "CP11 + angular",
    "M6": "CP11 + path",
    "M7": "CP11 + combined",
}

RADIAL_COMPACT = [
    "initial_nearest_4_anion_distance_mean_A",
    "change_nearest_4_anion_distance_mean_A",
    "initial_anion_count_within_3p00_A",
    "change_anion_count_within_3p00_A",
    "change_nearest_framework_cation_distance_A",
]
ANGULAR_COMPACT = [
    "initial_anion_pair_cosine_mean",
    "initial_anion_pair_cosine_std",
    "change_anion_pair_cosine_mean",
    "change_anion_pair_cosine_std",
]
PATH_COMPACT = [
    "hop_direction_cosine_mean",
    "hop_direction_cosine_std",
    "hop_direction_max_absolute_cosine",
    "straight_line_path_min_anion_clearance_A",
    "straight_line_path_min_anion_clearance_fraction",
]
ROBUST_AFFECTED_JIDS = {151, 338}
NAVP_IDS = {"Devi2025:110", "Devi2025:488"}

FROZEN_INPUTS = [
    CANONICAL, REGISTRY_V1, GROUPS_V1, ENDPOINTS, REGISTRY_V2,
    AVAILABILITY_V2, POPULATION_V2, ROLES_V2, CP4_PREDICTIONS,
    CP4_SCRIPT, CP14_SCRIPT, CP15_SCRIPT, CP12_REPORT, CP15_REPORT,
]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def git_sha() -> str:
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
    ).strip()


def descriptor_families(endpoint_columns: list[str]) -> dict[str, list[str]]:
    metadata = {
        "canonical_path_id", "source_record_id", "upstream_jid", "mobile_ion",
        "material_formula", "system_name", "connected_group",
    }
    numeric = [column for column in endpoint_columns if column not in metadata]
    diagnostics = [
        c for c in numeric
        if c.startswith("robust_hop_fractional_")
        or c.startswith("robust_hop_cartesian_")
        or c in {
            "original_hop_length_A", "robust_minus_original_hop_A",
            "corrected_hop_sensitivity_flag",
        }
    ]
    angular = [c for c in numeric if "pair_cosine" in c]
    path = [
        c for c in numeric
        if c.startswith("robust_hop_length")
        or c.startswith("hop_direction_cosine")
        or c == "hop_direction_max_absolute_cosine"
        or c.startswith("straight_line_path")
    ]
    radial = [
        c for c in numeric
        if ("anion_distance" in c or "anion_count" in c or "framework_cation_distance" in c)
        and "pair_cosine" not in c
    ]
    families = {
        "new_radial_descriptor": sorted(radial),
        "new_angular_descriptor": sorted(angular),
        "new_path_geometry_descriptor": sorted(path),
        "path_vector_diagnostic": sorted(diagnostics),
    }
    flattened = [item for values in families.values() for item in values]
    if len(flattened) != len(set(flattened)):
        raise ValueError("Endpoint taxonomy families overlap")
    if set(flattened) != set(numeric):
        raise ValueError(
            f"Endpoint taxonomy does not cover calculated fields: "
            f"missing={sorted(set(numeric)-set(flattened))}, "
            f"extra={sorted(set(flattened)-set(numeric))}"
        )
    return families


def corrected_unit(descriptor: str, original_unit: str) -> str:
    if "anion_count_within" in descriptor:
        return "count difference" if descriptor.startswith("change_") else "count"
    if descriptor == "corrected_hop_sensitivity_flag":
        return "boolean"
    if descriptor.startswith("robust_hop_fractional_"):
        return "dimensionless"
    if "cosine" in descriptor or descriptor.endswith("_fraction"):
        return "dimensionless"
    if descriptor.endswith("_A") or descriptor.startswith("robust_hop_cartesian_"):
        return "angstrom"
    return original_unit


def build_taxonomy(registry_v2: pd.DataFrame, endpoints: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, list[str]]]:
    taxonomy = registry_v2.copy()
    families = descriptor_families(endpoints.columns.tolist())
    new_lookup = {
        descriptor: family for family, descriptors in families.items()
        for descriptor in descriptors
    }
    recoverable = {
        "initial_mobile_to_anion_min_distance_A": "initial_anion_distance_1_A",
        "final_mobile_to_anion_min_distance_A": "final_anion_distance_1_A",
        "endpoint_anion_distance_asymmetry_A": "change_nearest_anion_distance_A",
    }
    composition = set(taxonomy.loc[
        taxonomy.descriptor.str.startswith("feat_host_fraction_"), "descriptor"
    ])
    if len(composition) != 14:
        raise ValueError(f"Expected 14 host-fraction descriptors, found {len(composition)}")

    def family_for(descriptor: str) -> str:
        if descriptor in new_lookup:
            return new_lookup[descriptor]
        if descriptor in recoverable:
            return "existing_recoverable_endpoint_descriptor"
        if descriptor in composition:
            return "composition_only_descriptor"
        return "existing_canonical_descriptor"

    taxonomy["registry_version"] = "v3"
    taxonomy["checkpoint16_feature_family"] = taxonomy.descriptor.map(family_for)
    taxonomy["checkpoint15_units_original"] = taxonomy["units"]
    taxonomy["units"] = [
        corrected_unit(descriptor, unit)
        for descriptor, unit in zip(taxonomy.descriptor, taxonomy.units)
    ]
    taxonomy["checkpoint16_units"] = taxonomy["units"]
    taxonomy["superseded_by"] = taxonomy.descriptor.map(recoverable).fillna("")
    taxonomy["superseded_status"] = np.where(
        taxonomy.descriptor.isin(recoverable),
        "superseded; retained for provenance and excluded from Checkpoint 16 models",
        "active or unchanged",
    )
    taxonomy["taxonomy_source"] = "Checkpoint 16 mutually exclusive classification"

    counts = taxonomy.checkpoint16_feature_family.value_counts().to_dict()
    expected = {
        "existing_canonical_descriptor": 26,
        "composition_only_descriptor": 14,
        "existing_recoverable_endpoint_descriptor": 3,
        "new_radial_descriptor": 40,
        "new_angular_descriptor": 40,
        "new_path_geometry_descriptor": 14,
        "path_vector_diagnostic": 9,
    }
    if counts != expected:
        raise ValueError(f"Taxonomy counts disagree with source columns: {counts}")
    count_fields = taxonomy.descriptor.str.contains("anion_count_within", regex=False)
    if int(count_fields.sum()) != 11:
        raise ValueError("Expected 11 anion count/change fields")
    if not taxonomy.loc[count_fields, "checkpoint16_units"].isin(
        ["count", "count difference"]
    ).all():
        raise ValueError("Count-related unit correction failed")
    return taxonomy, families


def load_and_consolidate() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, dict[str, list[str]], dict[str, pd.Series]]:
    canonical = pd.read_csv(CANONICAL)
    endpoints = pd.read_csv(ENDPOINTS)
    registry_v1 = pd.read_csv(REGISTRY_V1)
    registry_v2 = pd.read_csv(REGISTRY_V2)
    group_manifest = pd.read_csv(GROUPS_V1)
    population_manifest = pd.read_csv(POPULATION_V2)
    cp4_predictions = pd.read_csv(CP4_PREDICTIONS)

    if len(canonical) != 71 or not canonical.canonical_path_id.is_unique:
        raise ValueError("Canonical dataset is not 71 unique paths")
    if len(endpoints) != 71 or not endpoints.canonical_path_id.is_unique:
        raise ValueError("Endpoint dataset is not 71 unique paths")
    if set(canonical.canonical_path_id) != set(endpoints.canonical_path_id):
        raise ValueError("Canonical and endpoint path identifiers do not match exactly")
    endpoint_meta = endpoints.set_index("canonical_path_id")
    canonical_meta = canonical.set_index("canonical_path_id")
    for column in ["source_record_id", "mobile_ion", "material_formula", "system_name", "connected_group"]:
        if not canonical_meta[column].astype(str).equals(endpoint_meta[column].astype(str)):
            raise ValueError(f"Endpoint/canonical metadata mismatch in {column}")

    families = descriptor_families(endpoints.columns.tolist())
    endpoint_features = sorted({item for values in families.values() for item in values})
    consolidated = canonical.merge(
        endpoints[["canonical_path_id", "upstream_jid", *endpoint_features]],
        on="canonical_path_id", how="left", validate="one_to_one",
    )
    if len(consolidated) != 71 or consolidated.migration_barrier_eV.isna().any():
        raise ValueError("Dataset consolidation lost targets")
    if not np.array_equal(
        consolidated.migration_barrier_eV.to_numpy(), canonical.migration_barrier_eV.to_numpy()
    ):
        raise ValueError("Target values changed during consolidation")

    for manifest, name in [(group_manifest, "group"), (population_manifest, "population")]:
        check = canonical[["canonical_path_id", "source_record_id", "connected_group", "cp4_threefold_fold", "cp4_logo_heldout_group"]].merge(
            manifest[["canonical_path_id", "source_record_id", "connected_group", "cp4_threefold_fold", "cp4_logo_heldout_group"]],
            on="canonical_path_id", suffixes=("_canonical", "_manifest"), validate="one_to_one",
        )
        for column in ["source_record_id", "connected_group", "cp4_threefold_fold", "cp4_logo_heldout_group"]:
            if not check[f"{column}_canonical"].astype(str).equals(check[f"{column}_manifest"].astype(str)):
                raise ValueError(f"Frozen {name} assignment mismatch in {column}")

    cp4_check = canonical[["source_record_id", "cp4_threefold_fold", "connected_group"]].merge(
        cp4_predictions[["source_record_id", "threefold_fold", "connected_group"]],
        on="source_record_id", suffixes=("_canonical", "_cp4"), validate="one_to_one",
    )
    if not np.array_equal(cp4_check.cp4_threefold_fold.astype(int), cp4_check.threefold_fold.astype(int)):
        raise ValueError("Canonical folds do not match original Checkpoint 4 predictions")
    if not cp4_check.connected_group_canonical.equals(cp4_check.connected_group_cp4):
        raise ValueError("Canonical groups do not match original Checkpoint 4 predictions")
    if not canonical.connected_group.equals(canonical.cp4_logo_heldout_group):
        raise ValueError("LOGO held-out group assignment does not equal connected group")

    roles = population_manifest.set_index("canonical_path_id").loc[
        consolidated.canonical_path_id
    ].reset_index()
    consolidated = consolidated.merge(
        roles[["canonical_path_id", "checkpoint15_role_classification", "population_B_confirmed_cathode"]],
        on="canonical_path_id", how="left", validate="one_to_one",
    )
    masks = {
        "A": pd.Series(True, index=consolidated.index),
        "B": consolidated.population_B_confirmed_cathode.astype(bool),
        "B_sensitivity": consolidated.population_B_confirmed_cathode.astype(bool)
        & ~consolidated.source_record_id.isin(NAVP_IDS),
    }
    expected = {"A": (71, 11), "B": (61, 10), "B_sensitivity": (59, 9)}
    for population, mask in masks.items():
        subset = consolidated.loc[mask]
        observed = (len(subset), subset.connected_group.nunique())
        if observed != expected[population]:
            raise ValueError(f"Population {population} expected {expected[population]}, found {observed}")
        if set(subset.cp4_threefold_fold.astype(int)) != {1, 2, 3}:
            raise ValueError(f"Population {population} lost an original fold")

    taxonomy, _ = build_taxonomy(registry_v2, endpoints)
    return consolidated, taxonomy, registry_v1, population_manifest, families, masks


def define_feature_sets(registry_v1: pd.DataFrame, consolidated: pd.DataFrame) -> dict[str, list[str]]:
    cp4 = registry_v1.loc[
        registry_v1.original_cp4_baseline_feature.astype(bool), "descriptor"
    ].tolist()
    cp11 = registry_v1.loc[
        registry_v1.checkpoint11_recommended_18.astype(bool), "descriptor"
    ].tolist()
    cp12 = [column for column in consolidated.columns if column.startswith("feat_")]
    if (len(cp4), len(cp11), len(cp12)) != (17, 18, 27):
        raise ValueError(f"Unexpected CP feature counts: {len(cp4)}, {len(cp11)}, {len(cp12)}")
    feature_sets = {
        "M0": [],
        "M1": cp4,
        "M2": cp11,
        "M3": cp12,
        "M4": cp11 + RADIAL_COMPACT,
        "M5": cp11 + ANGULAR_COMPACT,
        "M6": cp11 + PATH_COMPACT,
        "M7": cp11 + RADIAL_COMPACT + ANGULAR_COMPACT + PATH_COMPACT,
    }
    expected = {"M0": 0, "M1": 17, "M2": 18, "M3": 27, "M4": 23, "M5": 22, "M6": 23, "M7": 32}
    for model_id, features in feature_sets.items():
        if len(features) != len(set(features)) or len(features) != expected[model_id]:
            raise ValueError(f"Feature set {model_id} count/duplication failure")
        missing = set(features) - set(consolidated.columns)
        if missing:
            raise ValueError(f"Feature set {model_id} missing columns: {sorted(missing)}")
        if features and not np.isfinite(consolidated[features].to_numpy(dtype=float)).all():
            raise ValueError(f"Feature set {model_id} contains missing/non-finite values")
    forbidden_tokens = ["barrier", "source", "record", "group", "formula", "system_name", "bibtex", "paper"]
    for model_id, features in feature_sets.items():
        bad = [f for f in features if any(token in f.lower() for token in forbidden_tokens)]
        if bad:
            raise ValueError(f"Leakage/identifier feature in {model_id}: {bad}")
    return feature_sets


def build_feature_manifest(
    taxonomy: pd.DataFrame,
    feature_sets: dict[str, list[str]],
) -> pd.DataFrame:
    lookup = taxonomy.set_index("descriptor")
    selected = set().union(*[set(v) for v in feature_sets.values()])
    rows = [{
        "model_id": "M0", "model_label": MODEL_LABELS["M0"],
        "feature_order": 0, "descriptor": "__training_fold_median__",
        "feature_family": "reference_baseline", "physical_definition":
        "Median migration barrier calculated only from the current training fold.",
        "units": "eV", "coverage_pct_population_A": 100.0,
        "population_applicability": "A;B;B_sensitivity",
        "known_path_available": True, "composition_only_available": False,
        "selected_for_prespecified_ablation": True,
        "incremental_physics_block": "none", "exclusion_rationale": "",
    }]
    block_lookup = {
        **{f: "radial" for f in RADIAL_COMPACT},
        **{f: "angular" for f in ANGULAR_COMPACT},
        **{f: "path_geometry" for f in PATH_COMPACT},
    }
    for model_id, features in feature_sets.items():
        if model_id == "M0":
            continue
        for order, feature in enumerate(features, start=1):
            row = lookup.loc[feature]
            rows.append({
                "model_id": model_id,
                "model_label": MODEL_LABELS[model_id],
                "feature_order": order,
                "descriptor": feature,
                "feature_family": row.checkpoint16_feature_family,
                "physical_definition": row.checkpoint15_physical_definition,
                "units": row.checkpoint16_units,
                "coverage_pct_population_A": float(row.coverage_pct),
                "population_applicability": "A;B;B_sensitivity",
                "known_path_available": bool(row.task_A_known_path_available),
                "composition_only_available": bool(row.task_B_composition_only_available),
                "selected_for_prespecified_ablation": True,
                "incremental_physics_block": block_lookup.get(feature, "canonical_baseline"),
                "exclusion_rationale": "",
            })

    def exclusion_reason(row: pd.Series) -> str:
        feature = row.descriptor
        if feature in selected:
            return ""
        if row.superseded_by:
            return f"superseded by {row.superseded_by}"
        if bool(row.metadata_not_model_input):
            return "metadata or diagnostic; prohibited as predictor"
        if bool(row.post_target_mechanistic_descriptor):
            return "post-target or transition-state information; prohibited leakage"
        if row.checkpoint16_feature_family == "path_vector_diagnostic":
            return "basis-dependent hop-vector diagnostic; prohibited by protocol"
        if row.checkpoint16_feature_family in {
            "new_radial_descriptor", "new_angular_descriptor", "new_path_geometry_descriptor"
        }:
            return "not in prespecified compact block; excluded to limit redundancy and overfitting"
        if bool(row.unavailable_structural_descriptor):
            return "unavailable for the frozen 71-path modeling workflow"
        return "not selected by the prespecified CP4/CP11/CP12 or compact-block protocol"

    for _, row in taxonomy.loc[~taxonomy.descriptor.isin(selected)].iterrows():
        rows.append({
            "model_id": "EXCLUDED", "model_label": "Not used in Checkpoint 16",
            "feature_order": np.nan, "descriptor": row.descriptor,
            "feature_family": row.checkpoint16_feature_family,
            "physical_definition": row.checkpoint15_physical_definition,
            "units": row.checkpoint16_units,
            "coverage_pct_population_A": float(row.coverage_pct),
            "population_applicability": "none",
            "known_path_available": bool(row.task_A_known_path_available),
            "composition_only_available": bool(row.task_B_composition_only_available),
            "selected_for_prespecified_ablation": False,
            "incremental_physics_block": "excluded",
            "exclusion_rationale": exclusion_reason(row),
        })
    manifest = pd.DataFrame(rows)
    if manifest.loc[manifest.model_id == "EXCLUDED", "exclusion_rationale"].eq("").any():
        raise ValueError("Excluded feature lacks an explicit rationale")
    return manifest


def build_population_fold_manifest(
    consolidated: pd.DataFrame,
    masks: dict[str, pd.Series],
) -> pd.DataFrame:
    labels = {
        "A": "Exploratory battery-material population",
        "B": "Confirmed cathode population",
        "B_sensitivity": "Confirmed cathode population excluding beta-NaVP2O7 pair",
    }
    rows = []
    for population, mask in masks.items():
        subset = consolidated.loc[mask]
        for row in subset.itertuples(index=False):
            rows.append({
                "population": population,
                "population_label": labels[population],
                "population_path_count": len(subset),
                "population_group_count": subset.connected_group.nunique(),
                "canonical_path_id": row.canonical_path_id,
                "source_record_id": row.source_record_id,
                "mobile_ion": row.mobile_ion,
                "checkpoint15_role_classification": row.checkpoint15_role_classification,
                "connected_group": row.connected_group,
                "original_cp4_threefold_fold": int(row.cp4_threefold_fold),
                "original_cp4_logo_heldout_group": row.cp4_logo_heldout_group,
                "original_assignment_preserved": True,
                "robust_hop_affected_record": int(row.upstream_jid) in ROBUST_AFFECTED_JIDS,
                "beta_NaVP2O7_attribution_pair": row.source_record_id in NAVP_IDS,
                "inclusion_reason": (
                    "all 71 exploratory paths retained" if population == "A" else
                    "Checkpoint 15 confirmed_cathode" if population == "B" else
                    "confirmed_cathode with both unresolved beta-NaVP2O7 records excluded"
                ),
            })
    manifest = pd.DataFrame(rows)
    if len(manifest) != 71 + 61 + 59:
        raise ValueError("Population-fold manifest row count failed")
    return manifest


def model_features(
    feature_sets: dict[str, list[str]],
    model_id: str,
    hop_variant: str,
) -> list[str]:
    features = list(feature_sets[model_id])
    if hop_variant == "robust":
        if model_id not in {"M2", "M7"}:
            raise ValueError("Robust hop sensitivity is defined only for M2 and M7")
        if "feat_hop_length_A" not in features:
            raise ValueError("Canonical hop feature is absent from robust sensitivity model")
        features[features.index("feat_hop_length_A")] = "robust_hop_length_A"
    if "feat_hop_length_A" in features and "robust_hop_length_A" in features:
        raise ValueError("Original and robust hop lengths entered the same model")
    return features


def split_iterator(data: pd.DataFrame, protocol: str):
    if protocol == "threefold":
        for fold in sorted(data.cp4_threefold_fold.astype(int).unique()):
            test_mask = data.cp4_threefold_fold.astype(int).eq(fold)
            yield f"fold_{fold}", ~test_mask, test_mask
    elif protocol == "LOGO":
        for group in sorted(data.connected_group.unique()):
            test_mask = data.connected_group.eq(group)
            yield group, ~test_mask, test_mask
    else:
        raise ValueError(f"Unknown protocol {protocol}")


def run_oof_predictions(
    consolidated: pd.DataFrame,
    masks: dict[str, pd.Series],
    feature_sets: dict[str, list[str]],
    model_ids: list[str],
    hop_variant: str,
    run_type: str,
    include_median: bool,
) -> pd.DataFrame:
    rows = []
    for population, mask in masks.items():
        data = consolidated.loc[mask].copy().reset_index(drop=True)
        for protocol in ["threefold", "LOGO"]:
            coverage = {model_id: np.zeros(len(data), dtype=int) for model_id in model_ids}
            if include_median:
                coverage["M0"] = np.zeros(len(data), dtype=int)
            for split_id, train_mask, test_mask in split_iterator(data, protocol):
                train = data.loc[train_mask]
                test = data.loc[test_mask]
                train_groups = set(train.connected_group)
                test_groups = set(test.connected_group)
                if train_groups & test_groups:
                    raise RuntimeError(f"Group leakage in {population}/{protocol}/{split_id}")
                train_median = float(train.migration_barrier_eV.median())
                predictions: dict[str, np.ndarray] = {}
                if include_median:
                    predictions["M0"] = np.full(len(test), train_median)
                for model_id in model_ids:
                    features = model_features(feature_sets, model_id, hop_variant)
                    x_train = train[features].astype(float)
                    x_test = test[features].astype(float)
                    if not np.isfinite(x_train.to_numpy()).all() or not np.isfinite(x_test.to_numpy()).all():
                        raise ValueError(f"Non-finite feature in {population}/{protocol}/{model_id}")
                    model = XGBRegressor(**MODEL_CONFIG)
                    model.fit(x_train, train.migration_barrier_eV.astype(float))
                    predictions[model_id] = model.predict(x_test)
                for model_id, predicted in predictions.items():
                    coverage[model_id][test.index.to_numpy()] += 1
                    for position, (_, record) in enumerate(test.iterrows()):
                        actual = float(record.migration_barrier_eV)
                        prediction = float(predicted[position])
                        rows.append({
                            "run_type": run_type,
                            "hop_length_variant": hop_variant,
                            "population": population,
                            "validation_protocol": protocol,
                            "split_id": split_id,
                            "held_out_groups": ";".join(sorted(test_groups)),
                            "model_id": model_id,
                            "model_label": MODEL_LABELS[model_id],
                            "feature_count": 0 if model_id == "M0" else len(model_features(feature_sets, model_id, hop_variant)),
                            "canonical_path_id": record.canonical_path_id,
                            "source_record_id": record.source_record_id,
                            "upstream_jid": int(record.upstream_jid),
                            "mobile_ion": record.mobile_ion,
                            "connected_group": record.connected_group,
                            "original_cp4_threefold_fold": int(record.cp4_threefold_fold),
                            "actual_barrier_eV": actual,
                            "prediction_eV": prediction,
                            "residual_eV": actual - prediction,
                            "absolute_error_eV": abs(actual - prediction),
                            "squared_error_eV2": (actual - prediction) ** 2,
                            "training_fold_median_eV": train_median,
                            "n_train": len(train),
                            "n_test": len(test),
                            "n_train_groups": len(train_groups),
                            "n_test_groups": len(test_groups),
                            "affected_by_robust_hop_correction": int(record.upstream_jid) in ROBUST_AFFECTED_JIDS,
                            "beta_NaVP2O7_attribution_pair": record.source_record_id in NAVP_IDS,
                        })
            for model_id, counts in coverage.items():
                if not np.array_equal(counts, np.ones(len(data), dtype=int)):
                    raise RuntimeError(f"OOF coverage failure: {population}/{protocol}/{model_id}")
    return pd.DataFrame(rows)


def metric_values(frame: pd.DataFrame) -> dict[str, float]:
    actual = frame.actual_barrier_eV.to_numpy(dtype=float)
    predicted = frame.prediction_eV.to_numpy(dtype=float)
    result = {
        "mae_eV": float(mean_absolute_error(actual, predicted)),
        "rmse_eV": float(np.sqrt(mean_squared_error(actual, predicted))),
        "r2": np.nan,
    }
    if len(actual) >= 2 and not np.isclose(np.var(actual), 0.0):
        result["r2"] = float(r2_score(actual, predicted))
    return result


def group_mae_series(frame: pd.DataFrame) -> pd.Series:
    return frame.groupby("connected_group", sort=True).absolute_error_eV.mean()


def baseline_frame(predictions: pd.DataFrame, population: str, protocol: str, split_id: str | None = None) -> pd.DataFrame:
    base = predictions[
        predictions.population.eq(population)
        & predictions.validation_protocol.eq(protocol)
        & predictions.model_id.eq("M0")
        & predictions.run_type.eq("primary_ablation")
    ]
    if split_id is not None:
        base = base[base.split_id.eq(split_id)]
    return base


def summary_row(
    frame: pd.DataFrame,
    baseline: pd.DataFrame,
    aggregation_level: str,
    split_id: str,
) -> dict:
    metrics = metric_values(frame)
    baseline_metrics = metric_values(baseline)
    group_errors = group_mae_series(frame)
    baseline_group_errors = group_mae_series(baseline)
    if set(group_errors.index) != set(baseline_group_errors.index):
        raise ValueError("Model/baseline group mismatch")
    improvement = baseline_metrics["mae_eV"] - metrics["mae_eV"]
    return {
        "run_type": frame.run_type.iloc[0],
        "hop_length_variant": frame.hop_length_variant.iloc[0],
        "population": frame.population.iloc[0],
        "validation_protocol": frame.validation_protocol.iloc[0],
        "aggregation_level": aggregation_level,
        "split_id": split_id,
        "model_id": frame.model_id.iloc[0],
        "model_label": frame.model_label.iloc[0],
        "feature_count": int(frame.feature_count.iloc[0]),
        "n_paths": len(frame),
        "n_groups": frame.connected_group.nunique(),
        **metrics,
        "training_fold_median_mae_eV": baseline_metrics["mae_eV"],
        "mae_improvement_vs_median_eV": improvement,
        "mae_improvement_vs_median_pct": 100 * improvement / baseline_metrics["mae_eV"] if baseline_metrics["mae_eV"] else np.nan,
        "group_balanced_mae_eV": float(group_errors.mean()),
        "median_group_mae_eV": float(group_errors.median()),
        "max_group_mae_eV": float(group_errors.max()),
        "training_fold_median_group_balanced_mae_eV": float(baseline_group_errors.mean()),
        "group_balanced_mae_improvement_eV": float(baseline_group_errors.mean() - group_errors.mean()),
        "groups_worse_than_median_count": int((group_errors > baseline_group_errors).sum()),
    }


def summarize_primary(predictions: pd.DataFrame) -> pd.DataFrame:
    primary = predictions[predictions.run_type.eq("primary_ablation")]
    rows = []
    keys = ["population", "validation_protocol", "model_id"]
    for (population, protocol, model_id), frame in primary.groupby(keys, sort=False):
        baseline = baseline_frame(predictions, population, protocol)
        rows.append(summary_row(frame, baseline, "overall", "ALL"))
        if protocol == "threefold":
            for split_id, split_frame in frame.groupby("split_id", sort=True):
                split_baseline = baseline_frame(predictions, population, protocol, split_id)
                rows.append(summary_row(split_frame, split_baseline, "fold", split_id))
    result = pd.DataFrame(rows)
    expected_overall = 3 * 2 * 8
    if len(result[result.aggregation_level.eq("overall")]) != expected_overall:
        raise ValueError("Primary summary row count failed")
    return result


def group_error_summary(predictions: pd.DataFrame) -> pd.DataFrame:
    primary = predictions[predictions.run_type.eq("primary_ablation")]
    rows = []
    for (population, protocol, model_id), frame in primary.groupby(
        ["population", "validation_protocol", "model_id"], sort=False
    ):
        baseline = baseline_frame(predictions, population, protocol)
        for group, group_frame in frame.groupby("connected_group", sort=True):
            base_group = baseline[baseline.connected_group.eq(group)]
            metrics = metric_values(group_frame)
            base_metrics = metric_values(base_group)
            rows.append({
                "population": population,
                "validation_protocol": protocol,
                "model_id": model_id,
                "model_label": frame.model_label.iloc[0],
                "scope_type": "connected_group",
                "connected_group": group,
                "n_paths": len(group_frame),
                **metrics,
                "median_baseline_mae_eV": base_metrics["mae_eV"],
                "mae_improvement_vs_median_eV": base_metrics["mae_eV"] - metrics["mae_eV"],
                "xgboost_worse_than_median": bool(
                    model_id != "M0" and metrics["mae_eV"] > base_metrics["mae_eV"]
                ),
                "interpretation_note": "Held-out connected-group error; no group leakage.",
            })
        non_dominant = frame[~frame.connected_group.eq("A-C01")]
        non_dominant_base = baseline[~baseline.connected_group.eq("A-C01")]
        if not non_dominant.empty:
            metrics = metric_values(non_dominant)
            base_metrics = metric_values(non_dominant_base)
            rows.append({
                "population": population,
                "validation_protocol": protocol,
                "model_id": model_id,
                "model_label": frame.model_label.iloc[0],
                "scope_type": "non_A-C01_pooled",
                "connected_group": "NON_A-C01_POOLED",
                "n_paths": len(non_dominant),
                **metrics,
                "median_baseline_mae_eV": base_metrics["mae_eV"],
                "mae_improvement_vs_median_eV": base_metrics["mae_eV"] - metrics["mae_eV"],
                "xgboost_worse_than_median": bool(
                    model_id != "M0" and metrics["mae_eV"] > base_metrics["mae_eV"]
                ),
                "interpretation_note": "Pooled paths outside A-C01; A-C01 may still be present in training under the original validation split.",
            })
    return pd.DataFrame(rows)


def summarize_hop_sensitivity(predictions: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for population in ["A", "B", "B_sensitivity"]:
        for protocol in ["threefold", "LOGO"]:
            baseline = baseline_frame(predictions, population, protocol)
            baseline_metrics = metric_values(baseline)
            baseline_group = group_mae_series(baseline)
            for model_id in ["M2", "M7"]:
                variants = {}
                for variant in ["canonical", "robust"]:
                    run_type = "primary_ablation" if variant == "canonical" else "hop_sensitivity"
                    frame = predictions[
                        predictions.population.eq(population)
                        & predictions.validation_protocol.eq(protocol)
                        & predictions.model_id.eq(model_id)
                        & predictions.hop_length_variant.eq(variant)
                        & predictions.run_type.eq(run_type)
                    ]
                    variants[variant] = {
                        **metric_values(frame),
                        "group_balanced_mae_eV": float(group_mae_series(frame).mean()),
                        "groups_worse_than_median": int((group_mae_series(frame) > baseline_group).sum()),
                    }
                rows.append({
                    "population": population,
                    "validation_protocol": protocol,
                    "model_id": model_id,
                    "model_label": MODEL_LABELS[model_id],
                    "n_paths": len(baseline),
                    "n_groups": baseline.connected_group.nunique(),
                    "affected_records_present": int(baseline.drop_duplicates("canonical_path_id").affected_by_robust_hop_correction.sum()),
                    "affected_jids_present": ";".join(map(str, sorted(baseline.loc[baseline.affected_by_robust_hop_correction, "upstream_jid"].unique()))),
                    "canonical_hop_mae_eV": variants["canonical"]["mae_eV"],
                    "robust_hop_mae_eV": variants["robust"]["mae_eV"],
                    "robust_minus_canonical_mae_eV": variants["robust"]["mae_eV"] - variants["canonical"]["mae_eV"],
                    "canonical_hop_rmse_eV": variants["canonical"]["rmse_eV"],
                    "robust_hop_rmse_eV": variants["robust"]["rmse_eV"],
                    "robust_minus_canonical_rmse_eV": variants["robust"]["rmse_eV"] - variants["canonical"]["rmse_eV"],
                    "canonical_group_balanced_mae_eV": variants["canonical"]["group_balanced_mae_eV"],
                    "robust_group_balanced_mae_eV": variants["robust"]["group_balanced_mae_eV"],
                    "robust_minus_canonical_group_balanced_mae_eV": variants["robust"]["group_balanced_mae_eV"] - variants["canonical"]["group_balanced_mae_eV"],
                    "median_baseline_mae_eV": baseline_metrics["mae_eV"],
                    "canonical_improvement_vs_median_eV": baseline_metrics["mae_eV"] - variants["canonical"]["mae_eV"],
                    "robust_improvement_vs_median_eV": baseline_metrics["mae_eV"] - variants["robust"]["mae_eV"],
                    "canonical_groups_worse_than_median": variants["canonical"]["groups_worse_than_median"],
                    "robust_groups_worse_than_median": variants["robust"]["groups_worse_than_median"],
                })
    result = pd.DataFrame(rows)
    if len(result) != 12:
        raise ValueError("Hop sensitivity summary row count failed")
    return result


def summarize_population_sensitivity(
    overall_results: pd.DataFrame,
    group_errors: pd.DataFrame,
) -> pd.DataFrame:
    overall = overall_results[overall_results.aggregation_level.eq("overall")].copy()
    per_group = group_errors[group_errors.scope_type.eq("connected_group")]
    rows = []
    comparisons = [
        ("A_vs_B", "A", "B", "exploratory versus confirmed cathode"),
        ("B_vs_B_sensitivity", "B", "B_sensitivity", "beta-NaVP2O7 pair removed together"),
    ]
    for comparison_id, left, right, description in comparisons:
        for protocol in ["threefold", "LOGO"]:
            for model_id in MODEL_LABELS:
                left_row = overall[
                    overall.population.eq(left) & overall.validation_protocol.eq(protocol)
                    & overall.model_id.eq(model_id)
                ].iloc[0]
                right_row = overall[
                    overall.population.eq(right) & overall.validation_protocol.eq(protocol)
                    & overall.model_id.eq(model_id)
                ].iloc[0]
                left_groups = per_group[
                    per_group.population.eq(left) & per_group.validation_protocol.eq(protocol)
                    & per_group.model_id.eq(model_id)
                ].mae_eV
                right_groups = per_group[
                    per_group.population.eq(right) & per_group.validation_protocol.eq(protocol)
                    & per_group.model_id.eq(model_id)
                ].mae_eV
                rows.append({
                    "comparison_id": comparison_id,
                    "comparison_description": description,
                    "validation_protocol": protocol,
                    "model_id": model_id,
                    "model_label": MODEL_LABELS[model_id],
                    "left_population": left,
                    "right_population": right,
                    "left_n_paths": int(left_row.n_paths),
                    "right_n_paths": int(right_row.n_paths),
                    "left_n_groups": int(left_row.n_groups),
                    "right_n_groups": int(right_row.n_groups),
                    "left_mae_eV": left_row.mae_eV,
                    "right_mae_eV": right_row.mae_eV,
                    "right_minus_left_mae_eV": right_row.mae_eV - left_row.mae_eV,
                    "left_rmse_eV": left_row.rmse_eV,
                    "right_rmse_eV": right_row.rmse_eV,
                    "right_minus_left_rmse_eV": right_row.rmse_eV - left_row.rmse_eV,
                    "left_group_balanced_mae_eV": left_row.group_balanced_mae_eV,
                    "right_group_balanced_mae_eV": right_row.group_balanced_mae_eV,
                    "right_minus_left_group_balanced_mae_eV": right_row.group_balanced_mae_eV - left_row.group_balanced_mae_eV,
                    "left_improvement_vs_median_eV": left_row.mae_improvement_vs_median_eV,
                    "right_improvement_vs_median_eV": right_row.mae_improvement_vs_median_eV,
                    "right_minus_left_improvement_eV": right_row.mae_improvement_vs_median_eV - left_row.mae_improvement_vs_median_eV,
                    "left_group_mae_median_eV": float(left_groups.median()),
                    "right_group_mae_median_eV": float(right_groups.median()),
                    "left_group_mae_std_eV": float(left_groups.std(ddof=0)),
                    "right_group_mae_std_eV": float(right_groups.std(ddof=0)),
                    "left_group_mae_max_eV": float(left_groups.max()),
                    "right_group_mae_max_eV": float(right_groups.max()),
                })
    result = pd.DataFrame(rows)
    if len(result) != 32:
        raise ValueError("Population sensitivity summary row count failed")
    return result


def setup_style() -> None:
    plt.style.use("default")
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 8,
        "axes.titlesize": 9.5, "axes.labelsize": 8,
        "xtick.labelsize": 7, "ytick.labelsize": 7,
        "legend.fontsize": 7, "axes.edgecolor": DARK_GRAY,
        "axes.linewidth": 0.7, "grid.color": "#E5E5E5",
        "grid.linewidth": 0.6, "savefig.dpi": 300,
        "pdf.fonttype": 42, "svg.fonttype": "none", "svg.hashsalt": "checkpoint16",
    })


def save_figure(fig: plt.Figure, base_name: str) -> dict[str, str]:
    FIGURES.mkdir(parents=True, exist_ok=True)
    paths = {ext: FIGURES / f"{base_name}.{ext}" for ext in ["png", "pdf", "svg"]}
    fig.savefig(paths["png"], dpi=300, facecolor="white", bbox_inches=None, pad_inches=0, metadata={"Software": SCRIPT.name})
    fig.savefig(paths["pdf"], facecolor="white", bbox_inches=None, pad_inches=0, metadata={"Creator": SCRIPT.name, "CreationDate": None, "ModDate": None})
    fig.savefig(paths["svg"], facecolor="white", bbox_inches=None, pad_inches=0, metadata={"Creator": SCRIPT.name, "Date": None})
    plt.close(fig)
    return {ext: sha256(path) for ext, path in paths.items()}


def make_figures(results: pd.DataFrame, group_errors: pd.DataFrame, population_sensitivity: pd.DataFrame) -> list[dict]:
    setup_style()
    overall = results[results.aggregation_level.eq("overall")]
    records = []
    populations = ["A", "B", "B_sensitivity"]
    population_titles = ["A: exploratory (n=71)", "B: confirmed cathode (n=61)", "B sensitivity (n=59)"]
    colors = {"threefold": ILLINI_BLUE, "LOGO": ILLINI_ORANGE}

    fig, axes = plt.subplots(1, 3, figsize=(6.75, 2.85), sharey=True)
    x = np.arange(8)
    width = 0.36
    for ax, population, title in zip(axes, populations, population_titles):
        subset = overall[overall.population.eq(population)]
        for offset, protocol in [(-width / 2, "threefold"), (width / 2, "LOGO")]:
            values = [subset[(subset.validation_protocol == protocol) & (subset.model_id == m)].mae_eV.iloc[0] for m in MODEL_LABELS]
            ax.bar(x + offset, values, width, color=colors[protocol], label=protocol)
        ax.set_title(title, color=ILLINI_BLUE, fontweight="bold")
        ax.set_xticks(x, list(MODEL_LABELS), rotation=0)
        ax.set_xlabel("Feature configuration")
    axes[0].set_ylabel("Pooled MAE (eV)")
    axes[-1].legend(frameon=False, loc="upper right")
    fig.suptitle("Grouped feature ablation", color=ILLINI_BLUE, fontsize=11, fontweight="bold", y=0.98)
    fig.text(0.5, 0.02, "Lower is better; all XGBoost models use the fixed Checkpoint 4 configuration.", ha="center", fontsize=6.8, color=DARK_GRAY)
    fig.subplots_adjust(left=0.09, right=0.99, bottom=0.20, top=0.80, wspace=0.16)
    hashes = save_figure(fig, "Figure_01_Model_Ablation_MAE")
    records.append({"figure": 1, "base": "Figure_01_Model_Ablation_MAE", **hashes})

    fig, axes = plt.subplots(1, 3, figsize=(6.75, 2.85), sharey=True)
    for ax, population, title in zip(axes, populations, population_titles):
        subset = overall[overall.population.eq(population)]
        for protocol in ["threefold", "LOGO"]:
            values = [subset[(subset.validation_protocol == protocol) & (subset.model_id == m)].group_balanced_mae_eV.iloc[0] for m in MODEL_LABELS]
            ax.plot(x, values, marker="o", markersize=3.5, linewidth=1.4, color=colors[protocol], label=protocol)
        ax.set_title(title, color=ILLINI_BLUE, fontweight="bold")
        ax.set_xticks(x, list(MODEL_LABELS))
        ax.set_xlabel("Feature configuration")
    axes[0].set_ylabel("Group-balanced MAE (eV)")
    axes[-1].legend(frameon=False)
    fig.suptitle("Performance after equal weighting of connected groups", color=ILLINI_BLUE, fontsize=11, fontweight="bold", y=0.98)
    fig.text(0.5, 0.02, "Each connected group contributes equally, regardless of its number of migration paths.", ha="center", fontsize=6.8, color=DARK_GRAY)
    fig.subplots_adjust(left=0.09, right=0.99, bottom=0.20, top=0.80, wspace=0.16)
    hashes = save_figure(fig, "Figure_02_Group_Balanced_Performance")
    records.append({"figure": 2, "base": "Figure_02_Group_Balanced_Performance", **hashes})

    figure3 = group_errors[
        group_errors.population.eq("B") & group_errors.validation_protocol.eq("LOGO")
        & group_errors.scope_type.eq("connected_group") & group_errors.model_id.isin(["M0", "M2", "M7"])
    ]
    groups = sorted(figure3.connected_group.unique())
    fig, ax = plt.subplots(figsize=(6.75, 3.25))
    width = 0.25
    for offset, model_id, color in [(-width, "M0", GRAY), (0, "M2", ILLINI_BLUE), (width, "M7", ILLINI_ORANGE)]:
        values = [figure3[(figure3.connected_group == g) & (figure3.model_id == model_id)].mae_eV.iloc[0] for g in groups]
        ax.bar(np.arange(len(groups)) + offset, values, width, color=color, label=f"{model_id}: {MODEL_LABELS[model_id]}")
    ax.set_xticks(np.arange(len(groups)), groups, rotation=35, ha="right")
    ax.set(xlabel="Held-out connected group", ylabel="LOGO MAE (eV)")
    ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.02))
    ax.set_title("Confirmed-cathode errors vary strongly by held-out framework group", color=ILLINI_BLUE, fontweight="bold", pad=24)
    fig.text(0.5, 0.02, "Population B; each group is predicted only by models trained on the other connected groups.", ha="center", fontsize=6.8, color=DARK_GRAY)
    fig.subplots_adjust(left=0.10, right=0.99, bottom=0.23, top=0.79)
    hashes = save_figure(fig, "Figure_03_Groupwise_MAE_Comparison")
    records.append({"figure": 3, "base": "Figure_03_Groupwise_MAE_Comparison", **hashes})

    fig, axes = plt.subplots(1, 3, figsize=(6.75, 2.95), sharey=True)
    block_models = ["M4", "M5", "M6", "M7"]
    for ax, population, title in zip(axes, populations, population_titles):
        subset = overall[overall.population.eq(population)]
        for offset, protocol in [(-width / 2, "threefold"), (width / 2, "LOGO")]:
            base_mae = subset[(subset.validation_protocol == protocol) & (subset.model_id == "M2")].mae_eV.iloc[0]
            values = [base_mae - subset[(subset.validation_protocol == protocol) & (subset.model_id == m)].mae_eV.iloc[0] for m in block_models]
            ax.bar(np.arange(4) + offset, values, width, color=colors[protocol], label=protocol)
        ax.axhline(0, color=DARK_GRAY, linewidth=0.8)
        ax.set_title(title, color=ILLINI_BLUE, fontweight="bold")
        ax.set_xticks(np.arange(4), block_models)
        ax.set_xlabel("Added physics block")
    axes[0].set_ylabel("MAE improvement over M2 (eV)")
    axes[-1].legend(frameon=False)
    fig.suptitle("Contribution of compact endpoint and path descriptors", color=ILLINI_BLUE, fontsize=11, fontweight="bold", y=0.98)
    fig.text(0.5, 0.02, "Positive values improve on CP11; negative values worsen error.", ha="center", fontsize=6.8, color=DARK_GRAY)
    fig.subplots_adjust(left=0.10, right=0.99, bottom=0.20, top=0.80, wspace=0.16)
    hashes = save_figure(fig, "Figure_04_Physics_Block_Contribution")
    records.append({"figure": 4, "base": "Figure_04_Physics_Block_Contribution", **hashes})

    fig, axes = plt.subplots(1, 2, figsize=(6.75, 3.05), sharey=True)
    for ax, protocol in zip(axes, ["threefold", "LOGO"]):
        subset = overall[overall.validation_protocol.eq(protocol) & overall.model_id.isin(["M2", "M7"])]
        for model_id, color, marker in [("M2", ILLINI_BLUE, "o"), ("M7", ILLINI_ORANGE, "s")]:
            values = [subset[(subset.population == p) & (subset.model_id == model_id)].group_balanced_mae_eV.iloc[0] for p in populations]
            ax.plot(np.arange(3), values, marker=marker, linewidth=1.7, color=color, label=f"{model_id}: {MODEL_LABELS[model_id]}")
        ax.set_xticks(np.arange(3), ["A\n71 paths", "B\n61 paths", "B sens.\n59 paths"])
        ax.set_title(protocol, color=ILLINI_BLUE, fontweight="bold")
        ax.set_xlabel("Modeling population")
    axes[0].set_ylabel("Group-balanced MAE (eV)")
    axes[1].legend(frameon=False, loc="upper left")
    fig.suptitle("Population sensitivity of CP11 and combined physics models", color=ILLINI_BLUE, fontsize=11, fontweight="bold", y=0.98)
    fig.text(0.5, 0.02, "Population B sensitivity removes both unresolved beta-NaVP2O7 paths together.", ha="center", fontsize=6.8, color=DARK_GRAY)
    fig.subplots_adjust(left=0.10, right=0.99, bottom=0.22, top=0.80, wspace=0.18)
    hashes = save_figure(fig, "Figure_05_Population_Sensitivity")
    records.append({"figure": 5, "base": "Figure_05_Population_Sensitivity", **hashes})
    return records


def markdown_metric_table(overall: pd.DataFrame, population: str, protocol: str) -> str:
    subset = overall[
        overall.population.eq(population) & overall.validation_protocol.eq(protocol)
    ][[
        "model_id", "model_label", "mae_eV", "rmse_eV", "r2",
        "group_balanced_mae_eV", "mae_improvement_vs_median_eV",
        "mae_improvement_vs_median_pct", "groups_worse_than_median_count",
    ]].copy()
    subset.columns = [
        "Model", "Feature set", "MAE (eV)", "RMSE (eV)", "R2",
        "Group-balanced MAE (eV)", "MAE improvement (eV)",
        "MAE improvement (%)", "Groups worse than median",
    ]
    return subset.to_markdown(index=False, floatfmt=".3f")


def write_report(
    taxonomy: pd.DataFrame,
    feature_sets: dict[str, list[str]],
    population_fold: pd.DataFrame,
    results: pd.DataFrame,
    predictions: pd.DataFrame,
    group_errors: pd.DataFrame,
    hop_sensitivity: pd.DataFrame,
    population_sensitivity: pd.DataFrame,
    input_hashes: dict[Path, str],
) -> None:
    overall = results[results.aggregation_level.eq("overall")]
    base_models = overall[~overall.model_id.eq("M0")]
    best_rows = base_models.loc[
        base_models.groupby(["population", "validation_protocol"]).mae_eV.idxmin()
    ].sort_values(["population", "validation_protocol"])
    best_lines = []
    for row in best_rows.itertuples(index=False):
        direction = "better" if row.mae_improvement_vs_median_eV > 0 else "worse"
        best_lines.append(
            f"- Population {row.population}, {row.validation_protocol}: **{row.model_id}** "
            f"MAE {row.mae_eV:.3f} eV and group-balanced MAE {row.group_balanced_mae_eV:.3f} eV; "
            f"{abs(row.mae_improvement_vs_median_eV):.3f} eV {direction} than the training-fold median."
        )

    block_rows = overall[
        overall.model_id.isin(["M2", "M4", "M5", "M6", "M7"])
    ].copy()
    block_summary = block_rows[[
        "population", "validation_protocol", "model_id", "mae_eV",
        "group_balanced_mae_eV", "mae_improvement_vs_median_eV",
    ]].sort_values(["population", "validation_protocol", "model_id"])

    confirmed_logo = overall[
        overall.population.eq("B") & overall.validation_protocol.eq("LOGO")
        & overall.model_id.isin(["M0", "M2", "M7"])
    ][["model_id", "mae_eV", "group_balanced_mae_eV", "rmse_eV", "mae_improvement_vs_median_eV"]]
    confirmed_logo.columns = ["Model", "MAE (eV)", "Group-balanced MAE (eV)", "RMSE (eV)", "Improvement vs median (eV)"]

    dominant = group_errors[
        group_errors.population.eq("B") & group_errors.validation_protocol.eq("LOGO")
        & group_errors.model_id.isin(["M0", "M2", "M7"])
        & group_errors.connected_group.isin(["A-C01", "NON_A-C01_POOLED"])
    ][["model_id", "connected_group", "n_paths", "mae_eV", "median_baseline_mae_eV", "mae_improvement_vs_median_eV"]]
    dominant.columns = ["Model", "Scope", "Paths", "MAE (eV)", "Median MAE (eV)", "Improvement (eV)"]

    largest = predictions[
        predictions.run_type.eq("primary_ablation")
        & predictions.population.eq("B")
        & predictions.validation_protocol.eq("LOGO")
        & predictions.model_id.eq("M7")
    ].nlargest(10, "absolute_error_eV")[[
        "source_record_id", "connected_group", "mobile_ion", "actual_barrier_eV",
        "prediction_eV", "absolute_error_eV",
    ]]
    largest.columns = ["Record", "Group", "Ion", "Actual (eV)", "Predicted (eV)", "Absolute error (eV)"]

    hop_view = hop_sensitivity[[
        "population", "validation_protocol", "model_id", "affected_records_present",
        "canonical_hop_mae_eV", "robust_hop_mae_eV",
        "robust_minus_canonical_mae_eV",
        "robust_minus_canonical_group_balanced_mae_eV",
    ]].copy()
    hop_view.columns = [
        "Population", "Protocol", "Model", "Affected paths",
        "Canonical-hop MAE", "Robust-hop MAE", "MAE change",
        "Group-balanced MAE change",
    ]
    population_view = population_sensitivity[
        population_sensitivity.model_id.isin(["M2", "M7"])
    ][[
        "comparison_id", "validation_protocol", "model_id",
        "left_mae_eV", "right_mae_eV", "right_minus_left_mae_eV",
        "left_group_balanced_mae_eV", "right_group_balanced_mae_eV",
        "right_minus_left_group_balanced_mae_eV",
        "right_minus_left_improvement_eV",
    ]].copy()
    population_view.columns = [
        "Comparison", "Protocol", "Model", "Left MAE", "Right MAE", "MAE change",
        "Left group-balanced MAE", "Right group-balanced MAE",
        "Group-balanced change", "Change in improvement vs median",
    ]

    physics_logo = block_summary[block_summary.validation_protocol.eq("LOGO")]
    m2_lookup = physics_logo[physics_logo.model_id.eq("M2")].set_index("population")
    m7_lookup = physics_logo[physics_logo.model_id.eq("M7")].set_index("population")
    all_logo_improve = all(
        m7_lookup.loc[p, "mae_eV"] < m2_lookup.loc[p, "mae_eV"]
        and m7_lookup.loc[p, "group_balanced_mae_eV"] < m2_lookup.loc[p, "group_balanced_mae_eV"]
        for p in ["A", "B", "B_sensitivity"]
    )
    recommendation = (
        "Proceed to a narrowly scoped repeated-source validation and acquire more independent cathode frameworks before increasing model complexity. The combined block improved both pooled and group-balanced LOGO error across all three populations, but 9-11 groups remain too few for a strong generalization claim."
        if all_logo_improve else
        "Prioritize additional independent cathode frameworks and validated path/transition-state descriptors before increasing model complexity. The combined endpoint block did not consistently improve pooled and group-balanced LOGO error across all populations."
    )

    taxonomy_counts = taxonomy.checkpoint16_feature_family.value_counts().rename_axis("Family").reset_index(name="Count")
    lines = [
        "# Checkpoint 16 - Physics-Informed XGBoost Feature Ablation and Generalization Assessment", "",
        "## 1. Executive summary", "",
        "Checkpoint 16 completed the prespecified feature-ablation experiment without hyperparameter tuning. All frozen inputs remained unchanged, all 71 canonical paths matched exact endpoint descriptors one-to-one, and the original connected groups and three-fold assignments were preserved.", "",
        *best_lines, "",
        "The results distinguish pooled path accuracy from group-balanced and leave-one-group-out performance. A lower three-fold MAE alone is not treated as evidence of transfer to an unfamiliar framework family.", "",
        "## 2. Scientific objective", "",
        "The experiment asks whether compact endpoint radial, angular, and straight-line path-geometry descriptors add predictive information beyond CP11 composition, mobile-ion, density, volume, and hop-length features when entire connected material groups are held out.", "",
        "## 3. Input data and integrity verification", "",
        "The canonical and endpoint tables each contain 71 unique `canonical_path_id` values with a complete one-to-one match. Targets, connected groups, original three-fold identifiers, and LOGO groups were verified against the frozen canonical/group manifests and the original Checkpoint 4 predictions. Every selected predictor is finite; no imputation or scaling was applied.", "",
        "The modeling populations are A = 71 paths/11 groups, B = 61 confirmed-cathode paths/10 groups, and B-sensitivity = 59 paths/9 groups after removing both unresolved beta-NaVP2O7 records together.", "",
        "## 4. Corrected descriptor taxonomy", "",
        taxonomy_counts.to_markdown(index=False), "",
        "The v3 taxonomy assigns mutually exclusive radial, angular, path, and diagnostic families; corrects 11 count/change units; and records replacements for the three superseded endpoint descriptors. No Checkpoint 15 values were changed.", "",
        "## 5. Feature-block physical rationale", "",
        "- **M4 radial:** stable-site anion distances, coordination counts, and cation-distance changes.",
        "- **M5 angular:** rotation-invariant organization of the six nearest anion bonds.",
        "- **M6 path:** hop-direction alignment and straight-line anion clearance. Clearance is a geometric proxy, not a true migration bottleneck.",
        "- **M7 combined:** all 14 compact descriptors added to CP11 to test complementary information without fitting all 94 prospective endpoint fields.", "",
        "## 6. Model configuration", "",
        f"All XGBoost models use the frozen Checkpoint 4 configuration: `{json.dumps(MODEL_CONFIG, sort_keys=True)}`. Python `{platform.python_version()}`, XGBoost `{xgboost.__version__}`, scikit-learn `{sklearn.__version__}`. No search, early stopping, target-based feature selection, or full-dataset correlation filtering was used.", "",
        "## 7. Validation design", "",
        "Three-fold evaluation uses the exact stored Checkpoint 4 fold identifiers after population filtering. LOGO holds out each original connected group in turn. The median reference is recalculated from each training fold only. Group-balanced MAE averages connected-group MAEs without weighting by path count.", "",
        "## 8. Population definitions", "",
        "Population A is exploratory and includes candidate/ambiguous records. Population B supports the narrower confirmed-cathode analysis. Population B-sensitivity removes both beta-NaVP2O7 records as an attribution sensitivity, without swapping or averaging their labels.", "",
        "## 9. Original three-fold results", "",
        "### Population A", "", markdown_metric_table(overall, "A", "threefold"), "",
        "### Population B", "", markdown_metric_table(overall, "B", "threefold"), "",
        "### Population B-sensitivity", "", markdown_metric_table(overall, "B_sensitivity", "threefold"), "",
        "Three-fold results measure transfer across the fixed connected-group partition. They do not measure composition-only screening because endpoint/path descriptors require an enumerated path and exact endpoints.", "",
        "## 10. Leave-one-group-out results", "",
        "### Population A", "", markdown_metric_table(overall, "A", "LOGO"), "",
        "### Population B", "", markdown_metric_table(overall, "B", "LOGO"), "",
        "### Population B-sensitivity", "", markdown_metric_table(overall, "B_sensitivity", "LOGO"), "",
        "LOGO is the stricter assessment of unfamiliar connected groups. Improvements that appear only in three-fold pooled MAE are not interpreted as reliable framework-level generalization.", "",
        "## 11. Group-level diagnostics", "",
        "Confirmed-cathode LOGO comparison:", "", confirmed_logo.to_markdown(index=False, floatfmt=".3f"), "",
        "A-C01 and remaining-path diagnostics:", "", dominant.to_markdown(index=False, floatfmt=".3f"), "",
        "The `NON_A-C01_POOLED` rows exclude A-C01 only from evaluation. A-C01 may still be present in training under the original cross-validation procedure; these rows are not models trained without A-C01.", "",
        "Largest Population B LOGO M7 errors:", "", largest.to_markdown(index=False, floatfmt=".3f"), "",
        "Per-group CSV results identify every group where XGBoost is worse than the corresponding training-fold median. Single-record group R2 values remain undefined.", "",
        "## 12. Robust hop-length sensitivity", "",
        hop_view.to_markdown(index=False, floatfmt=".4f"), "",
        "The robust sensitivity replaces `feat_hop_length_A`; original and robust hop lengths never enter the same model. The canonical column remains unchanged. All three populations contain both affected paths, JIDs 151 and 338; these are distinct from the beta-NaVP2O7 attribution pair. The numerical effect is below 0.001 eV MAE in every comparison.", "",
        "## 13. beta-NaVP2O7 and population sensitivity", "",
        "Population B is compared with the 59-path sensitivity population after removing both unresolved records together. The population-sensitivity table reports changes in pooled MAE, RMSE, group-balanced MAE, model-versus-median improvement, and the distribution of per-group errors. This is not a target correction.", "",
        population_view.to_markdown(index=False, floatfmt=".3f"), "",
        "## 14. Scientific interpretation", "",
        block_summary.to_markdown(index=False, floatfmt=".3f"), "",
        "M4, M5, M6, and M7 isolate radial, angular, straight-line path, and combined contributions relative to M2. Feature-block performance is predictive evidence only; it does not establish causality. Endpoint structures do not reveal the transition-state configuration, and straight-line clearance is not a NEB saddle-point descriptor.", "",
        "The endpoint blocks do not provide consistent cathode-specific generalization. M5 gives small gains in the exploratory population and narrowly improves Population B three-fold pooled MAE, but Population B LOGO remains worse than the median for every XGBoost configuration. M7 worsens pooled LOGO MAE in all three populations. These results suggest that endpoint geometry alone is insufficient and that independent framework coverage and actual path/transition-state information are higher priorities than adding more endpoint variables.", "",
        "Interpolation within represented framework families, grouped transfer to unseen connected groups, confirmed-cathode generalization, and composition-only prediction are separate claims. This checkpoint directly evaluates grouped transfer for exploratory and confirmed-cathode populations. It does not directly quantify within-family interpolation and cannot support arbitrary composition-only prediction.", "",
        "## 15. Limitations", "",
        "Only 9-11 connected groups are available, A-C01 remains dominant in Population A, DFT protocols are heterogeneous/incompletely documented, and two source labels remain unresolved. Endpoint descriptors may miss collective relaxation, true bottleneck topology, charge state, magnetic state, and saddle-point coordination. R2 is unstable for small or narrow held-out groups and is secondary to MAE.", "",
        "## 16. Recommended next checkpoint", "",
        recommendation, "",
        "Any next model comparison should keep these frozen groups, report path-weighted and group-balanced metrics, and avoid a neural-network escalation until genuinely independent framework coverage improves.", "",
        "## Reproducibility", "",
        "```bash", ".venv/bin/python results/ml/checkpoint16_physics_informed_xgboost_ablation.py --smoke-test", ".venv/bin/python results/ml/checkpoint16_physics_informed_xgboost_ablation.py", "```", "",
        f"Script version `{VERSION}`; random seed `{RANDOM_SEED}`; Git commit `{git_sha()}`.", "",
        "### Frozen input SHA-256 hashes", "",
    ]
    for path, digest in sorted(input_hashes.items(), key=lambda item: str(item[0])):
        lines.append(f"- `{path.relative_to(ROOT)}`: `{digest}`")
    lines.append("")
    REPORT_OUT.write_text("\n".join(lines), encoding="utf-8")


def write_run_manifest(
    input_hashes: dict[Path, str],
    feature_sets: dict[str, list[str]],
    population_fold: pd.DataFrame,
    output_paths: list[Path],
    figure_records: list[dict],
) -> None:
    input_hashes_after = {path: sha256(path) for path in input_hashes}
    if input_hashes_after != input_hashes:
        raise RuntimeError("Frozen input hash changed during Checkpoint 16")
    folds = {}
    for population, frame in population_fold.groupby("population", sort=False):
        folds[population] = {
            str(int(fold)): sorted(group.connected_group.unique().tolist())
            for fold, group in frame.groupby("original_cp4_threefold_fold")
        }
    manifest = {
        "checkpoint": 16,
        "script_version": VERSION,
        "execution_status": "success",
        "git_commit_sha": git_sha(),
        "python_version": platform.python_version(),
        "package_versions": {
            "numpy": np.__version__, "pandas": pd.__version__,
            "matplotlib": matplotlib.__version__,
            "scikit_learn": sklearn.__version__, "xgboost": xgboost.__version__,
        },
        "random_seed": RANDOM_SEED,
        "xgboost_parameters": MODEL_CONFIG,
        "feature_sets": feature_sets,
        "population_definitions": {
            population: {
                "n_paths": int(len(frame)),
                "n_groups": int(frame.connected_group.nunique()),
            }
            for population, frame in population_fold.groupby("population", sort=False)
        },
        "validation_assignments": {
            "threefold_original_groups": folds,
            "LOGO": "original connected_group; each group held out once",
        },
        "input_files": {
            str(path.relative_to(ROOT)): {
                "sha256_before": digest,
                "sha256_after": input_hashes_after[path],
            }
            for path, digest in input_hashes.items()
        },
        "output_files": {
            str(path.relative_to(ROOT)): sha256(path) for path in output_paths
        },
        "figures": figure_records,
        "warnings": [
            "Small number of independent connected groups (9-11).",
            "Endpoint/path descriptors are unavailable for composition-only screening.",
            "Straight-line clearance is not a true transition-state bottleneck.",
        ],
    }
    RUN_MANIFEST_OUT.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def validate_final_outputs(
    taxonomy: pd.DataFrame,
    feature_manifest: pd.DataFrame,
    population_fold: pd.DataFrame,
    results: pd.DataFrame,
    predictions: pd.DataFrame,
    group_errors: pd.DataFrame,
    hop_sensitivity: pd.DataFrame,
    population_sensitivity: pd.DataFrame,
) -> None:
    expected_prediction_rows = 8 * 2 * (71 + 61 + 59) + 2 * 2 * (71 + 61 + 59)
    if len(predictions) != expected_prediction_rows:
        raise ValueError(f"Expected {expected_prediction_rows} OOF rows, found {len(predictions)}")
    key = ["run_type", "hop_length_variant", "population", "validation_protocol", "model_id", "canonical_path_id"]
    if predictions.duplicated(key).any():
        raise ValueError("Duplicate OOF prediction key")
    if predictions[["actual_barrier_eV", "prediction_eV", "absolute_error_eV"]].isna().any().any():
        raise ValueError("Missing prediction/result value")
    if not np.isfinite(predictions[["actual_barrier_eV", "prediction_eV", "absolute_error_eV"]].to_numpy()).all():
        raise ValueError("Non-finite prediction/result value")
    if len(taxonomy) != 146 or taxonomy.descriptor.nunique() != 146:
        raise ValueError("Taxonomy integrity failure")
    if len(population_fold) != 191:
        raise ValueError("Population manifest integrity failure")
    if len(results[results.aggregation_level.eq("overall")]) != 48:
        raise ValueError("Overall ablation result count failure")
    if len(hop_sensitivity) != 12 or len(population_sensitivity) != 32:
        raise ValueError("Sensitivity output count failure")
    if group_errors.empty or feature_manifest.empty:
        raise ValueError("Required manifest/group output is empty")
    expected_files = [
        TAXONOMY_OUT, FEATURE_MANIFEST_OUT, POPULATION_FOLD_OUT, RESULTS_OUT,
        PREDICTIONS_OUT, GROUP_ERRORS_OUT, HOP_SENSITIVITY_OUT,
        POPULATION_SENSITIVITY_OUT, REPORT_OUT, RUN_MANIFEST_OUT,
    ]
    for path in expected_files:
        if not path.exists() or path.stat().st_size == 0:
            raise ValueError(f"Missing/empty output: {path}")
    for base in [
        "Figure_01_Model_Ablation_MAE", "Figure_02_Group_Balanced_Performance",
        "Figure_03_Groupwise_MAE_Comparison", "Figure_04_Physics_Block_Contribution",
        "Figure_05_Population_Sensitivity",
    ]:
        for extension in ["png", "pdf", "svg"]:
            path = FIGURES / f"{base}.{extension}"
            if not path.exists() or path.stat().st_size == 0:
                raise ValueError(f"Missing/empty figure: {path}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke-test", action="store_true", help="Run preflight and a small in-memory model test without writing outputs.")
    args = parser.parse_args()

    missing_inputs = [str(path) for path in FROZEN_INPUTS if not path.exists()]
    if missing_inputs:
        raise FileNotFoundError(f"Missing frozen inputs: {missing_inputs}")
    input_hashes = {path: sha256(path) for path in FROZEN_INPUTS}
    consolidated, taxonomy, registry_v1, _, _, masks = load_and_consolidate()
    feature_sets = define_feature_sets(registry_v1, consolidated)
    feature_manifest = build_feature_manifest(taxonomy, feature_sets)
    population_fold = build_population_fold_manifest(consolidated, masks)

    if args.smoke_test:
        smoke_masks = {"A": masks["A"]}
        smoke = run_oof_predictions(
            consolidated, smoke_masks, feature_sets, ["M2"],
            hop_variant="canonical", run_type="primary_ablation", include_median=True,
        )
        if len(smoke) != 2 * 2 * 71:
            raise RuntimeError("Smoke-test prediction coverage failed")
        print("Checkpoint 16 smoke test passed")
        print(f"rows={len(smoke)}; models={sorted(smoke.model_id.unique())}; protocols={sorted(smoke.validation_protocol.unique())}")
        return

    primary = run_oof_predictions(
        consolidated, masks, feature_sets, list(MODEL_LABELS)[1:],
        hop_variant="canonical", run_type="primary_ablation", include_median=True,
    )
    robust = run_oof_predictions(
        consolidated, masks, feature_sets, ["M2", "M7"],
        hop_variant="robust", run_type="hop_sensitivity", include_median=False,
    )
    predictions = pd.concat([primary, robust], ignore_index=True)
    results = summarize_primary(predictions)
    group_errors = group_error_summary(predictions)
    hop_sensitivity = summarize_hop_sensitivity(predictions)
    population_sensitivity = summarize_population_sensitivity(results, group_errors)

    TAXONOMY_OUT.parent.mkdir(parents=True, exist_ok=True)
    taxonomy.to_csv(TAXONOMY_OUT, index=False)
    feature_manifest.to_csv(FEATURE_MANIFEST_OUT, index=False)
    population_fold.to_csv(POPULATION_FOLD_OUT, index=False)
    results.to_csv(RESULTS_OUT, index=False)
    predictions.to_csv(PREDICTIONS_OUT, index=False)
    group_errors.to_csv(GROUP_ERRORS_OUT, index=False)
    hop_sensitivity.to_csv(HOP_SENSITIVITY_OUT, index=False)
    population_sensitivity.to_csv(POPULATION_SENSITIVITY_OUT, index=False)

    figure_records = make_figures(results, group_errors, population_sensitivity)
    write_report(
        taxonomy, feature_sets, population_fold, results, predictions, group_errors,
        hop_sensitivity, population_sensitivity, input_hashes,
    )
    output_paths = [
        TAXONOMY_OUT, FEATURE_MANIFEST_OUT, POPULATION_FOLD_OUT, RESULTS_OUT,
        PREDICTIONS_OUT, GROUP_ERRORS_OUT, HOP_SENSITIVITY_OUT,
        POPULATION_SENSITIVITY_OUT, REPORT_OUT, SCRIPT,
    ]
    write_run_manifest(input_hashes, feature_sets, population_fold, output_paths, figure_records)
    validate_final_outputs(
        taxonomy, feature_manifest, population_fold, results, predictions,
        group_errors, hop_sensitivity, population_sensitivity,
    )
    input_hashes_after = {path: sha256(path) for path in FROZEN_INPUTS}
    if input_hashes_after != input_hashes:
        raise RuntimeError("Frozen input changed after final validation")

    print("Checkpoint 16 complete")
    for path in [*output_paths[:-1], RUN_MANIFEST_OUT]:
        print(f"{path.relative_to(ROOT)} | {sha256(path)}")
    for record in figure_records:
        print(record)


if __name__ == "__main__":
    main()
