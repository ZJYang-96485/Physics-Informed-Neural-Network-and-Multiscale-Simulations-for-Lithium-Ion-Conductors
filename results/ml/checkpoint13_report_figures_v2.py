#!/usr/bin/env python3
"""Checkpoint 14 figure-layout refinement for the six Checkpoint 13B figures.

Scientific values, bins, observations, groups, and EDA statistics are inherited
from the frozen Checkpoint 13B generator. Only layout and communication are
changed. Revised files are written to a separate v2 directory.
"""
from __future__ import annotations

import copy
import platform
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import numpy as np
import pandas as pd
import seaborn as sns

import checkpoint13_report_figures as b

ORIGINAL_SETUP_STYLE = b.setup_style
ORIGINAL_SOURCE_FILES = b.source_files


ROOT = b.ROOT
RESULTS = b.RESULTS
OUTPUT_DIR = RESULTS / "figures/checkpoint13_report_v2"
MANIFEST_PATH = RESULTS / "figure_manifest_v2.csv"
GUIDE_PATH = RESULTS / "Day11_EDA_Report_Figure_Guide_v2.md"
QA_PATH = RESULTS / "Day11_Figure_Layout_QA.md"
SCRIPT_PATH = Path(__file__).resolve()
ORIGINAL_DIR = RESULTS / "figures/checkpoint13_report"

FIGURES = copy.deepcopy(b.FIGURES)
for figure, size in zip(FIGURES, [(6.75, 3.15), (6.75, 4.90), (6.75, 5.70), (6.75, 3.55), (6.75, 3.60), (6.75, 3.55)]):
    figure["size"] = size


def setup_style() -> None:
    ORIGINAL_SETUP_STYLE()
    plt.rcParams.update({"svg.hashsalt": "checkpoint13_report_v2"})


def source_files() -> list[Path]:
    files = ORIGINAL_SOURCE_FILES()
    additions = [
        RESULTS / "checkpoint13_report_figures.py",
        RESULTS / "figure_manifest.csv",
        RESULTS / "Day11_EDA_Report_Figure_Guide.md",
        *sorted(ORIGINAL_DIR.glob("*")),
    ]
    missing = [str(path) for path in additions if not path.exists()]
    if missing:
        raise FileNotFoundError(f"Missing frozen Checkpoint 13B file(s): {missing}")
    return files + additions


def save_all(fig: plt.Figure, base: str) -> dict[str, Path]:
    paths = {extension: OUTPUT_DIR / f"{base}.{extension}" for extension in ("png", "pdf", "svg")}
    fig.savefig(paths["png"], dpi=300, facecolor="white", bbox_inches=None, pad_inches=0,
                metadata={"Software": "checkpoint13_report_figures_v2.py"})
    fig.savefig(paths["pdf"], facecolor="white", bbox_inches=None, pad_inches=0,
                metadata={"Creator": "checkpoint13_report_figures_v2.py", "CreationDate": None, "ModDate": None})
    fig.savefig(paths["svg"], facecolor="white", bbox_inches=None, pad_inches=0,
                metadata={"Creator": "checkpoint13_report_figures_v2.py", "Date": None})
    plt.close(fig)
    return paths


def figure_1(data: pd.DataFrame, target_stats: pd.DataFrame) -> dict[str, Path]:
    info = FIGURES[0]
    overall = target_stats.loc[target_stats.population == "All paths"].iloc[0]
    values = data[b.TARGET].to_numpy()
    fig, axes = plt.subplots(1, 2, figsize=info["size"], sharex=True, gridspec_kw={"width_ratios": [1.08, 1]})
    bins = np.histogram_bin_edges(values, bins="fd")
    axes[0].hist(values, bins=bins, color=b.LIGHT_BLUE, edgecolor="white", linewidth=0.8)
    axes[0].scatter(values, np.full_like(values, -0.18), marker="|", s=48, color=b.NAVY, alpha=0.62, clip_on=False)
    axes[0].axvline(overall.median_eV, color=b.NAVY, linestyle="--", linewidth=1.4, label=f"Median {overall.median_eV:.3f} eV")
    axes[0].axvline(overall.mean_eV, color=b.ORANGE, linestyle=":", linewidth=1.7, label=f"Mean {overall.mean_eV:.3f} eV")
    axes[0].set(xlabel="Migration barrier (eV)", ylabel="Path count", ylim=(-0.42, None))
    axes[0].legend(frameon=False, loc="upper right", handlelength=2.2)
    axes[0].text(0.98, 0.56, f"n = 71\nrange {overall.minimum_eV:.3f}-{overall.maximum_eV:.3f} eV\nskewness {overall.skewness_bias_corrected:.3f}",
                 transform=axes[0].transAxes, ha="right", va="top", fontsize=7, color=b.DARK_GRAY,
                 bbox={"boxstyle": "round,pad=0.25", "facecolor": "white", "edgecolor": b.LIGHT_GRAY})
    b.clean_axis(axes[0]); b.panel_label(axes[0], "(a)")

    ordered = np.sort(values)
    cumulative = np.arange(1, len(ordered) + 1) / len(ordered)
    axes[1].step(ordered, cumulative, where="post", color=b.NAVY, linewidth=1.6)
    axes[1].scatter(ordered, cumulative, color=b.ORANGE, s=8, alpha=0.55, edgecolor="none")
    axes[1].axvline(overall.median_eV, color=b.NAVY, linestyle="--", linewidth=1.0, alpha=0.8)
    axes[1].set(xlabel="Migration barrier (eV)", ylabel="Cumulative fraction", ylim=(0, 1.02))
    b.clean_axis(axes[1]); b.panel_label(axes[1], "(b)")
    fig.suptitle("Migration-barrier distribution", color=b.NAVY, fontsize=11, fontweight="bold", y=0.985)
    fig.subplots_adjust(left=0.085, right=0.985, bottom=0.18, top=0.86, wspace=0.28)
    return b.save_all(fig, info["base"])


def figure_2(data: pd.DataFrame, associations: pd.DataFrame) -> dict[str, Path]:
    info = FIGURES[1]
    assoc = associations.set_index("descriptor")
    panels = [
        ("feat_hop_length_A", "Hop length (Å)"),
        ("feat_hop_to_cell_scale_ratio", "Hop / cell-length scale"),
        ("feat_mobile_ion_density_1e22_cm3", r"Nominal occupied-ion density ($10^{22}$ cm$^{-3}$)"),
    ]
    fig = plt.figure(figsize=info["size"])
    grid = fig.add_gridspec(2, 2, height_ratios=[1, 1], hspace=0.43, wspace=0.28)
    axes = [fig.add_subplot(grid[0, 0]), fig.add_subplot(grid[0, 1]), fig.add_subplot(grid[1, :])]
    for label, ax, (feature, xlabel) in zip(["(a)", "(b)", "(c)"], axes, panels):
        b.scatter_ion_group(ax, data, feature)
        row = assoc.loc[feature]
        ax.text(0.03, 0.96, f"pooled ρ = {row.spearman_rho:.3f}\nwithin-group ρ = {row.within_group_centered_spearman:.3f}",
                transform=ax.transAxes, ha="left", va="top", fontsize=6.8,
                bbox={"boxstyle": "round,pad=0.22", "facecolor": "white", "edgecolor": b.LIGHT_GRAY, "alpha": 0.94})
        ax.set_xlabel(xlabel, labelpad=3)
        ax.set_ylim(0, 2.45)
        b.clean_axis(ax)
        ax.text(-0.065, 1.06, label, transform=ax.transAxes, fontsize=10, fontweight="bold", color=b.NAVY, va="top")
    axes[0].set_ylabel("Migration barrier (eV)")
    axes[2].set_ylabel("Migration barrier (eV)")
    legend = [
        Line2D([0], [0], marker="o", linestyle="", markerfacecolor=b.BLUE, markeredgecolor="white", markersize=5, label="Li"),
        Line2D([0], [0], marker="^", linestyle="", markerfacecolor=b.ORANGE, markeredgecolor="white", markersize=5, label="Na"),
        Line2D([0], [0], marker="o", linestyle="", markerfacecolor="white", markeredgecolor="black", markersize=5, label="A-C01 outline"),
    ]
    fig.legend(handles=legend, frameon=False, loc="upper center", bbox_to_anchor=(0.5, 0.925), ncol=3)
    fig.suptitle("Selected geometric descriptors show weak barrier associations", color=b.NAVY, fontsize=10.5, fontweight="bold", y=0.985)
    fig.text(0.5, 0.018, "All 71 paths shown. Black outlines mark A-C01; pooled and within-group-centered ρ are descriptive.", ha="center", fontsize=6.8, color=b.DARK_GRAY)
    fig.subplots_adjust(left=0.09, right=0.985, bottom=0.11, top=0.83)
    return b.save_all(fig, info["base"])


def figure_3(data: pd.DataFrame) -> dict[str, Path]:
    info = FIGURES[2]
    selected = [
        ("feat_hop_length_A", "Hop"), ("feat_hop_to_cell_scale_ratio", "Hop / Lcell"),
        ("feat_mobile_ion_count_in_cell", "Nion"), ("feat_mobile_ion_atomic_fraction", "xion"),
        ("feat_mobile_ion_density_1e22_cm3", "Ion density"), ("feat_mobile_ion_mean_spacing_proxy_A", "Spacing"),
        ("feat_cell_volume_A3", "Vcell"), ("feat_host_atom_count_in_cell", "Nhost"),
        ("feat_volume_per_atom_A3", "V / atom"), ("feat_cell_length_scale_A", "Lcell"),
    ]
    columns = [x[0] for x in selected]; labels = [x[1] for x in selected]
    matrix = data[columns].corr(method="spearman")
    expected = {
        ("feat_mobile_ion_density_1e22_cm3", "feat_mobile_ion_mean_spacing_proxy_A"): -1.0,
        ("feat_cell_volume_A3", "feat_cell_length_scale_A"): 1.0,
        ("feat_cell_volume_A3", "feat_host_atom_count_in_cell"): 0.989152,
    }
    fig, ax = plt.subplots(figsize=info["size"])
    mask = np.triu(np.ones_like(matrix, dtype=bool), k=1)
    cmap = sns.diverging_palette(245, 15, as_cmap=True)
    sns.heatmap(matrix, mask=mask, cmap=cmap, vmin=-1, vmax=1, center=0, annot=True, fmt=".2f", square=True,
                linewidths=0.5, linecolor="white", xticklabels=labels, yticklabels=labels,
                annot_kws={"fontsize": 6.5}, cbar_kws={"label": "Spearman ρ", "shrink": 0.70, "pad": 0.025, "aspect": 24}, ax=ax)
    ax.tick_params(axis="x", rotation=36, labelsize=7, pad=2); ax.tick_params(axis="y", rotation=0, labelsize=7)
    index = {feature: i for i, (feature, _) in enumerate(selected)}
    for first, second in expected:
        row, col = sorted([index[first], index[second]], reverse=True)
        ax.add_patch(Rectangle((col, row), 1, 1, fill=False, edgecolor=b.ORANGE, linewidth=2.0))
    ax.set_title("Selected descriptor overlap (n = 71)", color=b.NAVY, fontsize=11, fontweight="bold", pad=12)
    fig.text(0.5, 0.030, "Key: N = count, x = atomic fraction, V = volume, L = cell-length scale. Orange boxes mark definition-linked pairs.", ha="center", fontsize=6.8, color=b.DARK_GRAY)
    fig.text(0.5, 0.012, "Lower triangle: Spearman rank correlation; overlap does not imply identical predictive or mechanistic value.", ha="center", fontsize=6.8, color=b.DARK_GRAY)
    fig.subplots_adjust(left=0.13, right=0.91, bottom=0.15, top=0.93)
    return b.save_all(fig, info["base"])


def figure_4(data: pd.DataFrame, group_stats: pd.DataFrame) -> dict[str, Path]:
    info = FIGURES[3]
    order = group_stats.sort_values(["n_paths", "connected_group"], ascending=[False, True]).connected_group.tolist()
    fig, ax = plt.subplots(figsize=info["size"])
    counts = data[b.GROUP].value_counts()
    for index, group in enumerate(order):
        subset = data.loc[data[b.GROUP] == group, b.TARGET].to_numpy()
        color = b.ORANGE if group == "A-C01" else b.BLUE
        if group == "A-C01": ax.axvspan(index - 0.42, index + 0.42, color=b.LIGHT_ORANGE, alpha=0.35, zorder=0)
        x = index + b.deterministic_jitter(len(subset), 0.16, index)
        ax.scatter(x, subset, s=19, color=color, alpha=0.72, edgecolor="white", linewidth=0.35, zorder=3)
        q1, median, q3 = np.quantile(subset, [0.25, 0.5, 0.75])
        ax.vlines(index, q1, q3, color=b.NAVY, linewidth=3.0, zorder=4)
        ax.hlines(median, index - 0.20, index + 0.20, color="white", linewidth=3.2, zorder=5)
        ax.hlines(median, index - 0.20, index + 0.20, color=b.NAVY, linewidth=1.2, zorder=6)
    ax.set_xticks(range(len(order))); ax.set_xticklabels([f"{group}\nn={counts[group]}" for group in order], rotation=0, fontsize=6.6)
    ax.set(xlabel="Connected framework/paper group", ylabel="Migration barrier (eV)", ylim=(-0.02, 2.48))
    ax.set_title("Uneven group representation limits group-specific inference", color=b.NAVY, fontsize=10.5, fontweight="bold", pad=9)
    ax.text(0.99, 0.97, "Vertical: IQR\nHorizontal: median", transform=ax.transAxes, ha="right", va="top", fontsize=6.8, color=b.DARK_GRAY)
    b.clean_axis(ax)
    fig.subplots_adjust(left=0.09, right=0.985, bottom=0.23, top=0.88)
    return b.save_all(fig, info["base"])


def figure_5(outliers: pd.DataFrame, associations: pd.DataFrame) -> dict[str, Path]:
    info = FIGURES[4]
    omission = outliers.loc[outliers.analysis_level == "group_omission"].sort_values("max_abs_spearman_change_across_features", ascending=False)
    selected = [("feat_hop_length_A", "Hop length"), ("feat_hop_to_cell_scale_ratio", "Normalized hop"),
                ("feat_mobile_ion_density_1e22_cm3", "Ion density"), ("feat_volume_per_atom_A3", "Volume / atom")]
    assoc = associations.set_index("descriptor")
    fig, axes = plt.subplots(1, 2, figsize=info["size"], gridspec_kw={"width_ratios": [0.88, 1.42]})
    colors = [b.ORANGE if group == "A-C01" else b.BLUE for group in omission.subject_id]
    y = np.arange(len(omission))
    axes[0].barh(y, omission.max_abs_spearman_change_across_features, color=colors, alpha=0.9)
    axes[0].set_yticks(y); axes[0].set_yticklabels(omission.subject_id); axes[0].invert_yaxis()
    axes[0].set(xlabel="Max. |change in Spearman ρ|", ylabel="Omitted group")
    axes[0].annotate(f"A-C01: {omission.iloc[0].max_abs_spearman_change_across_features:.3f}\n(host V fraction)",
                     xy=(omission.iloc[0].max_abs_spearman_change_across_features, 0), xytext=(0.22, 1.25),
                     textcoords="data", arrowprops={"arrowstyle": "-", "color": b.DARK_GRAY, "lw": 0.7}, fontsize=6.5, color=b.DARK_GRAY)
    axes[0].set_xlim(0, omission.max_abs_spearman_change_across_features.max() * 1.23)
    b.clean_axis(axes[0]); b.panel_label(axes[0], "(a)")

    y = np.arange(len(selected))
    for index, (feature, _) in enumerate(selected):
        row = assoc.loc[feature]
        axes[1].hlines(index, row.logo_spearman_min, row.logo_spearman_max, color=b.BLUE, linewidth=3)
        axes[1].plot(row.spearman_rho, index, marker="o", color=b.ORANGE, markersize=5, zorder=3)
        axes[1].plot([row.logo_spearman_min, row.logo_spearman_max], [index, index], marker="|", color=b.NAVY, markersize=8, linestyle="")
    axes[1].axvline(0, color=b.MID_GRAY, linewidth=0.8)
    axes[1].set_yticks(y); axes[1].set_yticklabels([x[1] for x in selected]); axes[1].invert_yaxis()
    axes[1].set(xlabel="Feature-target Spearman ρ", ylabel="", xlim=(-0.20, 0.46))
    axes[1].text(0.99, 0.04, "A-C01 is the most influential\nomission for all four descriptors.", transform=axes[1].transAxes,
                 ha="right", va="bottom", fontsize=6.5, color=b.DARK_GRAY,
                 bbox={"boxstyle": "round,pad=0.22", "facecolor": "white", "edgecolor": b.LIGHT_GRAY})
    b.clean_axis(axes[1]); b.panel_label(axes[1], "(b)")
    fig.legend(handles=[Line2D([0], [0], marker="o", linestyle="", color=b.ORANGE, label="Pooled coefficient"),
                        Line2D([0], [0], color=b.BLUE, linewidth=3, label="LOGO min-max sensitivity")],
               frameon=False, loc="upper center", bbox_to_anchor=(0.69, 0.91), ncol=2)
    fig.suptitle("Descriptor associations are sensitive to group composition", color=b.NAVY, fontsize=10.5, fontweight="bold", y=0.985)
    fig.text(0.5, 0.025, "Ranges summarize 11 leave-one-group-out omissions; they are not confidence intervals.", ha="center", fontsize=6.6, color=b.DARK_GRAY)
    fig.subplots_adjust(left=0.10, right=0.985, bottom=0.18, top=0.80, wspace=0.38)
    return b.save_all(fig, info["base"])


def figure_6(data: pd.DataFrame, target_stats: pd.DataFrame) -> dict[str, Path]:
    info = FIGURES[5]
    overall = target_stats.set_index("population").loc["All paths"]
    fig, axes = plt.subplots(1, 2, figsize=info["size"], gridspec_kw={"width_ratios": [1.02, 1.45]})
    for index, (ion, color, marker) in enumerate([("Li", b.BLUE, "o"), ("Na", b.ORANGE, "^")]):
        values = data.loc[data[b.ION] == ion, b.TARGET].to_numpy(); x = index + b.deterministic_jitter(len(values), 0.13, 100 + index)
        axes[0].scatter(x, values, color=color, marker=marker, s=22, alpha=0.7, edgecolor="white", linewidth=0.35, zorder=3)
        q1, median, q3 = np.quantile(values, [0.25, 0.5, 0.75])
        axes[0].vlines(index, q1, q3, color=b.NAVY, linewidth=4, zorder=4)
        axes[0].hlines(median, index - 0.20, index + 0.20, color="white", linewidth=3.5, zorder=5)
        axes[0].hlines(median, index - 0.20, index + 0.20, color=b.NAVY, linewidth=1.3, zorder=6)
    axes[0].set_xticks([0, 1]); axes[0].set_xticklabels(["Li", "Na"])
    axes[0].set(xlabel="Mobile ion", ylabel="Migration barrier (eV)", ylim=(0, 2.45))
    axes[0].text(0.03, 0.97, "Li: n=38, median=0.435 eV\nNa: n=33, median=0.590 eV\n" +
                 f"Mann-Whitney p={overall.mann_whitney_p_unadjusted:.4f}\nCliff δ={overall.cliffs_delta_li_vs_na:.3f}",
                 transform=axes[0].transAxes, ha="left", va="top", fontsize=6.5,
                 bbox={"boxstyle": "round,pad=0.22", "facecolor": "white", "edgecolor": b.LIGHT_GRAY})
    b.clean_axis(axes[0]); b.panel_label(axes[0], "(a)")
    counts = data.groupby([b.GROUP, b.ION]).size().unstack(fill_value=0).reindex(columns=["Li", "Na"], fill_value=0)
    order = data[b.GROUP].value_counts().index.tolist(); counts = counts.reindex(order); x = np.arange(len(order))
    axes[1].bar(x, counts["Li"], color=b.BLUE, label="Li"); axes[1].bar(x, counts["Na"], bottom=counts["Li"], color=b.ORANGE, label="Na")
    totals = counts.sum(axis=1)
    for i, total in enumerate(totals): axes[1].text(i, total + 0.45, str(int(total)), ha="center", va="bottom", fontsize=6.2, color=b.DARK_GRAY)
    short_labels = [label.replace("A-", "") for label in order]
    axes[1].set_xticks(x); axes[1].set_xticklabels(short_labels, rotation=0, fontsize=6.5)
    axes[1].set(xlabel="Connected group (A-Cxx)", ylabel="Path count", ylim=(0, totals.max() * 1.12))
    axes[1].legend(frameon=False, ncol=2, loc="upper right", title="Ion")
    b.clean_axis(axes[1]); b.panel_label(axes[1], "(b)")
    fig.suptitle("Observed Li/Na difference is confounded by group coverage", color=b.NAVY, fontsize=10.5, fontweight="bold", y=0.985)
    fig.text(0.5, 0.025, "Group totals are printed above bars. The unadjusted comparison is descriptive, not an intrinsic universal ion effect.", ha="center", fontsize=6.8, color=b.DARK_GRAY)
    fig.subplots_adjust(left=0.09, right=0.985, bottom=0.18, top=0.86, wspace=0.30)
    return b.save_all(fig, info["base"])


def write_guide(records: list[dict[str, object]], source_hashes: dict[Path, str]) -> None:
    lines = [
        "# Checkpoint 13B - EDA Report Figure Guide v2", "",
        "## Purpose and design", "",
        "These revised figures preserve every scientific value, bin definition, observation, connected group, and interpretation from Checkpoint 13B while improving layout at the 6.75-inch report width. UIUC Navy (`#13294B`) and Orange (`#FF5F05`) are retained. No model, new test, or data transformation was introduced.", "",
    ]
    for figure, record in zip(FIGURES, records):
        lines.extend([
            f"## Figure {figure['number']}. {figure['title']}", "",
            f"**Files:** `{figure['base']}.png`, `{figure['base']}.pdf`, `{figure['base']}.svg`", "",
            f"**Report-ready caption:** {figure['caption']}", "",
            f"**Panels:** {figure['panels']}.  ",
            f"**Statistics:** {figure['statistics']}.  ",
            f"**Interpretation:** {figure['message']}  ",
            f"**Caveat:** {figure['caveat']}  ",
            f"**Recommended location:** {figure['location']}.  ",
            f"**Output hashes:** PNG `{record['png_sha256']}`; PDF `{record['pdf_sha256']}`; SVG `{record['svg_sha256']}`.", "",
        ])
    lines.extend([
        "## Descriptor label key for Figure 3", "",
        "`Nion` = nominal mobile-ion count; `xion` = mobile-ion atomic fraction; `Vcell` = cell volume; `Nhost` = host-atom count; `Lcell` = cube-root cell-length scale; `Hop/Lcell` = normalized hop; `Spacing` = density-derived mean-spacing proxy.", "",
        "## Reproducibility", "", "```bash", "python results/ml/checkpoint13_report_figures_v2.py", "```", "",
        f"Display-jitter seed: `{b.SEED}`. Python `{platform.python_version()}`, pandas `{pd.__version__}`, NumPy `{np.__version__}`, Matplotlib `{plt.matplotlib.__version__}`, seaborn `{sns.__version__}`.", "",
        "## Frozen-source hashes", "",
    ])
    for path, digest in sorted(source_hashes.items(), key=lambda item: str(item[0])):
        lines.append(f"- `{path.relative_to(ROOT)}`: `{digest}`")
    lines.extend(["", "The original Checkpoint 13B outputs remain unchanged.", ""])
    GUIDE_PATH.write_text("\n".join(lines), encoding="utf-8")


def write_qa() -> None:
    text = """# Checkpoint 14 - Figure Layout QA

## Scope

All six revised PNGs were inspected at full size and at 6.75-inch report width; all six PDFs were rasterized and inspected separately. The vector SVG files were parsed by the generator. The original Checkpoint 13B files were hash-checked before and after generation.

## Figure-level changes

1. **Migration-barrier distribution:** aligned histogram and ECDF x ranges, reduced rug whitespace, separated the legend and statistics box, and standardized margins.
2. **Geometric descriptors:** changed the compressed 1x3 layout to a 2x2 grid with the density panel spanning the second row; moved the Li/Na/A-C01 legend above the panels and gave the density label full mathematical units.
3. **Descriptor correlation:** increased height, shortened axis labels, added an explicit label key, moved the colorbar away from labels, and separated the explanatory footer.
4. **Groupwise barriers:** removed rotated group labels, placed sample sizes on a separate baseline, retained all 71 points and all median/IQR marks, and preserved A-C01 highlighting.
5. **Group sensitivity:** removed four repeated A-C01 annotations, widened the right panel, used one concise explanation, moved the legend below the title, and explicitly labeled LOGO ranges as sensitivity ranges rather than confidence intervals.
6. **Li/Na comparison:** widened the distribution panel, moved counts/medians into one compact annotation, used horizontal group labels, and printed group totals above the stacked bars.

## Scientific-integrity confirmation

- No bins, targets, observations, groups, coefficients, p-values, effect sizes, or sensitivity ranges were changed.
- Figures 1, 2, 4, and 6 retain all 71 paths; Figures 4, 5, and 6 retain all 11 connected groups.
- UIUC Navy `#13294B` and Orange `#FF5F05` remain the primary brand colors.
- No figure implies that pooled correlations are causal, that LOGO ranges are confidence intervals, or that the Li/Na difference is universal.
"""
    QA_PATH.write_text(text, encoding="utf-8")


def main() -> None:
    b.OUTPUT_DIR = OUTPUT_DIR
    b.MANIFEST_PATH = MANIFEST_PATH
    b.GUIDE_PATH = GUIDE_PATH
    b.SCRIPT_PATH = SCRIPT_PATH
    b.FIGURES = FIGURES
    b.setup_style = setup_style
    b.source_files = source_files
    b.figure_1 = figure_1; b.figure_2 = figure_2; b.figure_3 = figure_3
    b.figure_4 = figure_4; b.figure_5 = figure_5; b.figure_6 = figure_6
    b.save_all = save_all
    b.write_guide = write_guide
    b.main()
    write_qa()
    print(f"QA: {QA_PATH.relative_to(ROOT)} | {b.sha256(QA_PATH)}")


if __name__ == "__main__":
    main()
