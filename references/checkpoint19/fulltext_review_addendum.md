# Checkpoint 19: post-gate source-reading addendum

Reviewed November 30, 2026 (America/Chicago). This addendum preserves the Day-1 reference files and feature gate unchanged. It clarifies the scope of later reading; it does not authorize new model selection or transfer any published targets.

Devi et al., [author preprint, version 1](https://arxiv.org/html/2508.06436v1), Methods §§6.1 and 6.4.2, associated with [the verified 2026 final publication](https://doi.org/10.1038/s41524-026-01972-8): their classical models combine initial-structure and manually engineered pathway descriptors. Their within-structural-class sampling answers a different validation question from our connected-group holdouts. Our contribution is an audited representation and validation workflow, not a new state-of-the-art algorithm. This preprint version and the final article must not be assumed textually identical.

[Official XGBoost prediction documentation](https://xgboost.readthedocs.io/en/stable/prediction.html), “Prediction Options,” documents contribution and leaf outputs. The current page identifies version 3.4.2; our installed version is 3.4.1. Local API behavior, contribution additivity and the final 80-stump contribution algebra were independently checked. No implementation detail unique to 3.4.2 is attributed to 3.4.1.

[Strobl et al. (2008)](https://doi.org/10.1186/1471-2105-9-307), abstract and introduction, support caution about permutation importance with correlated variables. Our joint block shuffles preserve associations within each block, but not conditional relations between blocks; they are diagnostics, not causal interventions.

Bibliographic verification and scientific claim verification remain separate. Baur (1974) was verified through publisher metadata, with no claim of full-text equation inspection. The implemented radial-distortion equation is explicitly defined by this project and independently tested. Jalem (2012) concerns solid electrolytes; its structural argument motivates a hypothesis, not additional cathode labels or a claim of verified applicability here.
