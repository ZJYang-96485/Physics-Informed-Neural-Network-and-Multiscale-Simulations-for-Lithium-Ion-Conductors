#!/usr/bin/env python3
"""Checkpoint 13B: report-ready figures from the frozen Checkpoint 13 EDA.

The script creates six curated figures in PNG, PDF, and SVG formats, plus a
machine-readable manifest and a Markdown figure guide. It reads the canonical
Checkpoint 12 dataset and existing Checkpoint 13 tables, performs no model
training or new inferential tests, and never modifies the source files.
"""
from __future__ import annotations

import hashlib
import os
import platform
import xml.etree.ElementTree as ET
from pathlib import Path

_MPL_CACHE = Path("/tmp/codex-matplotlib-cache")
_MPL_CACHE.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(_MPL_CACHE))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import numpy as np
import pandas as pd
from PIL import Image
import seaborn as sns


ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "results/ml"
SOURCE_FIGURES = RESULTS / "figures/checkpoint13"
OUTPUT_DIR = RESULTS / "figures/checkpoint13_report"

DATA_PATH = RESULTS / "dft_cathode_modeling_dataset_v1.csv"
REGISTRY_PATH = RESULTS / "dft_cathode_feature_registry_v1.csv"
GROUP_MANIFEST_PATH = RESULTS / "dft_cathode_group_manifest_v1.csv"
TARGET_STATS_PATH = RESULTS / "eda_target_statistics.csv"
GROUP_STATS_PATH = RESULTS / "eda_group_statistics.csv"
FEATURE_STATS_PATH = RESULTS / "eda_feature_statistics.csv"
CORRELATIONS_PATH = RESULTS / "eda_feature_correlations.csv"
ASSOCIATIONS_PATH = RESULTS / "eda_feature_target_associations.csv"
GROUP_FEATURE_PATH = RESULTS / "eda_group_feature_summary.csv"
GROUP_ASSOC_PATH = RESULTS / "eda_group_feature_target_associations.csv"
OUTLIER_PATH = RESULTS / "eda_outlier_sensitivity.csv"
HYPOTHESES_PATH = RESULTS / "eda_physical_hypotheses.csv"
EDA_REPORT_PATH = RESULTS / "Day11_Comprehensive_DFT_Cathode_EDA.md"
EDA_SCRIPT_PATH = RESULTS / "checkpoint13_comprehensive_eda.py"

MANIFEST_PATH = RESULTS / "figure_manifest.csv"
GUIDE_PATH = RESULTS / "Day11_EDA_Report_Figure_Guide.md"
SCRIPT_PATH = Path(__file__).resolve()

TARGET = "migration_barrier_eV"
GROUP = "connected_group"
ION = "mobile_ion"
SEED = 40413

# University of Illinois visual identity.
NAVY = "#13294B"
ORANGE = "#FF5F05"
BLUE = "#1D58A7"
LIGHT_BLUE = "#A9C7E8"
LIGHT_ORANGE = "#FDD5BF"
DARK_GRAY = "#4B4F54"
MID_GRAY = "#8A8D8F"
LIGHT_GRAY = "#D9D9D9"
PALE_GRAY = "#F2F2F2"

FIGURES = [
    {
        "number": 1,
        "base": "Figure_01_Migration_Barrier_Distribution",
        "title": "Migration-barrier distribution",
        "size": (6.75, 3.05),
        "source": "dft_cathode_modeling_dataset_v1.csv; eda_target_statistics.csv",
        "statistics": "n=71; mean=0.572 eV; median=0.479 eV; SD=0.383 eV; range=0.110-2.308 eV; skewness=1.977",
        "panels": "(a) count histogram with observation rug, mean, and median; (b) empirical cumulative distribution",
        "message": "The DFT migration-barrier target is strongly right-skewed, with the mean above the median and a long high-barrier tail.",
        "caveat": "The histogram and ECDF describe one finite dataset; no Gaussian or multimodal distribution is assumed.",
        "location": "Results - Dataset overview and target distribution",
        "discussion": "The migration-barrier distribution is strongly right-skewed: most paths lie below 0.7 eV, whereas a small high-barrier tail raises the mean above the median. This asymmetry should be preserved in error analysis rather than hidden by a Gaussian assumption.",
        "caption": "Distribution of DFT migration barriers for all 71 cathode migration paths. (a) Histogram of the original observations with a rug showing every path; dashed and dotted lines mark the median (0.479 eV) and mean (0.572 eV), respectively. (b) Empirical cumulative distribution of the same 71 values. Barriers span 0.110-2.308 eV and the positive skewness (1.977) reflects a long high-barrier tail. No Gaussian or multimodal distribution is assumed.",
    },
    {
        "number": 2,
        "base": "Figure_02_Geometric_Descriptors_vs_Migration_Barrier",
        "title": "Geometric descriptors versus migration barrier",
        "size": (6.75, 2.75),
        "source": "dft_cathode_modeling_dataset_v1.csv; eda_feature_target_associations.csv",
        "statistics": "pooled Spearman rho: hop length=0.240, normalized hop=0.235, ion density=0.229; within-group rho: 0.357, 0.320, 0.151",
        "panels": "(a) hop length; (b) hop-to-cell-scale ratio; (c) nominal mobile-ion density",
        "message": "The three prespecified bulk/path descriptors have weak and non-universal associations with DFT migration barriers.",
        "caveat": "A-C01 is outlined because it contains 45.1% of paths; the descriptors are bulk or endpoint-distance proxies, not local bottleneck measurements.",
        "location": "Results - Descriptor-barrier relationships",
        "discussion": "Hop length, normalized hop length, and nominal mobile-ion density exhibit only weak pooled rank associations with the DFT barrier. Their group-sensitive behavior does not support monotonic constraints, and the bulk descriptors must not be interpreted as direct measures of local transition-state geometry.",
        "caption": "Relationships between selected geometric or nominal transport descriptors and the DFT migration barrier for all 71 paths. (a) Hop length, (b) hop length normalized by the bulk cell-length scale, and (c) nominal occupied mobile-ion density. Li paths are blue circles and Na paths are orange triangles; black outlines identify A-C01, the dominant connected group (32 paths). Each panel reports the pooled and within-group-centered Spearman coefficients. All associations are weak and descriptive; no line represents a trained model, and these bulk descriptors do not directly measure local migration bottlenecks.",
    },
    {
        "number": 3,
        "base": "Figure_03_Descriptor_Correlation_and_Redundancy",
        "title": "Descriptor correlation and redundancy",
        "size": (6.75, 5.25),
        "source": "dft_cathode_modeling_dataset_v1.csv; eda_feature_correlations.csv",
        "statistics": "Spearman rho: density-spacing=-1.000; cell volume-cell scale=1.000; cell volume-host count=0.989",
        "panels": "single lower-triangular Spearman heatmap for ten selected definition-linked descriptors",
        "message": "Several descriptors are algebraically or definitionally related, so a larger feature count does not imply more independent physical information.",
        "caveat": "High rank correlation indicates overlap but does not by itself prove equal predictive or mechanistic value.",
        "location": "Results - Descriptor redundancy and feature representation",
        "discussion": "The selected descriptor block contains exact or near-exact rank relationships, including density versus its spacing proxy and cell volume versus its cube-root length scale. Future model interpretation should therefore treat these descriptors as physical blocks and avoid counting split tree importance as independent evidence.",
        "caption": "Spearman rank-correlation heatmap for ten selected path, concentration, and bulk-cell descriptors across all 71 paths. Orange outlines mark three important definition-linked relationships: mobile-ion density versus the mean-spacing proxy (rho=-1.000), cell volume versus cell-length scale (rho=1.000), and cell volume versus host atom count (rho=0.989). The diverging scale is centered at zero. Strong rank correlation indicates overlapping information or shared construction but does not establish complete physical or predictive redundancy.",
    },
    {
        "number": 4,
        "base": "Figure_04_Groupwise_Migration_Barriers",
        "title": "Migration barriers across connected groups",
        "size": (6.75, 3.25),
        "source": "dft_cathode_modeling_dataset_v1.csv; eda_group_statistics.csv",
        "statistics": "11 groups; A-C01 n=32 (45.1%); two largest groups=59.2%; six groups have n<4",
        "panels": "individual path observations with group median and interquartile range",
        "message": "The connected chemical/source groups are highly imbalanced, and several are too small for stable group-specific estimates.",
        "caveat": "Groups combine framework and paper connectivity; narrow ranges in small groups do not establish intrinsically narrow material-family behavior.",
        "location": "Results - Group structure and validation design",
        "discussion": "The dataset is dominated by A-C01, while six groups contain fewer than four observations. This imbalance reduces the effective number of independent chemical environments and requires group-preserving validation rather than random path-level splitting.",
        "caption": "DFT migration barriers across the 11 original connected framework/paper groups. Every path is shown; thick horizontal bars mark group medians and vertical bars show interquartile ranges. Sample sizes are printed below each group. A-C01 is highlighted in orange because its 32 paths represent 45.1% of the dataset, whereas six groups contain fewer than four paths. Small-group distributions and correlations should therefore be interpreted cautiously.",
    },
    {
        "number": 5,
        "base": "Figure_05_Group_Sensitivity",
        "title": "Group-composition sensitivity",
        "size": (6.75, 3.35),
        "source": "eda_outlier_sensitivity.csv; eda_feature_target_associations.csv",
        "statistics": "A-C01 maximum absolute Spearman change=0.384 for host V fraction; selected descriptor LOGO sensitivity ranges shown",
        "panels": "(a) maximum association change after omitting each group; (b) pooled selected associations and leave-one-group-out ranges",
        "message": "Pooled associations depend on which chemical/source groups are represented, with A-C01 exerting the largest overall influence.",
        "caveat": "The min-max bars are sensitivity ranges across 11 omissions, not confidence intervals or prediction errors.",
        "location": "Results - Robustness and group-aware interpretation",
        "discussion": "Omitting A-C01 produces the largest change in the descriptor-barrier association matrix. Even the leading geometric associations vary across leave-one-group-out recalculations, demonstrating that pooled coefficients should not be treated as universal material laws.",
        "caption": "Sensitivity of descriptor-barrier associations to connected-group composition. (a) Maximum absolute change in any feature-target Spearman coefficient after omitting each group; this metric is an association sensitivity measure, not prediction error. A-C01 produces the largest change (0.384, affecting host vanadium fraction). (b) Pooled Spearman coefficients for four prespecified descriptors (points) and their minimum-maximum values across the 11 leave-one-group-out recalculations (horizontal bars). These bars are sensitivity ranges, not confidence intervals; A-C01 is the most influential omission for all four displayed descriptors.",
    },
    {
        "number": 6,
        "base": "Figure_06_Li_Na_Migration_Barrier_Comparison",
        "title": "Li versus Na migration barriers and group coverage",
        "size": (6.75, 3.25),
        "source": "dft_cathode_modeling_dataset_v1.csv; eda_target_statistics.csv; dft_cathode_group_manifest_v1.csv",
        "statistics": "Li n=38, median=0.435 eV; Na n=33, median=0.590 eV; Mann-Whitney p=0.0787; Cliff delta=-0.244",
        "panels": "(a) ion-stratified observations with median and interquartile range; (b) Li/Na path counts by connected group",
        "message": "Na has a higher observed median in this dataset, but framework/group coverage differs substantially between ions.",
        "caveat": "The unadjusted comparison is confounded by group and chemistry and does not establish an intrinsic universal Li/Na difference.",
        "location": "Results or Supplementary Information - Mobile-ion comparison",
        "discussion": "The observed Na median exceeds the Li median, but the ions occupy different connected groups and chemical families. The comparison is therefore descriptive and should motivate ion-aware modeling rather than a universal claim that Na migration barriers are intrinsically higher.",
        "caption": "Observed Li and Na migration barriers and their connected-group coverage. (a) All Li (n=38) and Na (n=33) paths with medians and interquartile ranges; observed medians are 0.435 and 0.590 eV, respectively. The unadjusted Mann-Whitney p-value is 0.0787 and Cliff's delta (Li versus Na) is -0.244. (b) Numbers of Li and Na paths in each of the 11 connected groups. Because ion identity is unevenly distributed across framework/paper groups, the observed difference is confounded and does not establish an intrinsic universal Li/Na barrier difference.",
    },
]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def source_files() -> list[Path]:
    cp12 = [
        RESULTS / "Day10_DFT_Data_Consolidation_and_Readiness.md",
        RESULTS / "checkpoint12_data_consolidation.py",
        RESULTS / "dft_cathode_modeling_dataset_v1.csv",
        RESULTS / "dft_cathode_feature_registry_v1.csv",
        RESULTS / "dft_cathode_path_manifest_v1.csv",
        RESULTS / "dft_cathode_group_manifest_v1.csv",
        RESULTS / "dft_cathode_structure_recovery_status_v1.csv",
        RESULTS / "dft_cathode_data_quality_audit_v1.csv",
    ]
    cp13 = [
        EDA_REPORT_PATH,
        EDA_SCRIPT_PATH,
        TARGET_STATS_PATH,
        GROUP_STATS_PATH,
        FEATURE_STATS_PATH,
        CORRELATIONS_PATH,
        ASSOCIATIONS_PATH,
        GROUP_FEATURE_PATH,
        GROUP_ASSOC_PATH,
        OUTLIER_PATH,
        HYPOTHESES_PATH,
    ]
    originals = sorted(SOURCE_FIGURES.glob("*.png"))
    paths = cp12 + cp13 + originals
    missing = [str(path) for path in paths if not path.exists()]
    if missing:
        raise FileNotFoundError(f"Missing authoritative source files: {missing}")
    return paths


def setup_style() -> None:
    sns.set_theme(style="whitegrid", context="paper")
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 8,
        "axes.titlesize": 9,
        "axes.labelsize": 8,
        "xtick.labelsize": 7,
        "ytick.labelsize": 7,
        "legend.fontsize": 7,
        "axes.titleweight": "semibold",
        "axes.edgecolor": DARK_GRAY,
        "axes.linewidth": 0.7,
        "grid.color": "#E6E6E6",
        "grid.linewidth": 0.6,
        "figure.dpi": 150,
        "savefig.dpi": 300,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
        "svg.hashsalt": "checkpoint13_report_v1",
    })


def panel_label(ax: plt.Axes, label: str) -> None:
    ax.text(-0.12, 1.06, label, transform=ax.transAxes, fontsize=10, fontweight="bold", color=NAVY, va="top")


def clean_axis(ax: plt.Axes) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, axis="y", color="#E6E6E6", linewidth=0.6)
    ax.grid(False, axis="x")


def save_all(fig: plt.Figure, base: str) -> dict[str, Path]:
    paths = {
        "png": OUTPUT_DIR / f"{base}.png",
        "pdf": OUTPUT_DIR / f"{base}.pdf",
        "svg": OUTPUT_DIR / f"{base}.svg",
    }
    fig.savefig(
        paths["png"], dpi=300, facecolor="white", bbox_inches=None, pad_inches=0,
        metadata={"Software": "checkpoint13_report_figures.py"},
    )
    fig.savefig(
        paths["pdf"], facecolor="white", bbox_inches=None, pad_inches=0,
        metadata={"Creator": "checkpoint13_report_figures.py", "CreationDate": None, "ModDate": None},
    )
    fig.savefig(
        paths["svg"], facecolor="white", bbox_inches=None, pad_inches=0,
        metadata={"Creator": "checkpoint13_report_figures.py", "Date": None},
    )
    plt.close(fig)
    return paths


def validate_sources(
    data: pd.DataFrame,
    registry: pd.DataFrame,
    group_manifest: pd.DataFrame,
    target_stats: pd.DataFrame,
    associations: pd.DataFrame,
    outliers: pd.DataFrame,
) -> None:
    features = registry.loc[registry.present_in_canonical_dataset, "descriptor"].tolist()
    if data.shape != (71, 55) or len(features) != 27 or data[GROUP].nunique() != 11:
        raise ValueError("Expected the frozen 71-path, 27-feature, 11-group dataset")
    if data[ION].value_counts().to_dict() != {"Li": 38, "Na": 33}:
        raise ValueError("Unexpected Li/Na counts")
    if len(group_manifest) != 71 or group_manifest[GROUP].nunique() != 11:
        raise ValueError("Group manifest does not preserve all paths/groups")
    overall = target_stats.loc[target_stats.population == "All paths"].iloc[0]
    expected = {
        "mean_eV": 0.572183,
        "median_eV": 0.479,
        "std_eV": 0.382668,
        "minimum_eV": 0.110,
        "maximum_eV": 2.308,
        "skewness_bias_corrected": 1.977118,
    }
    for column, value in expected.items():
        if not np.isclose(float(overall[column]), value, atol=5e-6):
            raise ValueError(f"Unexpected target statistic {column}")
    assoc = associations.set_index("descriptor")
    expected_associations = {
        "feat_hop_length_A": (0.239996, 0.357412),
        "feat_hop_to_cell_scale_ratio": (0.235322, 0.319519),
        "feat_mobile_ion_density_1e22_cm3": (0.228924, 0.151020),
    }
    for feature, (pooled, within) in expected_associations.items():
        if not np.isclose(assoc.loc[feature, "spearman_rho"], pooled, atol=5e-6):
            raise ValueError(f"Unexpected pooled association for {feature}")
        if not np.isclose(assoc.loc[feature, "within_group_centered_spearman"], within, atol=5e-6):
            raise ValueError(f"Unexpected within-group association for {feature}")
    omission = outliers.loc[(outliers.analysis_level == "group_omission") & (outliers.subject_id == "A-C01")].iloc[0]
    if not np.isclose(omission.max_abs_spearman_change_across_features, 0.383626, atol=5e-6):
        raise ValueError("Unexpected A-C01 influence value")


def figure_1(data: pd.DataFrame, target_stats: pd.DataFrame) -> dict[str, Path]:
    info = FIGURES[0]
    overall = target_stats.loc[target_stats.population == "All paths"].iloc[0]
    values = data[TARGET].to_numpy()
    fig, axes = plt.subplots(1, 2, figsize=info["size"], gridspec_kw={"width_ratios": [1.08, 1]})

    bins = np.histogram_bin_edges(values, bins="fd")
    axes[0].hist(values, bins=bins, color=LIGHT_BLUE, edgecolor="white", linewidth=0.8)
    axes[0].scatter(values, np.full_like(values, -0.32), marker="|", s=55, color=NAVY, alpha=0.65, clip_on=False)
    axes[0].axvline(overall.median_eV, color=NAVY, linestyle="--", linewidth=1.5, label=f"Median = {overall.median_eV:.3f} eV")
    axes[0].axvline(overall.mean_eV, color=ORANGE, linestyle=":", linewidth=1.8, label=f"Mean = {overall.mean_eV:.3f} eV")
    axes[0].set(xlabel="Migration barrier (eV)", ylabel="Path count", ylim=(-0.6, None))
    axes[0].legend(frameon=False, loc="upper right")
    axes[0].text(
        0.98, 0.57, f"n = 71\nrange = {overall.minimum_eV:.3f}-{overall.maximum_eV:.3f} eV\nskewness = {overall.skewness_bias_corrected:.3f}",
        transform=axes[0].transAxes, ha="right", va="top", fontsize=7, color=DARK_GRAY,
        bbox={"boxstyle": "round,pad=0.25", "facecolor": "white", "edgecolor": LIGHT_GRAY},
    )
    clean_axis(axes[0])
    panel_label(axes[0], "(a)")

    ordered = np.sort(values)
    cumulative = np.arange(1, len(ordered) + 1) / len(ordered)
    axes[1].step(ordered, cumulative, where="post", color=NAVY, linewidth=1.6)
    axes[1].scatter(ordered, cumulative, color=ORANGE, s=8, alpha=0.55, edgecolor="none")
    axes[1].axvline(overall.median_eV, color=NAVY, linestyle="--", linewidth=1.0, alpha=0.8)
    axes[1].set(xlabel="Migration barrier (eV)", ylabel="Cumulative fraction", ylim=(0, 1.02))
    clean_axis(axes[1])
    panel_label(axes[1], "(b)")

    fig.suptitle("Migration-barrier distribution", color=NAVY, fontsize=11, fontweight="bold", y=0.985)
    fig.tight_layout(rect=(0.01, 0.01, 0.99, 0.93), w_pad=2.2)
    return save_all(fig, info["base"])


def scatter_ion_group(ax: plt.Axes, data: pd.DataFrame, feature: str) -> None:
    styles = {"Li": (BLUE, "o"), "Na": (ORANGE, "^")}
    for ion, (color, marker) in styles.items():
        regular = data.loc[(data[ION] == ion) & (data[GROUP] != "A-C01")]
        dominant = data.loc[(data[ION] == ion) & (data[GROUP] == "A-C01")]
        ax.scatter(regular[feature], regular[TARGET], color=color, marker=marker, s=20, alpha=0.65, edgecolor="white", linewidth=0.35, zorder=2)
        ax.scatter(dominant[feature], dominant[TARGET], color=color, marker=marker, s=25, alpha=0.85, edgecolor="black", linewidth=0.65, zorder=3)


def figure_2(data: pd.DataFrame, associations: pd.DataFrame) -> dict[str, Path]:
    info = FIGURES[1]
    assoc = associations.set_index("descriptor")
    panels = [
        ("feat_hop_length_A", "Hop length (Å)"),
        ("feat_hop_to_cell_scale_ratio", "Hop / cell-length scale"),
        ("feat_mobile_ion_density_1e22_cm3", "Nominal mobile-ion density (10^22 cm^-3)"),
    ]
    fig, axes = plt.subplots(1, 3, figsize=info["size"], sharey=True)
    for label, ax, (feature, xlabel) in zip(["(a)", "(b)", "(c)"], axes, panels):
        scatter_ion_group(ax, data, feature)
        row = assoc.loc[feature]
        ax.text(
            0.04, 0.96,
            f"pooled rho = {row.spearman_rho:.3f}\nwithin-group rho = {row.within_group_centered_spearman:.3f}",
            transform=ax.transAxes, ha="left", va="top", fontsize=6.7,
            bbox={"boxstyle": "round,pad=0.2", "facecolor": "white", "edgecolor": LIGHT_GRAY, "alpha": 0.92},
        )
        ax.set_xlabel(xlabel)
        ax.set_ylim(0, 2.45)
        clean_axis(ax)
        panel_label(ax, label)
    axes[0].set_ylabel("Migration barrier (eV)")
    legend = [
        Line2D([0], [0], marker="o", linestyle="", markerfacecolor=BLUE, markeredgecolor="white", markersize=5, label="Li"),
        Line2D([0], [0], marker="^", linestyle="", markerfacecolor=ORANGE, markeredgecolor="white", markersize=5, label="Na"),
        Line2D([0], [0], marker="o", linestyle="", markerfacecolor="white", markeredgecolor="black", markersize=5, label="A-C01 outline"),
    ]
    axes[2].legend(handles=legend, frameon=False, loc="upper right", bbox_to_anchor=(1.03, 0.80))
    fig.suptitle("Selected geometric descriptors show weak barrier associations", color=NAVY, fontsize=10.5, fontweight="bold", y=0.985)
    fig.text(0.5, 0.018, "All 71 paths shown; points with black outlines belong to the dominant A-C01 group.", ha="center", fontsize=6.8, color=DARK_GRAY)
    fig.tight_layout(rect=(0.01, 0.07, 0.99, 0.92), w_pad=1.35)
    return save_all(fig, info["base"])


def figure_3(data: pd.DataFrame) -> dict[str, Path]:
    info = FIGURES[2]
    selected = [
        ("feat_hop_length_A", "Hop length"),
        ("feat_hop_to_cell_scale_ratio", "Normalized hop"),
        ("feat_mobile_ion_count_in_cell", "Mobile-ion count"),
        ("feat_mobile_ion_atomic_fraction", "Mobile-ion fraction"),
        ("feat_mobile_ion_density_1e22_cm3", "Mobile-ion density"),
        ("feat_mobile_ion_mean_spacing_proxy_A", "Spacing proxy"),
        ("feat_cell_volume_A3", "Cell volume"),
        ("feat_host_atom_count_in_cell", "Host atom count"),
        ("feat_volume_per_atom_A3", "Volume / atom"),
        ("feat_cell_length_scale_A", "Cell-length scale"),
    ]
    columns = [item[0] for item in selected]
    labels = [item[1] for item in selected]
    matrix = data[columns].corr(method="spearman")
    expected_pairs = {
        ("feat_mobile_ion_density_1e22_cm3", "feat_mobile_ion_mean_spacing_proxy_A"): -1.0,
        ("feat_cell_volume_A3", "feat_cell_length_scale_A"): 1.0,
        ("feat_cell_volume_A3", "feat_host_atom_count_in_cell"): 0.989152,
    }
    for (first, second), expected in expected_pairs.items():
        if not np.isclose(matrix.loc[first, second], expected, atol=5e-6):
            raise ValueError(f"Unexpected selected-feature correlation: {first}, {second}")

    fig, ax = plt.subplots(figsize=info["size"])
    mask = np.triu(np.ones_like(matrix, dtype=bool), k=1)
    cmap = sns.diverging_palette(245, 15, as_cmap=True)
    sns.heatmap(
        matrix, mask=mask, cmap=cmap, vmin=-1, vmax=1, center=0, annot=True, fmt=".2f",
        square=True, linewidths=0.5, linecolor="white", xticklabels=labels, yticklabels=labels,
        annot_kws={"fontsize": 6.4}, cbar_kws={"label": "Spearman rho", "shrink": 0.74, "pad": 0.03}, ax=ax,
    )
    ax.tick_params(axis="x", rotation=42, labelsize=7)
    ax.tick_params(axis="y", rotation=0, labelsize=7)
    ax.set_xlabel("")
    ax.set_ylabel("")
    index = {feature: i for i, (feature, _) in enumerate(selected)}
    for first, second in expected_pairs:
        row, col = sorted([index[first], index[second]], reverse=True)
        ax.add_patch(Rectangle((col, row), 1, 1, fill=False, edgecolor=ORANGE, linewidth=2.0))
    ax.set_title("Selected descriptor overlap (n = 71)", color=NAVY, fontsize=11, fontweight="bold", pad=12)
    fig.text(
        0.5, 0.01,
        "Orange boxes mark definition-linked pairs. High rank correlation indicates overlap, not necessarily identical predictive value.",
        ha="center", fontsize=7, color=DARK_GRAY,
    )
    fig.tight_layout(rect=(0.01, 0.045, 0.99, 0.99))
    return save_all(fig, info["base"])


def deterministic_jitter(count: int, width: float, seed_offset: int) -> np.ndarray:
    rng = np.random.default_rng(SEED + seed_offset)
    return rng.uniform(-width, width, size=count)


def figure_4(data: pd.DataFrame, group_stats: pd.DataFrame) -> dict[str, Path]:
    info = FIGURES[3]
    order = group_stats.sort_values(["n_paths", "connected_group"], ascending=[False, True]).connected_group.tolist()
    fig, ax = plt.subplots(figsize=info["size"])
    for index, group in enumerate(order):
        subset = data.loc[data[GROUP] == group, TARGET].to_numpy()
        color = ORANGE if group == "A-C01" else BLUE
        if group == "A-C01":
            ax.axvspan(index - 0.42, index + 0.42, color=LIGHT_ORANGE, alpha=0.35, zorder=0)
        x = index + deterministic_jitter(len(subset), 0.16, index)
        ax.scatter(x, subset, s=19, color=color, alpha=0.72, edgecolor="white", linewidth=0.35, zorder=3)
        q1, median, q3 = np.quantile(subset, [0.25, 0.5, 0.75])
        ax.vlines(index, q1, q3, color=NAVY, linewidth=3.0, zorder=4)
        ax.hlines(median, index - 0.20, index + 0.20, color="white", linewidth=3.2, zorder=5)
        ax.hlines(median, index - 0.20, index + 0.20, color=NAVY, linewidth=1.2, zorder=6)
    counts = data[GROUP].value_counts()
    ax.set_xticks(range(len(order)))
    ax.set_xticklabels([f"{group}\nn={counts[group]}" for group in order], rotation=38, ha="right")
    ax.set(xlabel="Connected framework/paper group", ylabel="Migration barrier (eV)", ylim=(0, 2.48))
    ax.set_title("Uneven group representation limits group-specific inference", color=NAVY, fontsize=10.5, fontweight="bold", pad=9)
    ax.text(0.99, 0.97, "Vertical bars: IQR\nHorizontal bars: median", transform=ax.transAxes, ha="right", va="top", fontsize=6.8, color=DARK_GRAY)
    clean_axis(ax)
    fig.tight_layout()
    return save_all(fig, info["base"])


def figure_5(outliers: pd.DataFrame, associations: pd.DataFrame) -> dict[str, Path]:
    info = FIGURES[4]
    omission = outliers.loc[outliers.analysis_level == "group_omission"].copy()
    omission = omission.sort_values("max_abs_spearman_change_across_features", ascending=False)
    selected = [
        ("feat_hop_length_A", "Hop length"),
        ("feat_hop_to_cell_scale_ratio", "Normalized hop"),
        ("feat_mobile_ion_density_1e22_cm3", "Mobile-ion density"),
        ("feat_volume_per_atom_A3", "Volume / atom"),
    ]
    assoc = associations.set_index("descriptor")
    fig, axes = plt.subplots(1, 2, figsize=info["size"], gridspec_kw={"width_ratios": [0.95, 1.18]})

    colors = [ORANGE if group == "A-C01" else BLUE for group in omission.subject_id]
    y = np.arange(len(omission))
    axes[0].barh(y, omission.max_abs_spearman_change_across_features, color=colors, alpha=0.9)
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(omission.subject_id)
    axes[0].invert_yaxis()
    axes[0].set(xlabel="Maximum absolute change in Spearman rho", ylabel="Omitted group")
    axes[0].text(
        omission.iloc[0].max_abs_spearman_change_across_features + 0.008, 0,
        f"{omission.iloc[0].max_abs_spearman_change_across_features:.3f}\n({omission.iloc[0].most_affected_feature.replace('feat_host_fraction_', 'host ')} fraction)",
        va="center", fontsize=6.5, color=DARK_GRAY,
    )
    axes[0].set_xlim(0, omission.max_abs_spearman_change_across_features.max() * 1.32)
    clean_axis(axes[0])
    panel_label(axes[0], "(a)")

    y = np.arange(len(selected))
    for index, (feature, label) in enumerate(selected):
        row = assoc.loc[feature]
        axes[1].hlines(index, row.logo_spearman_min, row.logo_spearman_max, color=BLUE, linewidth=3)
        axes[1].plot(row.spearman_rho, index, marker="o", color=ORANGE, markersize=5, zorder=3)
        axes[1].plot([row.logo_spearman_min, row.logo_spearman_max], [index, index], marker="|", color=NAVY, markersize=8, linestyle="")
        axes[1].text(row.logo_spearman_max + 0.012, index, f"most influential: {row.most_influential_omitted_group_for_spearman}", va="center", fontsize=6.2, color=DARK_GRAY)
    axes[1].axvline(0, color=MID_GRAY, linewidth=0.8)
    axes[1].set_yticks(y)
    axes[1].set_yticklabels([item[1] for item in selected])
    axes[1].invert_yaxis()
    axes[1].set(xlabel="Feature-target Spearman rho", ylabel="")
    axes[1].set_xlim(-0.20, 0.50)
    axes[1].legend(
        handles=[
            Line2D([0], [0], marker="o", linestyle="", color=ORANGE, label="Pooled coefficient"),
            Line2D([0], [0], color=BLUE, linewidth=3, label="LOGO min-max range"),
        ],
        frameon=False, loc="lower left", bbox_to_anchor=(0.0, 1.01), ncol=2,
        borderaxespad=0, columnspacing=1.0, handletextpad=0.5,
    )
    clean_axis(axes[1])
    panel_label(axes[1], "(b)")

    fig.suptitle("Descriptor associations are sensitive to group composition", color=NAVY, fontsize=10.5, fontweight="bold", y=0.985)
    fig.text(0.76, 0.018, "Sensitivity ranges are not confidence intervals.", ha="center", fontsize=6.7, color=DARK_GRAY)
    fig.tight_layout(rect=(0.01, 0.07, 0.99, 0.92), w_pad=2.2)
    return save_all(fig, info["base"])


def figure_6(data: pd.DataFrame, target_stats: pd.DataFrame) -> dict[str, Path]:
    info = FIGURES[5]
    ion_rows = target_stats.set_index("population")
    overall = ion_rows.loc["All paths"]
    fig, axes = plt.subplots(1, 2, figsize=info["size"], gridspec_kw={"width_ratios": [0.82, 1.35]})

    for index, (ion, color, marker) in enumerate([("Li", BLUE, "o"), ("Na", ORANGE, "^")]):
        values = data.loc[data[ION] == ion, TARGET].to_numpy()
        x = index + deterministic_jitter(len(values), 0.12, 100 + index)
        axes[0].scatter(x, values, color=color, marker=marker, s=22, alpha=0.7, edgecolor="white", linewidth=0.35, zorder=3)
        q1, median, q3 = np.quantile(values, [0.25, 0.5, 0.75])
        axes[0].vlines(index, q1, q3, color=NAVY, linewidth=4, zorder=4)
        axes[0].hlines(median, index - 0.20, index + 0.20, color="white", linewidth=3.5, zorder=5)
        axes[0].hlines(median, index - 0.20, index + 0.20, color=NAVY, linewidth=1.3, zorder=6)
    axes[0].set_xticks([0, 1])
    axes[0].set_xticklabels(["Li\nn=38\nmedian=0.435 eV", "Na\nn=33\nmedian=0.590 eV"], fontsize=6.5)
    axes[0].set(xlabel="Mobile ion", ylabel="Migration barrier (eV)", ylim=(0, 2.45))
    axes[0].text(
        0.03, 0.97, f"Mann-Whitney p = {overall.mann_whitney_p_unadjusted:.4f}\nCliff delta (Li vs Na) = {overall.cliffs_delta_li_vs_na:.3f}",
        transform=axes[0].transAxes, ha="left", va="top", fontsize=6.5,
        bbox={"boxstyle": "round,pad=0.2", "facecolor": "white", "edgecolor": LIGHT_GRAY},
    )
    clean_axis(axes[0])
    panel_label(axes[0], "(a)")

    counts = data.groupby([GROUP, ION]).size().unstack(fill_value=0).reindex(columns=["Li", "Na"], fill_value=0)
    order = data[GROUP].value_counts().index.tolist()
    counts = counts.reindex(order)
    x = np.arange(len(order))
    axes[1].bar(x, counts["Li"], color=BLUE, label="Li")
    axes[1].bar(x, counts["Na"], bottom=counts["Li"], color=ORANGE, label="Na")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(order, rotation=42, ha="right")
    axes[1].set(xlabel="Connected framework/paper group", ylabel="Path count")
    axes[1].legend(frameon=False, ncol=2, loc="upper right")
    clean_axis(axes[1])
    panel_label(axes[1], "(b)")

    fig.suptitle("Observed Li/Na difference is confounded by group coverage", color=NAVY, fontsize=10.5, fontweight="bold", y=0.985)
    fig.text(0.5, 0.018, "The unadjusted comparison is descriptive and does not establish an intrinsic universal ion effect.", ha="center", fontsize=6.8, color=DARK_GRAY)
    fig.tight_layout(rect=(0.01, 0.09, 0.99, 0.92), w_pad=2.1)
    return save_all(fig, info["base"])


def validate_figure_files(figure_records: list[dict[str, object]]) -> None:
    for record in figure_records:
        png = Path(record["png_path_abs"])
        pdf = Path(record["pdf_path_abs"])
        svg = Path(record["svg_path_abs"])
        with Image.open(png) as image:
            expected_width = round(float(record["width_in"]) * 300)
            expected_height = round(float(record["height_in"]) * 300)
            if abs(image.width - expected_width) > 15 or abs(image.height - expected_height) > 15:
                raise ValueError(f"Unexpected PNG dimensions for {png.name}: {image.size}")
            record["png_width_px"] = image.width
            record["png_height_px"] = image.height
            record["png_dpi_x"] = round(float(image.info.get("dpi", (0, 0))[0]), 2)
            if image.width < 1900 or image.info.get("dpi", (0, 0))[0] < 295:
                raise ValueError(f"PNG resolution check failed for {png.name}")
        root = ET.parse(svg).getroot()
        if not root.tag.endswith("svg") or "viewBox" not in root.attrib:
            raise ValueError(f"SVG parse/render metadata check failed for {svg.name}")
        if pdf.stat().st_size < 10_000 or svg.stat().st_size < 10_000 or png.stat().st_size < 30_000:
            raise ValueError(f"Nontrivial file-size check failed for {record['base_filename']}")


def write_guide(records: list[dict[str, object]], source_hashes: dict[Path, str]) -> None:
    lines = [
        "# Checkpoint 13B - EDA Report Figure Guide",
        "",
        "## Purpose and design",
        "",
        "These six figures condense the 12 exploratory Checkpoint 13 figures into a connected senior-design report narrative. All numerical values come from the frozen 71-path Checkpoint 12 dataset and existing Checkpoint 13 EDA tables. No model was trained, no observation was removed, and no new inferential test was introduced.",
        "",
        "All figures use UIUC Navy (`#13294B`) and Orange (`#FF5F05`), are 6.75 inches wide, and are exported as 300-dpi PNG, vector PDF, and SVG. The PDF and SVG formats should be used for final typesetting when supported.",
        "",
    ]
    for figure, record in zip(FIGURES, records):
        lines.extend([
            f"## Figure {figure['number']}. {figure['title']}",
            "",
            f"**Files:** `{figure['base']}.png`, `{figure['base']}.pdf`, `{figure['base']}.svg`",
            "",
            f"**Report-ready caption:** {figure['caption']}",
            "",
            f"**Panel explanation:** {figure['panels']}.",
            "",
            f"**Statistics displayed:** {figure['statistics']}.",
            "",
            f"**Main interpretation:** {figure['message']}",
            "",
            f"**Important caveat:** {figure['caveat']}",
            "",
            f"**Recommended location:** {figure['location']}.",
            "",
            f"**Suggested discussion:** {figure['discussion']}",
            "",
            f"**Output hashes:** PNG `{record['png_sha256']}`; PDF `{record['pdf_sha256']}`; SVG `{record['svg_sha256']}`.",
            "",
        ])
    lines.extend([
        "## Quality control",
        "",
        "- Figures 1, 2, 4, and 6 display or encode all 71 paths as required.",
        "- Figures 4, 5, and 6 include all 11 connected groups.",
        "- Figure annotations were validated against the existing target, group, feature-correlation, feature-target, and sensitivity tables.",
        "- The group-sensitivity min-max bars are labeled as leave-one-group-out sensitivity ranges, not confidence intervals.",
        "- No bulk descriptor is described as a direct local bottleneck measurement.",
        "- Source hashes were captured before generation and verified unchanged afterward.",
        "",
        "### Reproducibility",
        "",
        "```bash",
        "python results/ml/checkpoint13_report_figures.py",
        "```",
        "",
        f"Random seed for display jitter: `{SEED}`. Python `{platform.python_version()}`, pandas `{pd.__version__}`, NumPy `{np.__version__}`, Matplotlib `{matplotlib.__version__}`, seaborn `{sns.__version__}`.",
        "",
        "### Authoritative-source hashes",
        "",
    ])
    for path, digest in sorted(source_hashes.items(), key=lambda item: str(item[0])):
        lines.append(f"- `{path.relative_to(ROOT)}`: `{digest}`")
    lines.extend([
        "",
        "Checkpoint 13B stops at figure communication. It does not alter the canonical dataset, original EDA outputs, or modeling strategy.",
        "",
    ])
    GUIDE_PATH.write_text("\n".join(lines), encoding="utf-8")


def write_manifest(records: list[dict[str, object]]) -> None:
    columns = [
        "figure_number", "title", "base_filename", "png_path", "pdf_path", "svg_path",
        "source_data", "statistics_displayed", "panel_summary", "main_message", "key_caveat",
        "recommended_report_location", "suggested_discussion", "caption", "width_in", "height_in",
        "png_dpi", "png_width_px", "png_height_px", "source_path_count", "displayed_path_count",
        "displayed_group_count", "png_sha256", "pdf_sha256", "svg_sha256", "script_sha256",
    ]
    pd.DataFrame(records)[columns].to_csv(MANIFEST_PATH, index=False)


def main() -> None:
    setup_style()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    sources = source_files()
    source_hashes = {path: sha256(path) for path in sources}

    data = pd.read_csv(DATA_PATH)
    registry = pd.read_csv(REGISTRY_PATH)
    group_manifest = pd.read_csv(GROUP_MANIFEST_PATH)
    target_stats = pd.read_csv(TARGET_STATS_PATH)
    group_stats = pd.read_csv(GROUP_STATS_PATH)
    associations = pd.read_csv(ASSOCIATIONS_PATH)
    outliers = pd.read_csv(OUTLIER_PATH)
    validate_sources(data, registry, group_manifest, target_stats, associations, outliers)

    outputs = [
        figure_1(data, target_stats),
        figure_2(data, associations),
        figure_3(data),
        figure_4(data, group_stats),
        figure_5(outliers, associations),
        figure_6(data, target_stats),
    ]

    script_hash = sha256(SCRIPT_PATH)
    displayed_paths = [71, 71, 0, 71, 0, 71]
    displayed_groups = [0, 11, 0, 11, 11, 11]
    records: list[dict[str, object]] = []
    for figure, paths, path_count, group_count in zip(FIGURES, outputs, displayed_paths, displayed_groups):
        record = {
            "figure_number": figure["number"],
            "title": figure["title"],
            "base_filename": figure["base"],
            "png_path": str(paths["png"].relative_to(ROOT)),
            "pdf_path": str(paths["pdf"].relative_to(ROOT)),
            "svg_path": str(paths["svg"].relative_to(ROOT)),
            "png_path_abs": str(paths["png"]),
            "pdf_path_abs": str(paths["pdf"]),
            "svg_path_abs": str(paths["svg"]),
            "source_data": figure["source"],
            "statistics_displayed": figure["statistics"],
            "panel_summary": figure["panels"],
            "main_message": figure["message"],
            "key_caveat": figure["caveat"],
            "recommended_report_location": figure["location"],
            "suggested_discussion": figure["discussion"],
            "caption": figure["caption"],
            "width_in": figure["size"][0],
            "height_in": figure["size"][1],
            "png_dpi": 300,
            "source_path_count": 71,
            "displayed_path_count": path_count,
            "displayed_group_count": group_count,
            "png_sha256": sha256(paths["png"]),
            "pdf_sha256": sha256(paths["pdf"]),
            "svg_sha256": sha256(paths["svg"]),
            "script_sha256": script_hash,
        }
        records.append(record)
    validate_figure_files(records)
    write_guide(records, source_hashes)
    write_manifest(records)

    if pd.read_csv(MANIFEST_PATH).shape != (6, 26):
        raise ValueError("Unexpected figure manifest shape")
    if {path: sha256(path) for path in sources} != source_hashes:
        raise ValueError("A Checkpoint 12/13 source file changed during figure generation")
    expected = {f"{figure['base']}.{extension}" for figure in FIGURES for extension in ["png", "pdf", "svg"]}
    observed = {path.name for path in OUTPUT_DIR.iterdir() if path.is_file()}
    if observed != expected:
        raise ValueError(f"Unexpected report figure files: {sorted(observed ^ expected)}")

    print("Checkpoint 13B figure generation complete")
    for record in records:
        print(
            f"Figure {record['figure_number']}: {record['base_filename']} | "
            f"PNG {record['png_sha256']} | PDF {record['pdf_sha256']} | SVG {record['svg_sha256']}"
        )
    print(f"Manifest: {MANIFEST_PATH.relative_to(ROOT)} | {sha256(MANIFEST_PATH)}")
    print(f"Guide: {GUIDE_PATH.relative_to(ROOT)} | {sha256(GUIDE_PATH)}")
    print(f"Script: {SCRIPT_PATH.relative_to(ROOT)} | {script_hash}")


if __name__ == "__main__":
    main()
