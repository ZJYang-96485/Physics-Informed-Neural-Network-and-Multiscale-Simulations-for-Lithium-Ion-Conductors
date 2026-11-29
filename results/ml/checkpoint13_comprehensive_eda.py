#!/usr/bin/env python3
"""Checkpoint 13: comprehensive, group-aware EDA for DFT cathode barriers.

This script reads the frozen Checkpoint 12 files and creates descriptive tables,
figures, and a Markdown report. It does not train a predictive model, select
features by predictive performance, alter the 71 records, or overwrite any
Checkpoint 12 deliverable.
"""
from __future__ import annotations

import hashlib
import math
import os
import platform
import warnings
from pathlib import Path

_MPL_CACHE = Path("/tmp/codex-matplotlib-cache")
_MPL_CACHE.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(_MPL_CACHE))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy
import seaborn as sns
from scipy import stats
from scipy.cluster import hierarchy
from scipy.signal import find_peaks
from scipy.spatial.distance import squareform


ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "results/ml"
FIGURES = RESULTS / "figures/checkpoint13"

CANONICAL = RESULTS / "dft_cathode_modeling_dataset_v1.csv"
REGISTRY = RESULTS / "dft_cathode_feature_registry_v1.csv"
PATH_MANIFEST = RESULTS / "dft_cathode_path_manifest_v1.csv"
GROUP_MANIFEST = RESULTS / "dft_cathode_group_manifest_v1.csv"
STRUCTURE_STATUS = RESULTS / "dft_cathode_structure_recovery_status_v1.csv"
QUALITY_AUDIT = RESULTS / "dft_cathode_data_quality_audit_v1.csv"
CP12_REPORT = RESULTS / "Day10_DFT_Data_Consolidation_and_Readiness.md"

TARGET_STATS_OUT = RESULTS / "eda_target_statistics.csv"
GROUP_STATS_OUT = RESULTS / "eda_group_statistics.csv"
FEATURE_STATS_OUT = RESULTS / "eda_feature_statistics.csv"
FEATURE_CORR_OUT = RESULTS / "eda_feature_correlations.csv"
FEATURE_TARGET_OUT = RESULTS / "eda_feature_target_associations.csv"
GROUP_FEATURE_OUT = RESULTS / "eda_group_feature_summary.csv"
GROUP_ASSOC_OUT = RESULTS / "eda_group_feature_target_associations.csv"
OUTLIER_OUT = RESULTS / "eda_outlier_sensitivity.csv"
HYPOTHESES_OUT = RESULTS / "eda_physical_hypotheses.csv"
REPORT_OUT = RESULTS / "Day11_Comprehensive_DFT_Cathode_EDA.md"

TARGET = "migration_barrier_eV"
GROUP = "connected_group"
ION = "mobile_ion"
SEED = 40413
BOOTSTRAPS = 2000

# UIUC brand colors, with restrained secondary colors for scientific figures.
NAVY = "#13294B"
ORANGE = "#FF5F05"
BLUE = "#1D58A7"
LIGHT_BLUE = "#6FA8DC"
LIGHT_ORANGE = "#FA9C65"
GRAY = "#707372"
LIGHT_GRAY = "#D9D9D9"
GROUP_COLORS = sns.color_palette("tab20", 11)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def safe_corr(x: pd.Series | np.ndarray, y: pd.Series | np.ndarray, method: str) -> tuple[float, float]:
    frame = pd.DataFrame({"x": np.asarray(x, dtype=float), "y": np.asarray(y, dtype=float)}).dropna()
    if len(frame) < 3 or frame.x.nunique() < 2 or frame.y.nunique() < 2:
        return np.nan, np.nan
    with np.errstate(all="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore", stats.NearConstantInputWarning)
        warnings.simplefilter("ignore", stats.ConstantInputWarning)
        if method == "pearson":
            result = stats.pearsonr(frame.x, frame.y)
        elif method == "spearman":
            result = stats.spearmanr(frame.x, frame.y)
        elif method == "kendall":
            result = stats.kendalltau(frame.x, frame.y)
        else:
            raise ValueError(method)
    return float(result.statistic), float(result.pvalue)


def robust_z(values: pd.Series | np.ndarray) -> np.ndarray:
    arr = np.asarray(values, dtype=float)
    med = np.nanmedian(arr)
    mad = np.nanmedian(np.abs(arr - med))
    if not np.isfinite(mad) or mad == 0:
        return np.zeros_like(arr)
    return 0.67448975 * (arr - med) / mad


def iqr_flags(values: pd.Series | np.ndarray) -> np.ndarray:
    arr = np.asarray(values, dtype=float)
    q1, q3 = np.nanquantile(arr, [0.25, 0.75])
    spread = q3 - q1
    return (arr < q1 - 1.5 * spread) | (arr > q3 + 1.5 * spread)


def bh_adjust(p_values: pd.Series) -> pd.Series:
    p = p_values.to_numpy(dtype=float)
    result = np.full(len(p), np.nan)
    valid = np.isfinite(p)
    pv = p[valid]
    if len(pv) == 0:
        return pd.Series(result, index=p_values.index)
    order = np.argsort(pv)
    ranked = pv[order]
    adjusted = ranked * len(ranked) / np.arange(1, len(ranked) + 1)
    adjusted = np.minimum.accumulate(adjusted[::-1])[::-1]
    adjusted = np.clip(adjusted, 0, 1)
    restored = np.empty_like(adjusted)
    restored[order] = adjusted
    result[np.flatnonzero(valid)] = restored
    return pd.Series(result, index=p_values.index)


def make_cluster_bootstrap_samples(data: pd.DataFrame, rng: np.random.Generator) -> list[np.ndarray]:
    """Return row-index samples produced by resampling the 11 groups.

    Using NumPy index arrays avoids repeated DataFrame concatenation and also
    ensures that every descriptor uses the same cluster-bootstrap replicates.
    """
    groups = data[GROUP].drop_duplicates().tolist()
    index_by_group = [np.flatnonzero(data[GROUP].to_numpy() == group) for group in groups]
    samples = []
    for _ in range(BOOTSTRAPS):
        selected = rng.integers(0, len(groups), size=len(groups))
        samples.append(np.concatenate([index_by_group[index] for index in selected]))
    return samples


def cluster_bootstrap_corrs(
    x: np.ndarray,
    y: np.ndarray,
    samples: list[np.ndarray],
    y_ranks: list[np.ndarray],
) -> tuple[float, float, int, float, float, int]:
    """Exact Pearson and reranked Spearman correlations for cluster samples."""
    pearson_values: list[float] = []
    spearman_values: list[float] = []
    for sample, ranked_y in zip(samples, y_ranks):
        sampled_x = x[sample]
        sampled_y = y[sample]
        if np.ptp(sampled_x) == 0 or np.ptp(sampled_y) == 0:
            continue
        pearson_values.append(float(np.corrcoef(sampled_x, sampled_y)[0, 1]))
        ranked_x = stats.rankdata(sampled_x, method="average")
        spearman_values.append(float(np.corrcoef(ranked_x, ranked_y)[0, 1]))
    if not pearson_values or not spearman_values:
        return np.nan, np.nan, 0, np.nan, np.nan, 0
    p_low, p_high = np.quantile(pearson_values, [0.025, 0.975])
    s_low, s_high = np.quantile(spearman_values, [0.025, 0.975])
    return (
        float(p_low), float(p_high), len(pearson_values),
        float(s_low), float(s_high), len(spearman_values),
    )


def cluster_bootstrap_location(data: pd.DataFrame, statistic: str, rng: np.random.Generator) -> tuple[float, float]:
    groups = data[GROUP].drop_duplicates().tolist()
    index_by_group = [np.flatnonzero(data[GROUP].to_numpy() == group) for group in groups]
    target = data[TARGET].to_numpy(dtype=float)
    values = []
    for _ in range(BOOTSTRAPS):
        selected = rng.integers(0, len(groups), size=len(groups))
        sample = target[np.concatenate([index_by_group[index] for index in selected])]
        values.append(float(np.mean(sample) if statistic == "mean" else np.median(sample)))
    return tuple(float(v) for v in np.quantile(values, [0.025, 0.975]))


def cliffs_delta(x: pd.Series, y: pd.Series) -> float:
    a, b = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    comparisons = np.sign(a[:, None] - b[None, :])
    return float(comparisons.mean())


def quadratic_incremental_r2(x: pd.Series, y: pd.Series) -> tuple[float, float, float]:
    xx, yy = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if len(np.unique(xx)) < 3:
        return np.nan, np.nan, np.nan
    centered = xx - np.mean(xx)
    linear = np.polyfit(centered, yy, 1)
    quadratic = np.polyfit(centered, yy, 2)
    total = np.sum((yy - np.mean(yy)) ** 2)
    if total == 0:
        return np.nan, np.nan, np.nan
    r2_linear = 1 - np.sum((yy - np.polyval(linear, centered)) ** 2) / total
    r2_quadratic = 1 - np.sum((yy - np.polyval(quadratic, centered)) ** 2) / total
    return float(r2_linear), float(r2_quadratic), float(r2_quadratic - r2_linear)


def scientific_category(descriptor: str, registry_category: str) -> str:
    if registry_category == "Post-target mechanistic descriptors":
        return "Post-target mechanistic descriptors"
    if registry_category == "Metadata":
        return "Metadata and identifiers"
    if registry_category == "Unavailable structural descriptors":
        return "Unavailable pre-target structural descriptors"
    if registry_category == "Independent low-fidelity features":
        return "Independent low-fidelity descriptors"
    if descriptor == "feat_mobile_ion_Na" or descriptor.startswith("feat_host_fraction_"):
        return "Composition and chemical descriptors"
    if descriptor in {
        "feat_cell_volume_A3", "feat_volume_per_atom_A3", "feat_volume_per_host_atom_A3",
        "feat_cell_length_scale_A",
    }:
        return "Bulk geometric and volumetric descriptors"
    if descriptor in {
        "feat_hop_length_A", "feat_mobile_ion_density_1e22_cm3",
        "feat_mobile_ion_mean_spacing_proxy_A", "feat_hop_to_cell_scale_ratio",
    }:
        return "Migration-path and transport descriptors"
    return "Other derived descriptors"


def interpretation(descriptor: str, category: str) -> str:
    if descriptor == "feat_mobile_ion_Na":
        return "Binary ion identity (Na=1, Li=0); it represents chemistry, not an ordered physical magnitude."
    if descriptor == "feat_hop_length_A":
        return "Reported endpoint displacement for an enumerated path; longer hops need not imply a higher barrier if path topology differs."
    if descriptor.startswith("feat_host_fraction_"):
        element = descriptor.rsplit("_", 1)[-1]
        return f"Normalized host atomic fraction of {element}; zero inflation and the compositional sum constraint affect interpretation."
    if descriptor == "feat_cell_volume_A3":
        return "Conventional/unit-cell volume; cell choice and atom count can dominate, so it is not a local free-volume measure."
    if descriptor in {"feat_volume_per_atom_A3", "feat_volume_per_host_atom_A3"}:
        return "Bulk packing proxy normalized by atom count; it cannot resolve a local migration bottleneck."
    if descriptor == "feat_mobile_ion_density_1e22_cm3":
        return "Nominal occupied mobile-ion number density; it describes composition and cell volume, not a measured carrier concentration."
    if descriptor == "feat_mobile_ion_atomic_fraction":
        return "Stoichiometric mobile-ion fraction; it does not encode vacancy concentration or state of charge during operation."
    if descriptor == "feat_mobile_ion_mean_spacing_proxy_A":
        return "Density-derived mean-spacing proxy; it is not an actual ion-ion separation from local coordinates."
    if descriptor == "feat_cell_length_scale_A":
        return "Cube root of cell volume; a bulk length scale used only to normalize path distance."
    if descriptor == "feat_hop_to_cell_scale_ratio":
        return "Hop length divided by bulk cell length scale; useful for scale normalization but inherits both source quantities' limitations."
    if "count" in descriptor:
        return "Cell-composition count; sensitive to crystallographic cell convention and potentially redundant with volume-normalized quantities."
    if category == "Post-target mechanistic descriptors":
        return "Mechanistic descriptor requiring the completed target pathway; prohibited as a prospective predictive input."
    if category == "Metadata and identifiers":
        return "Target or identity/provenance field; retained for auditing and grouping, not as a prospective model input."
    if category == "Unavailable pre-target structural descriptors":
        return "Physically attractive local-structure descriptor, but exact record-linked structures are unavailable for all 71 paths."
    if category == "Independent low-fidelity descriptors":
        return "Could be generated independently only after exact path correspondence; not present in the current dataset."
    return "Derived descriptor; interpret jointly with its calculation method and provenance."


def setup_plotting() -> None:
    sns.set_theme(style="whitegrid", context="paper")
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "axes.titlesize": 10,
        "axes.labelsize": 9,
        "legend.fontsize": 8,
        "figure.dpi": 160,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "axes.spines.top": False,
        "axes.spines.right": False,
    })


def savefig(fig: plt.Figure, filename: str) -> None:
    fig.savefig(FIGURES / filename, facecolor="white")
    plt.close(fig)


def validate_inputs() -> tuple[pd.DataFrame, pd.DataFrame, list[str], dict[str, str]]:
    required = [CANONICAL, REGISTRY, PATH_MANIFEST, GROUP_MANIFEST, STRUCTURE_STATUS, QUALITY_AUDIT, CP12_REPORT]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        raise FileNotFoundError(f"Missing Checkpoint 12 inputs: {missing}")
    data = pd.read_csv(CANONICAL)
    registry = pd.read_csv(REGISTRY)
    path_manifest = pd.read_csv(PATH_MANIFEST)
    group_manifest = pd.read_csv(GROUP_MANIFEST)
    structure = pd.read_csv(STRUCTURE_STATUS)
    audit = pd.read_csv(QUALITY_AUDIT)
    features = registry.loc[registry.present_in_canonical_dataset, "descriptor"].tolist()
    checks = {
        "canonical_shape": data.shape == (71, 55),
        "feature_count": len(features) == 27 and set(features).issubset(data.columns),
        "path_manifest": len(path_manifest) == 71 and path_manifest.source_record_id.nunique() == 71,
        "group_manifest": len(group_manifest) == 71 and group_manifest[GROUP].nunique() == 11,
        "groups_preserved": data[GROUP].nunique() == 11,
        "targets_valid": data[TARGET].notna().all() and np.isfinite(data[TARGET]).all() and data[TARGET].gt(0).all(),
        "features_complete": data[features].notna().all().all() and np.isfinite(data[features]).all().all(),
        "one_warning": audit.status.value_counts().to_dict() == {"PASS": 124, "WARN": 1},
        "warning_identity": len(audit.loc[(audit.status == "WARN") & (audit.check_name == "exact_structure_coverage")]) == 1,
        "no_exact_structures": int(structure.exact_initial_structure_available.sum()) == 0
        and int(structure.exact_final_structure_available.sum()) == 0
        and int(structure.exact_neb_path_available.sum()) == 0,
    }
    failures = [name for name, passed in checks.items() if not passed]
    if failures:
        raise ValueError(f"Checkpoint 12 preflight failed: {failures}")
    hashes = {path.name: sha256(path) for path in required}
    return data, registry, features, hashes


def build_target_statistics(data: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    rows = []
    for population, subset in [("All paths", data), ("Li", data.loc[data[ION] == "Li"]), ("Na", data.loc[data[ION] == "Na"])]:
        values = subset[TARGET]
        q1, q3 = values.quantile([0.25, 0.75])
        kde_peaks = np.nan
        if values.nunique() > 2:
            grid = np.linspace(values.min(), values.max(), 512)
            density = stats.gaussian_kde(values)(grid)
            peaks, _ = find_peaks(density, prominence=max(density) * 0.05)
            kde_peaks = int(len(peaks))
        mean_low, mean_high = cluster_bootstrap_location(subset, "mean", rng) if population == "All paths" else (np.nan, np.nan)
        median_low, median_high = cluster_bootstrap_location(subset, "median", rng) if population == "All paths" else (np.nan, np.nan)
        rows.append({
            "population": population,
            "n_paths": len(subset),
            "n_groups": subset[GROUP].nunique(),
            "mean_eV": values.mean(),
            "mean_group_bootstrap_ci_low_eV": mean_low,
            "mean_group_bootstrap_ci_high_eV": mean_high,
            "median_eV": values.median(),
            "median_group_bootstrap_ci_low_eV": median_low,
            "median_group_bootstrap_ci_high_eV": median_high,
            "std_eV": values.std(ddof=1),
            "q1_eV": q1,
            "q3_eV": q3,
            "iqr_eV": q3 - q1,
            "minimum_eV": values.min(),
            "maximum_eV": values.max(),
            "skewness_bias_corrected": stats.skew(values, bias=False),
            "excess_kurtosis_bias_corrected": stats.kurtosis(values, fisher=True, bias=False),
            "iqr_outlier_count": int(iqr_flags(values).sum()),
            "absolute_robust_z_gt_3_5_count": int((np.abs(robust_z(values)) > 3.5).sum()),
            "kde_peak_count_bandwidth_sensitive": kde_peaks,
        })
    li, na = data.loc[data[ION] == "Li", TARGET], data.loc[data[ION] == "Na", TARGET]
    mw = stats.mannwhitneyu(li, na, alternative="two-sided")
    rows[0].update({
        "li_minus_na_mean_eV": li.mean() - na.mean(),
        "li_minus_na_median_eV": li.median() - na.median(),
        "mann_whitney_u": mw.statistic,
        "mann_whitney_p_unadjusted": mw.pvalue,
        "cliffs_delta_li_vs_na": cliffs_delta(li, na),
    })
    return pd.DataFrame(rows)


def standardized_feature_space(data: pd.DataFrame, features: list[str]) -> tuple[np.ndarray, np.ndarray, np.ndarray, int]:
    matrix = data[features].to_numpy(dtype=float)
    means = matrix.mean(axis=0)
    scales = matrix.std(axis=0, ddof=1)
    valid = scales > 0
    z = (matrix[:, valid] - means[valid]) / scales[valid]
    u, singular, vt = np.linalg.svd(z, full_matrices=False)
    rank = int(np.linalg.matrix_rank(z))
    scores = u[:, :2] * singular[:2]
    explained = singular**2 / np.sum(singular**2)
    return z, scores, explained, rank


def build_group_statistics(data: pd.DataFrame, scores: np.ndarray) -> tuple[pd.DataFrame, dict[str, float]]:
    work = data.copy()
    work["eda_pc1"] = scores[:, 0]
    work["eda_pc2"] = scores[:, 1]
    rows = []
    for group, subset in work.groupby(GROUP, sort=True):
        target = subset[TARGET]
        q1, q3 = target.quantile([0.25, 0.75])
        rows.append({
            "connected_group": group,
            "n_paths": len(subset),
            "dataset_share": len(subset) / len(work),
            "n_mobile_ions": subset[ION].nunique(),
            "mobile_ions": ";".join(sorted(subset[ION].unique())),
            "n_frameworks": subset.framework_key.nunique(),
            "n_source_papers": subset.source_bibtex_key.nunique(),
            "target_mean_eV": target.mean(),
            "target_median_eV": target.median(),
            "target_std_eV": target.std(ddof=1) if len(target) > 1 else np.nan,
            "target_q1_eV": q1,
            "target_q3_eV": q3,
            "target_iqr_eV": q3 - q1,
            "target_min_eV": target.min(),
            "target_max_eV": target.max(),
            "target_range_eV": target.max() - target.min(),
            "target_skewness": stats.skew(target, bias=False) if len(target) >= 3 else np.nan,
            "target_excess_kurtosis": stats.kurtosis(target, fisher=True, bias=False) if len(target) >= 4 else np.nan,
            "feature_space_pc1_centroid": subset.eda_pc1.mean(),
            "feature_space_pc2_centroid": subset.eda_pc2.mean(),
            "feature_space_centroid_distance": math.hypot(subset.eda_pc1.mean(), subset.eda_pc2.mean()),
            "small_group_warning": len(subset) < 4,
        })
    result = pd.DataFrame(rows)
    grand = work[TARGET].mean()
    total_ss = float(np.sum((work[TARGET] - grand) ** 2))
    between_ss = float(sum(len(subset) * (subset[TARGET].mean() - grand) ** 2 for _, subset in work.groupby(GROUP)))
    within_ss = float(sum(np.sum((subset[TARGET] - subset[TARGET].mean()) ** 2) for _, subset in work.groupby(GROUP)))
    variance = {
        "total_ss": total_ss,
        "between_group_ss": between_ss,
        "within_group_ss": within_ss,
        "between_group_fraction_of_ss": between_ss / total_ss,
        "within_group_fraction_of_ss": within_ss / total_ss,
    }
    return result, variance


def vif_values(data: pd.DataFrame, features: list[str]) -> tuple[dict[str, float], float, int]:
    matrix = data[features].to_numpy(dtype=float)
    scales = matrix.std(axis=0, ddof=1)
    z = (matrix - matrix.mean(axis=0)) / scales
    singular = np.linalg.svd(z, compute_uv=False)
    positive = singular[singular > max(singular) * 1e-12]
    condition = float(max(positive) / min(positive)) if len(positive) else np.inf
    rank = int(np.linalg.matrix_rank(z))
    vifs: dict[str, float] = {}
    for index, feature in enumerate(features):
        y = z[:, index]
        x = np.delete(z, index, axis=1)
        design = np.column_stack([np.ones(len(x)), x])
        fitted = design @ (np.linalg.pinv(design) @ y)
        total = np.sum((y - y.mean()) ** 2)
        r2 = 1 - np.sum((y - fitted) ** 2) / total
        vifs[feature] = np.inf if r2 >= 1 - 1e-12 else float(1 / (1 - r2))
    return vifs, condition, rank


def build_feature_statistics(data: pd.DataFrame, registry: pd.DataFrame, features: list[str], vifs: dict[str, float]) -> pd.DataFrame:
    group_means = data.groupby(GROUP)[features].mean()
    rows = []
    for row in registry.itertuples(index=False):
        descriptor = row.descriptor
        category = scientific_category(descriptor, row.eligibility_category)
        result = {
            "descriptor": descriptor,
            "field_role": row.field_role,
            "registry_eligibility_category": row.eligibility_category,
            "scientific_category": category,
            "units": row.units,
            "calculation_method": row.calculation_method,
            "source_or_required_input": row.source_or_required_input,
            "present_in_canonical_dataset": bool(row.present_in_canonical_dataset),
            "prospective_prediction_eligible": bool(row.prospective_prediction_eligible),
            "post_target_mechanistic_descriptor": bool(row.post_target_mechanistic_descriptor),
            "leakage_risk": row.leakage_risk,
            "physical_interpretation": interpretation(descriptor, category),
            "n": 0,
            "missing_count": np.nan,
            "missing_pct": np.nan,
            "nonfinite_count": np.nan,
            "n_unique": np.nan,
            "mean": np.nan,
            "median": np.nan,
            "std": np.nan,
            "q1": np.nan,
            "q3": np.nan,
            "iqr": np.nan,
            "minimum": np.nan,
            "maximum": np.nan,
            "skewness": np.nan,
            "excess_kurtosis": np.nan,
            "zero_fraction": np.nan,
            "iqr_outlier_count": np.nan,
            "robust_z_gt_3_5_count": np.nan,
            "minimum_group_mean": np.nan,
            "maximum_group_mean": np.nan,
            "group_mean_range": np.nan,
            "vif_all_27_cautious": np.nan,
            "analysis_status": "Not present; registry/provenance documented only",
        }
        if descriptor in features:
            values = data[descriptor]
            q1, q3 = values.quantile([0.25, 0.75])
            result.update({
                "n": len(values),
                "missing_count": int(values.isna().sum()),
                "missing_pct": values.isna().mean() * 100,
                "nonfinite_count": int((~np.isfinite(values)).sum()),
                "n_unique": values.nunique(),
                "mean": values.mean(),
                "median": values.median(),
                "std": values.std(ddof=1),
                "q1": q1,
                "q3": q3,
                "iqr": q3 - q1,
                "minimum": values.min(),
                "maximum": values.max(),
                "skewness": stats.skew(values, bias=False),
                "excess_kurtosis": stats.kurtosis(values, fisher=True, bias=False),
                "zero_fraction": (values == 0).mean(),
                "iqr_outlier_count": int(iqr_flags(values).sum()),
                "robust_z_gt_3_5_count": int((np.abs(robust_z(values)) > 3.5).sum()),
                "minimum_group_mean": group_means[descriptor].min(),
                "maximum_group_mean": group_means[descriptor].max(),
                "group_mean_range": group_means[descriptor].max() - group_means[descriptor].min(),
                "vif_all_27_cautious": vifs[descriptor],
                "analysis_status": "Analyzed across all 71 paths and 11 groups",
            })
        rows.append(result)
    return pd.DataFrame(rows)


def build_feature_correlations(data: pd.DataFrame, features: list[str]) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    pearson = data[features].corr(method="pearson")
    spearman = data[features].corr(method="spearman")
    kendall = data[features].corr(method="kendall")
    rows = []
    for i, first in enumerate(features):
        for second in features[i:]:
            p, pp = safe_corr(data[first], data[second], "pearson")
            s, sp = safe_corr(data[first], data[second], "spearman")
            k, kp = safe_corr(data[first], data[second], "kendall")
            rows.append({
                "feature_1": first,
                "feature_2": second,
                "n": len(data),
                "pearson_r": p,
                "pearson_p_unadjusted": pp,
                "spearman_rho": s,
                "spearman_p_unadjusted": sp,
                "kendall_tau": k,
                "kendall_p_unadjusted": kp,
                "absolute_spearman_rho": abs(s) if np.isfinite(s) else np.nan,
                "strong_absolute_spearman_ge_0_8": bool(first != second and np.isfinite(s) and abs(s) >= 0.8),
                "perfect_or_near_perfect_absolute_spearman_ge_0_999": bool(first != second and np.isfinite(s) and abs(s) >= 0.999),
                "interpretation_caution": "Pairwise association only; shared derivation or compositional closure may explain the relationship.",
            })
    return pd.DataFrame(rows), pearson, spearman, kendall


def build_feature_target_associations(data: pd.DataFrame, features: list[str], rng: np.random.Generator) -> pd.DataFrame:
    centered = data.copy()
    centered[TARGET] = data[TARGET] - data.groupby(GROUP)[TARGET].transform("mean")
    for feature in features:
        centered[feature] = data[feature] - data.groupby(GROUP)[feature].transform("mean")
    group_means = data.groupby(GROUP)[features + [TARGET]].mean(numeric_only=True)
    rows = []
    groups = sorted(data[GROUP].unique())
    bootstrap_samples = make_cluster_bootstrap_samples(data, rng)
    target_array = data[TARGET].to_numpy(dtype=float)
    bootstrap_target_ranks = [stats.rankdata(target_array[sample], method="average") for sample in bootstrap_samples]
    for feature in features:
        pearson, pearson_p = safe_corr(data[feature], data[TARGET], "pearson")
        spearman, spearman_p = safe_corr(data[feature], data[TARGET], "spearman")
        kendall, kendall_p = safe_corr(data[feature], data[TARGET], "kendall")
        within_p, _ = safe_corr(centered[feature], centered[TARGET], "pearson")
        within_s, _ = safe_corr(centered[feature], centered[TARGET], "spearman")
        between_p, _ = safe_corr(group_means[feature], group_means[TARGET], "pearson")
        between_s, _ = safe_corr(group_means[feature], group_means[TARGET], "spearman")
        p_low, p_high, p_boot, s_low, s_high, s_boot = cluster_bootstrap_corrs(
            data[feature].to_numpy(dtype=float), target_array, bootstrap_samples, bootstrap_target_ranks
        )
        loo_p, loo_s = [], []
        for group in groups:
            subset = data.loc[data[GROUP] != group]
            loo_p.append((group, safe_corr(subset[feature], subset[TARGET], "pearson")[0]))
            loo_s.append((group, safe_corr(subset[feature], subset[TARGET], "spearman")[0]))
        finite_p = [(g, v) for g, v in loo_p if np.isfinite(v)]
        finite_s = [(g, v) for g, v in loo_s if np.isfinite(v)]
        li_p, _ = safe_corr(data.loc[data[ION] == "Li", feature], data.loc[data[ION] == "Li", TARGET], "pearson")
        li_s, _ = safe_corr(data.loc[data[ION] == "Li", feature], data.loc[data[ION] == "Li", TARGET], "spearman")
        na_p, _ = safe_corr(data.loc[data[ION] == "Na", feature], data.loc[data[ION] == "Na", TARGET], "pearson")
        na_s, _ = safe_corr(data.loc[data[ION] == "Na", feature], data.loc[data[ION] == "Na", TARGET], "spearman")
        linear_r2, quadratic_r2, incremental = quadratic_incremental_r2(data[feature], data[TARGET])
        simpson = bool(
            np.isfinite(spearman) and np.isfinite(within_s)
            and abs(spearman) >= 0.2 and abs(within_s) >= 0.2 and np.sign(spearman) != np.sign(within_s)
        )
        rows.append({
            "descriptor": feature,
            "n_paths": len(data),
            "n_groups": len(groups),
            "pearson_r": pearson,
            "pearson_p_unadjusted": pearson_p,
            "pearson_group_bootstrap_ci_low": p_low,
            "pearson_group_bootstrap_ci_high": p_high,
            "pearson_valid_bootstrap_replicates": p_boot,
            "spearman_rho": spearman,
            "spearman_p_unadjusted": spearman_p,
            "spearman_group_bootstrap_ci_low": s_low,
            "spearman_group_bootstrap_ci_high": s_high,
            "spearman_valid_bootstrap_replicates": s_boot,
            "kendall_tau": kendall,
            "kendall_p_unadjusted": kendall_p,
            "within_group_centered_pearson": within_p,
            "within_group_centered_spearman": within_s,
            "between_group_mean_pearson": between_p,
            "between_group_mean_spearman": between_s,
            "simpson_sign_reversal_flag": simpson,
            "li_pearson": li_p,
            "li_spearman": li_s,
            "na_pearson": na_p,
            "na_spearman": na_s,
            "linear_descriptive_r2": linear_r2,
            "quadratic_descriptive_r2": quadratic_r2,
            "quadratic_incremental_r2": incremental,
            "nonlinearity_screen_increment_ge_0_10": bool(np.isfinite(incremental) and incremental >= 0.10),
            "logo_pearson_min": min(v for _, v in finite_p),
            "logo_pearson_max": max(v for _, v in finite_p),
            "logo_spearman_min": min(v for _, v in finite_s),
            "logo_spearman_max": max(v for _, v in finite_s),
            "logo_spearman_max_abs_change": max(abs(v - spearman) for _, v in finite_s),
            "most_influential_omitted_group_for_spearman": max(finite_s, key=lambda item: abs(item[1] - spearman))[0],
            "stable_spearman_sign_across_logo": bool(min(v for _, v in finite_s) > 0 or max(v for _, v in finite_s) < 0),
            "interpretation_caution": "Exploratory association; 11 groups, correlated descriptors, and multiple comparisons preclude causal interpretation.",
        })
    result = pd.DataFrame(rows)
    result["pearson_bh_q_descriptive"] = bh_adjust(result.pearson_p_unadjusted)
    result["spearman_bh_q_descriptive"] = bh_adjust(result.spearman_p_unadjusted)
    result["kendall_bh_q_descriptive"] = bh_adjust(result.kendall_p_unadjusted)
    return result


def build_group_feature_tables(data: pd.DataFrame, features: list[str]) -> tuple[pd.DataFrame, pd.DataFrame]:
    summary_rows, association_rows = [], []
    for group, subset in data.groupby(GROUP, sort=True):
        for feature in features:
            values = subset[feature]
            q1, q3 = values.quantile([0.25, 0.75])
            summary_rows.append({
                "connected_group": group,
                "descriptor": feature,
                "n_paths": len(subset),
                "missing_count": int(values.isna().sum()),
                "n_unique": values.nunique(),
                "mean": values.mean(),
                "median": values.median(),
                "std": values.std(ddof=1) if len(values) > 1 else np.nan,
                "q1": q1,
                "q3": q3,
                "iqr": q3 - q1,
                "minimum": values.min(),
                "maximum": values.max(),
                "zero_fraction": (values == 0).mean(),
                "small_group_warning": len(subset) < 4,
            })
            pearson, pearson_p = safe_corr(values, subset[TARGET], "pearson")
            spearman, spearman_p = safe_corr(values, subset[TARGET], "spearman")
            kendall, kendall_p = safe_corr(values, subset[TARGET], "kendall")
            association_rows.append({
                "connected_group": group,
                "descriptor": feature,
                "n_paths": len(subset),
                "n_unique_feature_values": values.nunique(),
                "pearson_r": pearson,
                "pearson_p_unadjusted": pearson_p,
                "spearman_rho": spearman,
                "spearman_p_unadjusted": spearman_p,
                "kendall_tau": kendall,
                "kendall_p_unadjusted": kendall_p,
                "interpretability": "Descriptive only" if len(subset) >= 4 else "Too few paths for stable group-specific inference",
            })
    return pd.DataFrame(summary_rows), pd.DataFrame(association_rows)


def build_outlier_sensitivity(data: pd.DataFrame, features: list[str], associations: pd.DataFrame, z: np.ndarray) -> pd.DataFrame:
    # Leverage is a descriptive geometry diagnostic on a temporary standardized matrix.
    design = np.column_stack([np.ones(len(z)), z])
    leverage = np.diag(design @ np.linalg.pinv(design))
    effective_parameters = int(np.linalg.matrix_rank(design))
    threshold = 2 * effective_parameters / len(data)
    feature_robust = np.column_stack([robust_z(data[feature]) for feature in features])
    feature_iqr = np.column_stack([iqr_flags(data[feature]) for feature in features])
    target_rz = robust_z(data[TARGET])
    target_iqr = iqr_flags(data[TARGET])
    rows: list[dict[str, object]] = []
    for index, row in data.reset_index(drop=True).iterrows():
        max_index = int(np.argmax(np.abs(feature_robust[index])))
        rows.append({
            "analysis_level": "record",
            "subject_id": row.canonical_path_id,
            "source_record_id": row.source_record_id,
            "connected_group": row[GROUP],
            "mobile_ion": row[ION],
            "material_formula": row.material_formula,
            "migration_barrier_eV": row[TARGET],
            "target_robust_z": target_rz[index],
            "target_iqr_outlier": bool(target_iqr[index]),
            "feature_iqr_outlier_count": int(feature_iqr[index].sum()),
            "max_abs_feature_robust_z": float(np.max(np.abs(feature_robust[index]))),
            "most_extreme_feature": features[max_index],
            "leverage_standardized_feature_space": leverage[index],
            "leverage_threshold_2p_over_n": threshold,
            "high_leverage_flag": bool(leverage[index] > threshold),
            "interpretation": "Flag for review only; no record was removed or relabeled.",
        })
    full_mean = data[TARGET].mean()
    full_spearman = associations.set_index("descriptor").spearman_rho
    for group in sorted(data[GROUP].unique()):
        subset = data.loc[data[GROUP] != group]
        shifts = {}
        for feature in features:
            coefficient, _ = safe_corr(subset[feature], subset[TARGET], "spearman")
            shifts[feature] = abs(coefficient - full_spearman[feature]) if np.isfinite(coefficient) else np.nan
        influential = max(shifts, key=lambda name: -np.inf if not np.isfinite(shifts[name]) else shifts[name])
        rows.append({
            "analysis_level": "group_omission",
            "subject_id": group,
            "connected_group": group,
            "group_path_count": int((data[GROUP] == group).sum()),
            "leave_out_target_mean_shift_eV": subset[TARGET].mean() - full_mean,
            "max_abs_spearman_change_across_features": shifts[influential],
            "most_affected_feature": influential,
            "median_abs_spearman_change_across_features": float(np.nanmedian(list(shifts.values()))),
            "interpretation": "Large shifts indicate group influence, not evidence that the group is erroneous.",
        })
    for row in associations.itertuples(index=False):
        rows.append({
            "analysis_level": "feature_association_sensitivity",
            "subject_id": row.descriptor,
            "feature_name": row.descriptor,
            "full_spearman_rho": row.spearman_rho,
            "logo_spearman_min": row.logo_spearman_min,
            "logo_spearman_max": row.logo_spearman_max,
            "logo_spearman_max_abs_change": row.logo_spearman_max_abs_change,
            "most_influential_omitted_group": row.most_influential_omitted_group_for_spearman,
            "interpretation": "Sensitivity interval across 11 leave-one-group-out recalculations; not a predictive validation result.",
        })
    return pd.DataFrame(rows)


def build_hypotheses(
    data: pd.DataFrame,
    target_stats: pd.DataFrame,
    associations: pd.DataFrame,
    correlations: pd.DataFrame,
    variance: dict[str, float],
) -> pd.DataFrame:
    assoc = associations.set_index("descriptor")
    strong_pair = correlations.loc[correlations.feature_1 != correlations.feature_2].sort_values("absolute_spearman_rho", ascending=False).iloc[0]
    strongest = associations.iloc[associations.spearman_rho.abs().argmax()]
    simpson = associations.loc[associations.simpson_sign_reversal_flag]
    simpson_text = ", ".join(simpson.descriptor.tolist()) if len(simpson) else "No descriptor met the prespecified sign-reversal screen"
    li = target_stats.loc[target_stats.population == "Li"].iloc[0]
    na = target_stats.loc[target_stats.population == "Na"].iloc[0]

    def assoc_evidence(name: str) -> str:
        row = assoc.loc[name]
        return (
            f"Pooled Spearman rho={row.spearman_rho:.3f}; within-group centered rho={row.within_group_centered_spearman:.3f}; "
            f"between-group rho={row.between_group_mean_spearman:.3f}; LOGO range [{row.logo_spearman_min:.3f}, {row.logo_spearman_max:.3f}]."
        )

    rows = [
        {
            "hypothesis_id": "H1",
            "hypothesis": "Reported hop distance may affect the barrier, but the direction and magnitude depend on chemical/path environment.",
            "observed_pattern": assoc_evidence("feat_hop_length_A"),
            "relevant_descriptors": "feat_hop_length_A; feat_hop_to_cell_scale_ratio; mobile_ion; connected_group",
            "possible_physical_mechanism": "A longer endpoint displacement can require a longer or more constrained migration path, but topology and local bottleneck geometry can dominate distance alone.",
            "supporting_evidence": assoc_evidence("feat_hop_length_A"),
            "alternative_explanations": "Framework-specific path enumeration, source-paper conventions, or unobserved local coordination may generate the pooled trend.",
            "current_dataset_limitations": "Exact endpoints, local coordination, anion arrangement, and transition-state geometry are unavailable.",
            "future_feature_engineering": "Retain hop length and normalized hop length; later add verified endpoint coordination and bottleneck descriptors without using target-path transition-state data.",
            "evidence_strength": "Exploratory; group-sensitive",
        },
        {
            "hypothesis_id": "H2",
            "hypothesis": "Bulk packing proxies may distinguish framework families but should not be treated as local free space.",
            "observed_pattern": assoc_evidence("feat_volume_per_atom_A3"),
            "relevant_descriptors": "feat_volume_per_atom_A3; feat_volume_per_host_atom_A3; feat_cell_volume_A3; feat_cell_length_scale_A",
            "possible_physical_mechanism": "More open average packing could correlate with wider diffusion channels in some families, while local topology determines the actual saddle geometry.",
            "supporting_evidence": assoc_evidence("feat_volume_per_atom_A3"),
            "alternative_explanations": "Cell convention, elemental size, ion identity, and chemistry may jointly drive both volume and barrier.",
            "current_dataset_limitations": "Only bulk volumes are available; no local Voronoi or bottleneck volume is verified.",
            "future_feature_engineering": "Use one normalized volume descriptor initially and test interactions with ion identity/framework family under grouped validation.",
            "evidence_strength": "Exploratory proxy relationship",
        },
        {
            "hypothesis_id": "H3",
            "hypothesis": "Nominal mobile-ion density combines stoichiometry and cell packing and may have chemistry-dependent effects.",
            "observed_pattern": assoc_evidence("feat_mobile_ion_density_1e22_cm3"),
            "relevant_descriptors": "feat_mobile_ion_density_1e22_cm3; feat_mobile_ion_atomic_fraction; feat_mobile_ion_mean_spacing_proxy_A",
            "possible_physical_mechanism": "Occupied-site density can reflect available-site spacing and ion-ion interactions, but it is not the operating carrier or vacancy concentration.",
            "supporting_evidence": assoc_evidence("feat_mobile_ion_density_1e22_cm3"),
            "alternative_explanations": "The quantity is algebraically coupled to mobile-ion count and cell volume and may primarily identify families.",
            "current_dataset_limitations": "No state-of-charge, vacancy ordering, or experimentally relevant defect concentration is available.",
            "future_feature_engineering": "Keep density or its spacing proxy, not both automatically; investigate ion-identity and geometry interactions.",
            "evidence_strength": "Exploratory and potentially redundant",
        },
        {
            "hypothesis_id": "H4",
            "hypothesis": "Li and Na should remain explicitly distinguished, but the present data do not justify fully separate primary models.",
            "observed_pattern": f"Li n={int(li.n_paths)}, median={li.median_eV:.3f} eV; Na n={int(na.n_paths)}, median={na.median_eV:.3f} eV; Cliff's delta={target_stats.iloc[0].cliffs_delta_li_vs_na:.3f}.",
            "relevant_descriptors": "feat_mobile_ion_Na and ion-by-geometry interactions",
            "possible_physical_mechanism": "Li and Na differ in size and preferred coordination, so the same bulk geometry can correspond to different local landscapes.",
            "supporting_evidence": "Ion-stratified distributions and feature associations differ for several descriptors.",
            "alternative_explanations": "Ion identity is entangled with chemical-family and source-group coverage.",
            "current_dataset_limitations": "Only 11 independent connected groups are available, and group composition is unbalanced.",
            "future_feature_engineering": "Use ion identity categorically and consider selected ion-by-geometry interactions; reserve separate-ion models for sensitivity analysis.",
            "evidence_strength": "Physically motivated; statistically confounded",
        },
        {
            "hypothesis_id": "H5",
            "hypothesis": "Pooled feature-barrier trends may combine within-family behavior and family contrasts in descriptor-dependent proportions.",
            "observed_pattern": f"Between-group differences account for {variance['between_group_fraction_of_ss']:.1%} of target sum-of-squares; Simpson screen: {simpson_text}.",
            "relevant_descriptors": "connected_group; framework chemistry; pooled/within/between association columns",
            "possible_physical_mechanism": "Different framework chemistries occupy distinct regions of feature and barrier space.",
            "supporting_evidence": f"Strongest pooled absolute Spearman association is {strongest.descriptor} (rho={strongest.spearman_rho:.3f}); leave-group-out sensitivity is recorded for every feature.",
            "alternative_explanations": "Group definitions also connect source papers, so protocol differences may contribute.",
            "current_dataset_limitations": "Six groups contain three or fewer paths and one group contains a single path.",
            "future_feature_engineering": "Preserve connected-group validation, report pooled and within-group behavior, and avoid random splits.",
            "evidence_strength": "Strong design implication",
        },
        {
            "hypothesis_id": "H6",
            "hypothesis": "Several descriptors carry overlapping algebraic information and may split tree importance without adding new physics.",
            "observed_pattern": f"Largest off-diagonal absolute Spearman correlation is {strong_pair.feature_1} versus {strong_pair.feature_2}: |rho|={strong_pair.absolute_spearman_rho:.3f}.",
            "relevant_descriptors": "volume/count/density/spacing-derived feature families and host-fraction composition block",
            "possible_physical_mechanism": "Shared definitions and compositional closure produce mathematical dependence even when each quantity has a useful interpretation.",
            "supporting_evidence": "Pearson, Spearman, Kendall, clustered heatmaps, VIF, rank, and condition diagnostics agree that the 27-column matrix is not fully independent.",
            "alternative_explanations": "High pairwise correlation can still hide different nonlinear or interaction information for trees.",
            "current_dataset_limitations": "Seventy-one paths are too few to estimate subtle conditional effects reliably.",
            "future_feature_engineering": "Organize descriptors into physical blocks and compare parsimonious representatives only in the later grouped modeling checkpoint.",
            "evidence_strength": "Clear redundancy risk; no feature removal performed",
        },
        {
            "hypothesis_id": "H7",
            "hypothesis": "Missing local migration geometry is the principal physical-information gap.",
            "observed_pattern": "All 71 paths have bulk/compositional descriptors but zero verified exact endpoint or NEB structures.",
            "relevant_descriptors": "unavailable endpoint coordination, anion distance, bottleneck distance, and local Voronoi descriptors",
            "possible_physical_mechanism": "Migration barriers are controlled by local coordination changes and saddle-point bottlenecks that bulk proxies cannot uniquely determine.",
            "supporting_evidence": "Checkpoint 12 structure audit reports Tier D composition-only correspondence for every path.",
            "alternative_explanations": "Some framework and composition proxies may still capture average trends.",
            "current_dataset_limitations": "No exact local structures can be fabricated or substituted from formula-only MP/UMA records.",
            "future_feature_engineering": "Prioritize exact structure/path recovery; use independent low-fidelity pathways only with verified record/path correspondence and fidelity labels.",
            "evidence_strength": "Definitive data limitation",
        },
    ]
    return pd.DataFrame(rows)


def plot_target_distribution(data: pd.DataFrame, target_stats: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
    sns.histplot(data=data, x=TARGET, bins="fd", stat="density", color=ORANGE, alpha=0.45, edgecolor="white", ax=axes[0])
    sns.kdeplot(data=data, x=TARGET, color=NAVY, linewidth=2, ax=axes[0])
    axes[0].axvline(data[TARGET].median(), color=NAVY, linestyle="--", label=f"Median {data[TARGET].median():.3f} eV")
    axes[0].axvline(data[TARGET].mean(), color=ORANGE, linestyle=":", label=f"Mean {data[TARGET].mean():.3f} eV")
    axes[0].set(title="DFT migration-barrier distribution", xlabel="Migration barrier (eV)", ylabel="Density")
    axes[0].legend(frameon=False)
    sorted_values = np.sort(data[TARGET])
    axes[1].step(sorted_values, np.arange(1, len(sorted_values) + 1) / len(sorted_values), where="post", color=NAVY, linewidth=2)
    axes[1].scatter(sorted_values, np.arange(1, len(sorted_values) + 1) / len(sorted_values), color=ORANGE, s=12, alpha=0.6)
    axes[1].set(title="Empirical cumulative distribution", xlabel="Migration barrier (eV)", ylabel="Cumulative fraction", ylim=(0, 1.02))
    fig.suptitle("Checkpoint 13 target overview", color=NAVY, fontweight="bold")
    fig.tight_layout()
    savefig(fig, "01_target_distribution.png")


def plot_mobile_ion(data: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
    sns.violinplot(
        data=data, x=ION, y=TARGET, hue=ION, order=["Li", "Na"],
        palette={"Li": BLUE, "Na": ORANGE}, inner=None, cut=0,
        dodge=False, legend=False, ax=axes[0],
    )
    sns.stripplot(data=data, x=ION, y=TARGET, order=["Li", "Na"], color=NAVY, alpha=0.65, size=4, jitter=0.18, ax=axes[0])
    axes[0].set(title="Barrier distributions by mobile ion", xlabel="Mobile ion", ylabel="Migration barrier (eV)")
    ion_group = data.groupby([GROUP, ION])[TARGET].agg(["mean", "count"]).reset_index()
    sns.scatterplot(data=ion_group, x="mean", y="count", hue=ION, style=ION, palette={"Li": BLUE, "Na": ORANGE}, s=70, ax=axes[1])
    for row in ion_group.itertuples(index=False):
        axes[1].annotate(getattr(row, GROUP), (row.mean, row.count), xytext=(3, 2), textcoords="offset points", fontsize=6)
    axes[1].set(title="Ion representation within connected groups", xlabel="Group/ion mean barrier (eV)", ylabel="Paths in group/ion subset")
    axes[1].legend(frameon=False)
    fig.tight_layout()
    savefig(fig, "02_mobile_ion_comparison.png")


def plot_group_targets(data: pd.DataFrame) -> None:
    order = data.groupby(GROUP)[TARGET].median().sort_values().index
    fig, ax = plt.subplots(figsize=(10, 4.5))
    sns.boxplot(data=data, x=GROUP, y=TARGET, order=order, color=LIGHT_BLUE, fliersize=0, ax=ax)
    sns.stripplot(data=data, x=GROUP, y=TARGET, order=order, hue=ION, palette={"Li": BLUE, "Na": ORANGE}, dodge=False, size=4, alpha=0.75, ax=ax)
    counts = data[GROUP].value_counts()
    for index, group in enumerate(order):
        ax.text(index, ax.get_ylim()[1], f"n={counts[group]}", ha="center", va="bottom", fontsize=7, color=GRAY)
    ax.set(title="Migration barriers across connected validation groups", xlabel="Connected framework/paper group", ylabel="Migration barrier (eV)")
    ax.tick_params(axis="x", rotation=45)
    ax.legend(title="Mobile ion", frameon=False, ncol=2)
    fig.tight_layout()
    savefig(fig, "03_group_target_distributions.png")


def plot_feature_distributions(data: pd.DataFrame, features: list[str]) -> None:
    fig, axes = plt.subplots(9, 3, figsize=(12, 23))
    for ax, feature in zip(axes.flat, features):
        values = data[feature]
        if values.nunique() <= 12:
            counts = values.value_counts().sort_index()
            ax.bar(range(len(counts)), counts.values, color=BLUE, alpha=0.8)
            ax.set_xticks(range(len(counts)))
            ax.set_xticklabels([f"{v:g}" for v in counts.index], rotation=45, fontsize=6)
            ax.set_ylabel("Count")
        else:
            sns.histplot(values, bins="fd", color=BLUE, alpha=0.65, edgecolor="white", ax=ax)
        ax.axvline(values.median(), color=ORANGE, linestyle="--", linewidth=1)
        ax.set_title(feature.replace("feat_", ""), fontsize=8)
        ax.set_xlabel("")
    fig.suptitle("Distributions of all 27 canonical descriptors\nOrange dashed lines mark medians", color=NAVY, fontweight="bold", y=1.002)
    fig.tight_layout()
    savefig(fig, "04_all_feature_distributions.png")


def clustered_order(spearman: pd.DataFrame) -> list[str]:
    distance = 1 - np.abs(spearman.fillna(0).to_numpy())
    distance = np.clip((distance + distance.T) / 2, 0, 2)
    np.fill_diagonal(distance, 0)
    linkage = hierarchy.linkage(squareform(distance, checks=False), method="average")
    return [spearman.columns[index] for index in hierarchy.leaves_list(linkage)]


def plot_correlations(pearson: pd.DataFrame, spearman: pd.DataFrame) -> list[str]:
    order = clustered_order(spearman)
    labels = [name.replace("feat_", "") for name in order]
    fig, axes = plt.subplots(1, 2, figsize=(18, 8))
    cmap = sns.diverging_palette(240, 15, as_cmap=True)
    for ax, matrix, title in [(axes[0], pearson, "Pearson r"), (axes[1], spearman, "Spearman ρ")]:
        sns.heatmap(matrix.loc[order, order], cmap=cmap, center=0, vmin=-1, vmax=1, xticklabels=labels, yticklabels=labels, square=True, cbar_kws={"shrink": 0.65}, ax=ax)
        ax.set_title(title, color=NAVY, fontweight="bold")
        ax.tick_params(axis="x", labelrotation=90, labelsize=6)
        ax.tick_params(axis="y", labelsize=6)
    fig.suptitle("Hierarchically ordered feature-correlation matrices", color=NAVY, fontweight="bold")
    fig.tight_layout()
    savefig(fig, "05_clustered_feature_correlation_heatmaps.png")
    return order


def add_trend(ax: plt.Axes, x: pd.Series, y: pd.Series, color: str, label: str | None = None) -> None:
    if x.nunique() < 2:
        return
    coefficient = np.polyfit(x, y, 1)
    grid = np.linspace(x.min(), x.max(), 100)
    ax.plot(grid, np.polyval(coefficient, grid), color=color, linewidth=1.4, label=label)


def plot_feature_target_matrix(data: pd.DataFrame, features: list[str], associations: pd.DataFrame) -> None:
    lookup = associations.set_index("descriptor")
    fig, axes = plt.subplots(9, 3, figsize=(12, 24))
    for ax, feature in zip(axes.flat, features):
        ax.scatter(data[feature], data[TARGET], c=data[ION].map({"Li": BLUE, "Na": ORANGE}), s=17, alpha=0.65, edgecolor="none")
        add_trend(ax, data[feature], data[TARGET], NAVY)
        row = lookup.loc[feature]
        pooled_text = f"{row.spearman_rho:.2f}" if np.isfinite(row.spearman_rho) else "NA"
        within_text = f"{row.within_group_centered_spearman:.2f}" if np.isfinite(row.within_group_centered_spearman) else "NA"
        ax.set_title(f"{feature.replace('feat_', '')}\nρ={pooled_text}; within={within_text}", fontsize=7.5)
        ax.set_xlabel("")
        ax.set_ylabel("Barrier (eV)" if ax in axes[:, 0] else "")
    fig.suptitle("All descriptor–barrier relationships (Li blue, Na orange)\nLines are pooled descriptive linear trends, not predictive models", color=NAVY, fontweight="bold", y=1.002)
    fig.tight_layout()
    savefig(fig, "06_all_feature_target_scatterplots.png")


def plot_feature_pairs(data: pd.DataFrame) -> None:
    pairs = [
        ("feat_cell_volume_A3", "feat_volume_per_atom_A3"),
        ("feat_mobile_ion_density_1e22_cm3", "feat_mobile_ion_atomic_fraction"),
        ("feat_mobile_ion_density_1e22_cm3", "feat_mobile_ion_mean_spacing_proxy_A"),
        ("feat_hop_length_A", "feat_hop_to_cell_scale_ratio"),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(10, 8))
    for ax, (x, y) in zip(axes.flat, pairs):
        sns.scatterplot(data=data, x=x, y=y, hue=ION, style=ION, palette={"Li": BLUE, "Na": ORANGE}, s=40, alpha=0.75, ax=ax, legend=False)
        rho = safe_corr(data[x], data[y], "spearman")[0]
        ax.set_title(f"Spearman ρ={rho:.3f}")
        ax.set_xlabel(x.replace("feat_", ""))
        ax.set_ylabel(y.replace("feat_", ""))
    fig.suptitle("Selected physically related feature pairs", color=NAVY, fontweight="bold")
    fig.tight_layout()
    savefig(fig, "07_selected_feature_pair_relationships.png")


def plot_group_features(data: pd.DataFrame) -> None:
    selected = ["feat_hop_length_A", "feat_volume_per_atom_A3", "feat_mobile_ion_density_1e22_cm3", "feat_hop_to_cell_scale_ratio"]
    order = data[GROUP].value_counts().index
    fig, axes = plt.subplots(2, 2, figsize=(13, 8))
    for ax, feature in zip(axes.flat, selected):
        sns.boxplot(data=data, x=GROUP, y=feature, order=order, color=LIGHT_ORANGE, fliersize=0, ax=ax)
        sns.stripplot(data=data, x=GROUP, y=feature, order=order, color=NAVY, size=3, alpha=0.6, ax=ax)
        ax.tick_params(axis="x", rotation=45, labelsize=7)
        ax.set_xlabel("")
        ax.set_ylabel(feature.replace("feat_", ""))
    fig.suptitle("Selected physical descriptors across connected groups", color=NAVY, fontweight="bold")
    fig.tight_layout()
    savefig(fig, "08_group_feature_distributions.png")


def plot_association_decomposition(associations: pd.DataFrame) -> None:
    order = associations.sort_values("spearman_rho").descriptor
    plot = associations.set_index("descriptor").loc[order]
    y = np.arange(len(plot))
    fig, ax = plt.subplots(figsize=(10, 8))
    ax.scatter(plot.spearman_rho, y, color=ORANGE, label="Pooled", s=35)
    ax.scatter(plot.within_group_centered_spearman, y, color=BLUE, label="Within-group centered", s=28)
    ax.scatter(plot.between_group_mean_spearman, y, color=NAVY, marker="x", label="Between group means", s=35)
    for index in range(len(plot)):
        ax.plot([plot.spearman_rho.iloc[index], plot.within_group_centered_spearman.iloc[index]], [index, index], color=LIGHT_GRAY, linewidth=0.8, zorder=0)
    ax.axvline(0, color=GRAY, linewidth=0.8)
    ax.set_yticks(y)
    ax.set_yticklabels([name.replace("feat_", "") for name in plot.index], fontsize=7)
    ax.set(xlabel="Spearman association with migration barrier", ylabel="Descriptor", title="Pooled, within-group, and between-group associations")
    ax.legend(frameon=False, ncol=3, loc="lower right")
    fig.tight_layout()
    savefig(fig, "09_pooled_within_between_associations.png")


def plot_outlier_sensitivity(data: pd.DataFrame, outliers: pd.DataFrame, associations: pd.DataFrame) -> None:
    records = outliers.loc[outliers.analysis_level == "record"].copy()
    groups = outliers.loc[outliers.analysis_level == "group_omission"].copy()
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    sns.scatterplot(data=records, x="leverage_standardized_feature_space", y="target_robust_z", hue="connected_group", palette=GROUP_COLORS, legend=False, s=45, alpha=0.8, ax=axes[0])
    axes[0].axvline(records.leverage_threshold_2p_over_n.iloc[0], color=ORANGE, linestyle="--", label="2p/n screen")
    axes[0].axhline(3.5, color=GRAY, linestyle=":")
    axes[0].axhline(-3.5, color=GRAY, linestyle=":")
    axes[0].set(title="Record-level leverage and robust target extremes", xlabel="Descriptive leverage in standardized feature space", ylabel="Robust target z-score")
    axes[0].legend(frameon=False)
    groups = groups.sort_values("max_abs_spearman_change_across_features")
    axes[1].barh(groups.subject_id, groups.max_abs_spearman_change_across_features, color=[ORANGE if g == "A-C01" else BLUE for g in groups.subject_id])
    axes[1].set(title="Largest feature-association shift after omitting each group", xlabel="Maximum absolute change in Spearman ρ", ylabel="Omitted group")
    fig.tight_layout()
    savefig(fig, "10_outlier_and_group_sensitivity.png")


def plot_interactions(data: pd.DataFrame) -> None:
    selected = ["feat_hop_length_A", "feat_volume_per_atom_A3", "feat_mobile_ion_density_1e22_cm3"]
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.2))
    for ax, feature in zip(axes, selected):
        for ion, color in [("Li", BLUE), ("Na", ORANGE)]:
            subset = data.loc[data[ION] == ion]
            ax.scatter(subset[feature], subset[TARGET], color=color, alpha=0.65, s=25, label=ion)
            add_trend(ax, subset[feature], subset[TARGET], color)
        ax.set_xlabel(feature.replace("feat_", ""))
        ax.set_ylabel("Migration barrier (eV)")
        ax.set_title("Ion-specific descriptive trends")
    axes[0].legend(frameon=False)
    fig.suptitle("Selected ion × geometry/packing interactions", color=NAVY, fontweight="bold")
    fig.tight_layout()
    savefig(fig, "11_selected_interactions.png")


def plot_feature_space(data: pd.DataFrame, scores: np.ndarray, explained: np.ndarray) -> None:
    plot = data[[GROUP, ION]].copy()
    plot["PC1"] = scores[:, 0]
    plot["PC2"] = scores[:, 1]
    fig, ax = plt.subplots(figsize=(9, 6))
    sns.scatterplot(data=plot, x="PC1", y="PC2", hue=GROUP, style=ION, palette=GROUP_COLORS, s=65, alpha=0.8, ax=ax)
    centroids = plot.groupby(GROUP)[["PC1", "PC2"]].mean()
    for group, row in centroids.iterrows():
        ax.annotate(group, (row.PC1, row.PC2), color=NAVY, fontsize=7, fontweight="bold")
    ax.set(
        title="Temporary standardized feature-space projection (EDA only)",
        xlabel=f"PC1 ({explained[0]:.1%} variance)",
        ylabel=f"PC2 ({explained[1]:.1%} variance)",
    )
    ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left", frameon=False, fontsize=7)
    fig.tight_layout()
    savefig(fig, "12_group_feature_space_coverage.png")


def fmt(value: float, digits: int = 3) -> str:
    return "NA" if not np.isfinite(value) else f"{value:.{digits}f}"


def write_report(
    data: pd.DataFrame,
    registry: pd.DataFrame,
    features: list[str],
    target_stats: pd.DataFrame,
    group_stats: pd.DataFrame,
    feature_stats: pd.DataFrame,
    correlations: pd.DataFrame,
    associations: pd.DataFrame,
    outliers: pd.DataFrame,
    hypotheses: pd.DataFrame,
    variance: dict[str, float],
    condition: float,
    rank: int,
    explained: np.ndarray,
    input_hashes: dict[str, str],
) -> None:
    overall = target_stats.iloc[0]
    top_assoc = associations.reindex(associations.spearman_rho.abs().sort_values(ascending=False).index).head(8)
    top_pairs = correlations.loc[correlations.feature_1 != correlations.feature_2].sort_values("absolute_spearman_rho", ascending=False).head(12)
    simpson = associations.loc[associations.simpson_sign_reversal_flag]
    nonlinear = associations.loc[associations.nonlinearity_screen_increment_ge_0_10]
    stable = associations.loc[
        associations.stable_spearman_sign_across_logo
        & (associations.spearman_rho.abs() >= 0.3)
        & (associations.spearman_group_bootstrap_ci_low * associations.spearman_group_bootstrap_ci_high > 0)
    ]
    record_outliers = outliers.loc[outliers.analysis_level == "record"]
    exact_extremes = record_outliers.loc[record_outliers.target_iqr_outlier | record_outliers.high_leverage_flag]
    target_extremes = record_outliers.loc[record_outliers.target_iqr_outlier].sort_values("migration_barrier_eV", ascending=False)
    leverage_extremes = record_outliers.loc[record_outliers.high_leverage_flag].sort_values("leverage_standardized_feature_space", ascending=False)
    group_omissions = outliers.loc[outliers.analysis_level == "group_omission"].sort_values("max_abs_spearman_change_across_features", ascending=False)
    target_extreme_text = "; ".join(
        f"`{row.source_record_id}` ({row.migration_barrier_eV:.3f} eV, {row.connected_group})"
        for row in target_extremes.itertuples(index=False)
    )
    leverage_extreme_text = "; ".join(
        f"`{row.source_record_id}` (leverage {row.leverage_standardized_feature_space:.3f}, {row.connected_group})"
        for row in leverage_extremes.head(6).itertuples(index=False)
    )
    most_influential_group = group_omissions.iloc[0]
    dominant_share = group_stats.dataset_share.max()
    dominant_group = group_stats.loc[group_stats.dataset_share.idxmax(), "connected_group"]
    small_groups = int((group_stats.n_paths < 4).sum())
    crystal = data.groupby("crystal_class")[TARGET].agg(["count", "mean", "median", "std", "min", "max"]).sort_values("count", ascending=False)

    top_assoc_md = "\n".join(
        f"| `{row.descriptor}` | {row.spearman_rho:.3f} | {row.within_group_centered_spearman:.3f} | {row.between_group_mean_spearman:.3f} | [{row.logo_spearman_min:.3f}, {row.logo_spearman_max:.3f}] |"
        for row in top_assoc.itertuples(index=False)
    )
    top_pairs_md = "\n".join(
        f"| `{row.feature_1}` | `{row.feature_2}` | {row.pearson_r:.3f} | {row.spearman_rho:.3f} | {row.kendall_tau:.3f} |"
        for row in top_pairs.itertuples(index=False)
    )
    crystal_md = "\n".join(
        f"| {index} | {int(row['count'])} | {row['mean']:.3f} | {row['median']:.3f} | {fmt(row['std'])} | {row['min']:.3f}–{row['max']:.3f} |"
        for index, row in crystal.iterrows()
    )
    hypothesis_md = "\n".join(
        f"### {row.hypothesis_id}. {row.hypothesis}\n\n- **Pattern:** {row.observed_pattern}\n- **Mechanism:** {row.possible_physical_mechanism}\n- **Alternative:** {row.alternative_explanations}\n- **Limitation:** {row.current_dataset_limitations}\n- **Feature implication:** {row.future_feature_engineering}\n"
        for row in hypotheses.itertuples(index=False)
    )
    stable_text = ", ".join(f"`{name}`" for name in stable.descriptor) if len(stable) else "none"
    simpson_text = ", ".join(f"`{name}`" for name in simpson.descriptor) if len(simpson) else "none under the prespecified |ρ| ≥ 0.2 sign-reversal screen"
    nonlinear_text = ", ".join(f"`{name}`" for name in nonlinear.descriptor) if len(nonlinear) else "none under the descriptive ΔR² ≥ 0.10 screen"

    report = f"""# Checkpoint 13 — Comprehensive EDA of DFT Cathode Migration Barriers

## Decision summary

All 71 frozen DFT paths, all 27 canonical descriptors, and all 11 connected validation groups were analyzed without changing the Checkpoint 12 data. The EDA confirms that the dataset contains useful bulk, compositional, and enumerated-path information, but the small and highly unbalanced set of independent groups, strong descriptor dependence, and absence of exact local migration geometry limit mechanistic conclusions and future model complexity.

No XGBoost or other predictive model was trained. No row was removed, no value was imputed, and the canonical features and target were not normalized, standardized, or transformed. Temporary standardization was used only for multicollinearity, leverage, and a two-dimensional feature-space visualization; it was never written back to the canonical dataset.

## 1. Preflight and provenance

- Canonical dimensions: **{len(data)} paths × {data.shape[1]} columns**.
- Canonical predictive descriptors: **{len(features)}**, each complete and finite for all 71 paths.
- Validation units: **{data[GROUP].nunique()} connected framework/paper groups**.
- Mobile ions: **{int((data[ION] == 'Li').sum())} Li** and **{int((data[ION] == 'Na').sum())} Na** paths.
- Checkpoint 12 audit: **124 PASS and one WARN**. The WARN is unchanged: exact endpoints and NEB paths are unavailable for all 71 records.
- Structure status: every record remains Tier D composition-only correspondence. MP formula candidates and unmatched UMA paths were not used as structural substitutes.

Input hashes are recorded by the script and the analysis is deterministic with seed {SEED}. The nine output tables are flat, machine-readable CSV files; figures use UIUC Navy and Orange.

## 2. Target distribution

The overall migration barrier has mean **{overall.mean_eV:.3f} eV**, median **{overall.median_eV:.3f} eV**, standard deviation **{overall.std_eV:.3f} eV**, and IQR **{overall.iqr_eV:.3f} eV**. Values range from **{overall.minimum_eV:.3f} to {overall.maximum_eV:.3f} eV**. Bias-corrected skewness is **{overall.skewness_bias_corrected:.3f}** and excess kurtosis is **{overall.excess_kurtosis_bias_corrected:.3f}**; therefore a Gaussian assumption is not adopted. The default KDE peak screen finds **{int(overall.kde_peak_count_bandwidth_sensitive)}** peak(s), but this is bandwidth-sensitive and is not formal evidence of separate populations.

The IQR rule flags **{int(overall.iqr_outlier_count)}** target observations and the |robust z| > 3.5 screen flags **{int(overall.absolute_robust_z_gt_3_5_count)}**. These are review flags only. The group-cluster bootstrap 95% interval is **[{overall.mean_group_bootstrap_ci_low_eV:.3f}, {overall.mean_group_bootstrap_ci_high_eV:.3f}] eV** for the mean and **[{overall.median_group_bootstrap_ci_low_eV:.3f}, {overall.median_group_bootstrap_ci_high_eV:.3f}] eV** for the median; only 11 clusters make these intervals approximate.

Li and Na have medians of **{target_stats.loc[target_stats.population == 'Li', 'median_eV'].iloc[0]:.3f}** and **{target_stats.loc[target_stats.population == 'Na', 'median_eV'].iloc[0]:.3f} eV**, respectively. The unadjusted Mann–Whitney p-value is **{overall.mann_whitney_p_unadjusted:.3g}** and Cliff's delta (Li versus Na) is **{overall.cliffs_delta_li_vs_na:.3f}**. This comparison is chemically confounded because ion identity is not balanced independently of group and framework.

![Target distribution](figures/checkpoint13/01_target_distribution.png)

*Figure 1. Histogram/KDE and empirical cumulative distribution of the unchanged DFT barrier target.*

![Mobile-ion comparison](figures/checkpoint13/02_mobile_ion_comparison.png)

*Figure 2. Li/Na barrier distributions and their representation inside connected groups.*

## 3. Connected-group structure

Group **{dominant_group}** contains **{int(group_stats.loc[group_stats.connected_group == dominant_group, 'n_paths'].iloc[0])} paths ({dominant_share:.1%})**. The two largest groups contain **{group_stats.nlargest(2, 'n_paths').dataset_share.sum():.1%}** of all paths, while **{small_groups} of 11 groups** have fewer than four paths. Group-specific correlations for those small groups are explicitly marked unstable.

A descriptive sum-of-squares decomposition assigns **{variance['between_group_fraction_of_ss']:.1%}** to differences among group means and **{variance['within_group_fraction_of_ss']:.1%}** to variation within groups. This is not a causal variance-component estimate, but it confirms that paths cannot be treated as 71 independent chemical environments.

![Group target distributions](figures/checkpoint13/03_group_target_distributions.png)

*Figure 3. Target distributions by the original connected framework/paper validation groups.*

## 4. Individual descriptors

All 27 canonical descriptors have 100% finite coverage. The feature-statistics table also carries the other 16 registry entries—eight unavailable pre-target structural descriptors, two independent low-fidelity descriptors, three post-target mechanistic descriptors, and three metadata/target entries—with blank numerical statistics and explicit exclusion reasons.

Scientific categories were assigned using the registry's definitions, calculation methods, availability, and leakage class, not merely their names:

- **Composition and chemistry:** ion identity and normalized host elemental fractions.
- **Bulk geometry and volume:** cell volume, normalized volume quantities, and the bulk cell-length scale.
- **Migration-path and transport:** reported hop length, nominal ion density/spacing, and normalized hop length.
- **Other derived:** cell composition/count quantities.
- **Unavailable structural, independent low-fidelity, post-target, and metadata:** retained in the registry view but not mixed into the 27-feature numerical matrix.

Sparse elemental fractions are zero-inflated and constrained by compositional closure. Cell-level counts and volumes depend on crystallographic cell convention. Nominal mobile-ion density is not experimental carrier density, and bulk volume is not a local bottleneck descriptor.

![Feature distributions](figures/checkpoint13/04_all_feature_distributions.png)

*Figure 4. Distributions of every canonical descriptor. Discrete and zero-inflated variables are shown without transformation.*

## 5. Correlation, redundancy, and multicollinearity

The standardized 27-feature matrix has numerical rank **{rank} of 27** and a nonzero-singular-value condition number of **{condition:.3g}**. VIF values are reported cautiously: exact/algebraic construction and the host-fraction closure make several VIFs infinite or very large, so VIF is a dependency diagnostic rather than a feature-removal rule.

Top off-diagonal pairs:

| Feature 1 | Feature 2 | Pearson r | Spearman ρ | Kendall τ |
|---|---|---:|---:|---:|
{top_pairs_md}

Cell volume and volume per atom are related but not interchangeable because atom count varies. Mobile-ion density, atomic fraction, count, volume, and the spacing proxy share algebraic inputs. Hop length and the hop-to-cell-scale ratio share a numerator. Host fractions are compositional and cannot vary independently. These relationships can split or destabilize tree-based importance even when both variables remain physically interpretable.

![Correlation heatmaps](figures/checkpoint13/05_clustered_feature_correlation_heatmaps.png)

*Figure 5. Pearson and Spearman matrices in one hierarchical order based on absolute Spearman association.*

![Feature pairs](figures/checkpoint13/07_selected_feature_pair_relationships.png)

*Figure 7. Selected definition-linked feature pairs; correlation alone does not prove redundant predictive information.*

## 6. Descriptor–barrier relationships

The strongest pooled rank associations are summarized below. Within-group values remove each connected group's mean from both feature and target; between-group values use 11 unweighted group means. LOGO ranges recalculate the descriptive correlation after omitting each group.

An `NA` within-group coefficient means that a descriptor has no remaining variation after group centering; it does not indicate missing source data.

| Descriptor | Pooled ρ | Within-group ρ | Between-group ρ | LOGO ρ range |
|---|---:|---:|---:|---:|
{top_assoc_md}

Group-cluster bootstrap confidence intervals, unadjusted p-values, descriptive Benjamini–Hochberg q-values, Kendall statistics, Li/Na-specific associations, and quadratic-versus-linear descriptive R² screens are in `eda_feature_target_associations.csv`. Multiple-testing quantities are provided for transparency, not as proof of physical mechanisms.

The prespecified Simpson sign-reversal screen flags: **{simpson_text}**. The descriptive nonlinear screen flags: **{nonlinear_text}**. Both screens are sensitive to the 11-group composition and are hypothesis generators only.

![All feature-target relationships](figures/checkpoint13/06_all_feature_target_scatterplots.png)

*Figure 6. Every descriptor against the target, colored by ion. Lines are pooled descriptive trends, not trained predictors.*

![Association decomposition](figures/checkpoint13/09_pooled_within_between_associations.png)

*Figure 9. Comparison of pooled, within-group-centered, and between-group rank associations.*

## 7. Chemical-family and coupled effects

Crystal class is context metadata rather than one of the 27 numeric descriptors. Its target summary is:

| Crystal class | Paths | Mean (eV) | Median (eV) | SD (eV) | Range (eV) |
|---|---:|---:|---:|---:|---:|
{crystal_md}

Class differences are inseparable from group, composition, and source coverage in this small dataset. Ion-specific plots for hop length, volume per atom, and nominal mobile-ion density show that pooled slopes can differ by ion, but these are not interaction tests and do not justify separate primary models.

![Group feature distributions](figures/checkpoint13/08_group_feature_distributions.png)

*Figure 8. Selected physical descriptors across groups; narrow ranges in small groups should not be overinterpreted.*

![Selected interactions](figures/checkpoint13/11_selected_interactions.png)

*Figure 11. Descriptive ion-specific trends for three prespecified physical descriptors.*

## 8. Group-aware sensitivity and feature-space coverage

Every feature's pooled Pearson and Spearman association was recalculated after omitting each connected group. Record-level flags combine target robust z-scores, per-feature IQR screens, and leverage in a temporary standardized feature matrix. **{len(exact_extremes)} records** meet at least one target-IQR or high-leverage screen; none is automatically a data error or excluded.

The five IQR target extremes are {target_extreme_text}. High-leverage review flags include {leverage_extreme_text}. These formula/path records should be checked against their cited sources, but their physical extremity alone is not an exclusion reason. Omitting **{most_influential_group.subject_id}** causes the largest single feature-association change (**Δ|ρ|={most_influential_group.max_abs_spearman_change_across_features:.3f}** for `{most_influential_group.most_affected_feature}`) and shifts the remaining target mean by **{most_influential_group.leave_out_target_mean_shift_eV:+.3f} eV**.

The feature-space projection explains **{explained[0]:.1%}** and **{explained[1]:.1%}** of standardized variance on its first two axes. It is an EDA visualization—not a transformed modeling dataset—and shows that several small groups occupy narrow or isolated regions. This supports group-preserving validation and conservative complexity.

![Outlier sensitivity](figures/checkpoint13/10_outlier_and_group_sensitivity.png)

*Figure 10. Record-level extremes and the largest association shift caused by omitting each group.*

![Feature-space coverage](figures/checkpoint13/12_group_feature_space_coverage.png)

*Figure 12. Temporary standardized two-axis projection used only to visualize group coverage.*

## 9. Physical hypotheses

{hypothesis_md}

## 10. Implications for physics-informed XGBoost

1. **Validation governs architecture.** Preserve the 11 connected groups for grouped cross-validation and LOGO sensitivity. Random splits would leak framework/paper-specific information.
2. **Use conservative tree complexity.** Eleven independent groups, one dominant group, and six groups with fewer than four paths do not support a deep or highly tuned ensemble.
3. **Represent ion identity categorically.** Retain Li/Na identity in a combined primary model and examine a small set of physically motivated ion-by-geometry interactions. Separate Li and Na models are more appropriate as secondary sensitivity analyses than as the main analysis.
4. **Organize features into physical blocks.** Composition, bulk packing, path geometry, and mobile-ion occupancy should be interpreted as blocks. Strongly related derived variables may split importance; later comparisons should be prespecified and group-validated, not chosen from this EDA alone.
5. **Do not use post-target features.** Transition-state coordination, path-minimum distance, and target-derived bottleneck quantities remain mechanistic-only. Source IDs, paper IDs, connected groups, and opaque formula strings are not prospective inputs.
6. **Treat nonlinear screens as hypotheses.** Descriptors with quadratic screens or ion-specific slope differences deserve limited interaction testing, but the present sample cannot support broad interaction expansion.
7. **Monotonic constraints are not yet strongly supported.** Features meeting the stringent exploratory sign/cluster-bootstrap screen are: **{stable_text}**. Even these are not sufficient for a monotonic constraint without a defensible physical direction and grouped-model sensitivity analysis.
8. **The largest physics gap is local geometry.** Exact stable-site coordination, anion arrangement, and bottleneck geometry are unavailable for all 71 paths. Bulk volume descriptors must not be described as direct local bottleneck measurements.

## 11. Limitations

- The 71 paths correspond to only 11 connected chemical/source environments and are highly unbalanced.
- Multiple paths within a group are correlated; nominal path count overstates independent evidence.
- Source-paper effects and framework chemistry are connected in the grouping and cannot be cleanly separated.
- Elemental fractions are sparse and compositionally constrained.
- Cell size/count descriptors depend on crystallographic representation.
- No exact DFT endpoint or NEB geometry is available, preventing local coordination and bottleneck analysis.
- Bootstrap intervals contain only 11 resampling clusters and should be interpreted as rough uncertainty summaries.
- Correlations, p-values, q-values, nonlinear screens, and interaction plots are exploratory and non-causal.

## 12. Reproducibility and deliverables

Run:

```bash
python results/ml/checkpoint13_comprehensive_eda.py
```

The script validates all frozen inputs before analysis, uses seed {SEED}, and regenerates nine CSV tables and 12 figures. Software: Python {platform.python_version()}, pandas {pd.__version__}, NumPy {np.__version__}, SciPy {scipy.__version__}, Matplotlib {matplotlib.__version__}, and seaborn {sns.__version__}.

Input SHA-256 hashes:

"""
    for name, digest in input_hashes.items():
        report += f"- `{name}`: `{digest}`\n"
    report += """

Checkpoint 13 stops here. No modeling, hyperparameter optimization, feature ablation, or predictive feature selection was performed.
"""
    REPORT_OUT.write_text(report, encoding="utf-8")


def main() -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    setup_plotting()
    rng = np.random.default_rng(SEED)
    data, registry, features, input_hashes = validate_inputs()

    target_stats = build_target_statistics(data, rng)
    z, scores, explained, rank = standardized_feature_space(data, features)
    group_stats, variance = build_group_statistics(data, scores)
    vifs, condition, vif_rank = vif_values(data, features)
    if vif_rank != rank:
        raise ValueError("Inconsistent standardized feature-matrix rank")
    feature_stats = build_feature_statistics(data, registry, features, vifs)
    correlations, pearson, spearman, kendall = build_feature_correlations(data, features)
    associations = build_feature_target_associations(data, features, rng)
    group_feature, group_associations = build_group_feature_tables(data, features)
    outliers = build_outlier_sensitivity(data, features, associations, z)
    hypotheses = build_hypotheses(data, target_stats, associations, correlations, variance)

    target_stats.to_csv(TARGET_STATS_OUT, index=False)
    group_stats.to_csv(GROUP_STATS_OUT, index=False)
    feature_stats.to_csv(FEATURE_STATS_OUT, index=False)
    correlations.to_csv(FEATURE_CORR_OUT, index=False)
    associations.to_csv(FEATURE_TARGET_OUT, index=False)
    group_feature.to_csv(GROUP_FEATURE_OUT, index=False)
    group_associations.to_csv(GROUP_ASSOC_OUT, index=False)
    outliers.to_csv(OUTLIER_OUT, index=False)
    hypotheses.to_csv(HYPOTHESES_OUT, index=False)

    plot_target_distribution(data, target_stats)
    plot_mobile_ion(data)
    plot_group_targets(data)
    plot_feature_distributions(data, features)
    plot_correlations(pearson, spearman)
    plot_feature_target_matrix(data, features, associations)
    plot_feature_pairs(data)
    plot_group_features(data)
    plot_association_decomposition(associations)
    plot_outlier_sensitivity(data, outliers, associations)
    plot_interactions(data)
    plot_feature_space(data, scores, explained)

    write_report(
        data, registry, features, target_stats, group_stats, feature_stats,
        correlations, associations, outliers, hypotheses, variance, condition,
        rank, explained, input_hashes,
    )

    expected_shapes = {
        TARGET_STATS_OUT: (3, 25),
        GROUP_STATS_OUT: (11, 22),
        FEATURE_STATS_OUT: (43, 35),
        FEATURE_CORR_OUT: (378, 13),
        FEATURE_TARGET_OUT: (27, 39),
        GROUP_FEATURE_OUT: (297, 15),
        GROUP_ASSOC_OUT: (297, 11),
        OUTLIER_OUT: (109, len(outliers.columns)),
        HYPOTHESES_OUT: (7, 10),
    }
    for path, expected in expected_shapes.items():
        observed = pd.read_csv(path).shape
        if observed != expected:
            raise ValueError(f"Unexpected shape for {path.name}: {observed}, expected {expected}")
    figures = sorted(FIGURES.glob("*.png"))
    if len(figures) != 12 or any(path.stat().st_size < 20_000 for path in figures):
        raise ValueError("Expected 12 nontrivial Checkpoint 13 figures")
    print("Checkpoint 13 complete")
    for path in [
        TARGET_STATS_OUT, GROUP_STATS_OUT, FEATURE_STATS_OUT, FEATURE_CORR_OUT,
        FEATURE_TARGET_OUT, GROUP_FEATURE_OUT, GROUP_ASSOC_OUT, OUTLIER_OUT,
        HYPOTHESES_OUT, REPORT_OUT,
    ]:
        print(f"{path.relative_to(ROOT)} | {path.stat().st_size} bytes | {sha256(path)}")
    print(f"{len(figures)} figures in {FIGURES.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
