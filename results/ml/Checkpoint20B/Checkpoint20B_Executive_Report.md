# Executive report

The integrated system is implemented and tested, but the evidence does **not** yet support reliable unseen-material selection. The useful outcome is an auditable benchmark and a functioning pretrained neural representation, with clear evidence about what fails.

- **Data:**61 established cathode paths,28 Li/33 Na. Separate validation units:10 historical groups,12 papers,23 host-coordinate correspondence groups. The old four conservative components are not four frameworks. All619 original and154 newer source records remain visible; the154 are not pooled into training.
- **XGBoost:**historical LOGO MAE0.2934eV for nested selection versus0.2929eV for the fold median. Its equal-group MAE is worse,0.2735 versus0.2670eV. Some fixed recipes help, but the selection procedure does not consistently generalize.
- **Neural:**published bulk-MPT tensors load strictly and generate frozen endpoint features for all61 paths. The tested standalone neural result is a frozen encoder plus Ridge readout—not published full barrier fine-tuning. Its historical LOGO MAE is0.3145eV.
- **Cooperation:**physical X2 gives0.2897eV; feature fusion gives0.2916eV. A small pooled framework-holdout gain does not improve equal-group error. Training-only final ensemble selection chooses neural weight0. No hybrid is promoted.
- **Integrity:**25 scientific/software checks pass. Failed periodic-image preprocessing and mixed-precision export checks were corrected and preserved as versioned evidence. Historical files/weights remain byte-identical to the initial frozen state; the documented cleared-notebook discrepancy remains unchanged.

**Recommendation:**continue focused development, but delay broad neural fine-tuning and material-ranking claims. Prioritize independent reviewed cathode frameworks, directional barrier/protocol harmonization, independently available relaxed endpoints, and verified local pathways. The implementation is ready for those inputs; the data are not yet a confirmatory benchmark. No DFT/MD/kMC simulation, commit, or push was performed.
