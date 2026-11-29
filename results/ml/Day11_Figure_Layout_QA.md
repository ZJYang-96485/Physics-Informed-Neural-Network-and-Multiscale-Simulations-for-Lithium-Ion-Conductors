# Checkpoint 14 - Figure Layout QA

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
