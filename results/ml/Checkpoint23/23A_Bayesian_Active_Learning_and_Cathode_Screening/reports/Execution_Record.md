# Checkpoint 23A execution record

## Completed work and actual runtimes

| Workstream | Completed scope | Recorded runtime |
|---|---|---:|
| XGBoost curve acquisition | 1,000 fixed-family fits, 2,000 group traces, 20 paired seeds per held donor | 35.66 s elapsed |
| XGBoost version sensitivity | 245 matched settings with both baseline and interaction candidate | 23.99 s elapsed |
| AIGINN grouped acquisition | 120 trajectories and 576 frozen-readout milestone fits, 3 concurrently run fold processes | 194.47 s summed case elapsed, overlapping |
| AIGINN exact pathway-ceiling refits | 216 actual whole-group fits | 13.32 s, 13.08 s, 13.21 s per fold, overlapping |
| Column-aligned BVSE diagnostic | 24 paired GP fits with 12 common starting populations | 1.84 s elapsed |
| Crystal-system holdouts | 120 readout fits across 3 fixed held systems | 41.46 s elapsed |
| Figures | 12 report and 8 presentation layouts, vector PDF/SVG and 300 dpi PNG | 13.70 s elapsed |

The grouped structural readout fit/evaluate/serialization timers sum to 143.91 s within the trajectory timers. Measured elapsed times describe individual tasks or concurrent case sums. They are not equivalent to CPU-hours, DFT cost, laboratory time or checkpoint end-to-end wall time. Pilot, literature, source acquisition, notebook and review work ran between or alongside the listed timed jobs. The nine numeric tests and logical verifications are in the technical directory.

## Execution environment

- Windows workstation with a 24-core Intel Core Ultra 9 275HX and an NVIDIA RTX 5080 Laptop GPU, driver 617.71.
- Qualified D: portable ML Python 3.12.13 with NumPy 2.5.1, SciPy 1.18.0, pandas 3.0.3, scikit-learn 1.9.0, XGBoost 3.4.1 and PyTorch 2.15.0+cu132.
- Retrospective acquisition, trees and small frozen readouts ran on CPU. Exact matrices and tiny host-batched models completed quickly with the CPU. No GPU training or new MPT weights were needed.
- The isolated environments already available were reused. Anaconda handled matplotlib and notebook rendering. The previous review dependencies provided Gemmi and PyMuPDF. The renderer emitted a SciPy/NumPy version warning in the Anaconda layer. All exports passed page, density and visual review. Windows notebook execution warned that zmq used a selector helper thread. Every review cell executed without a notebook error.

## Issues and negative checks

- Read-only AIGINN recovery first looked for the historical modules under a scripts folder. Corrected the module path to the checkpoint root, recovered all nine submodels from the pinned Git object, and reproduced every fold.
- A learning-curve summarizer initially called the removed NumPy trapz name. Replaced it with the explicit trapezoid expression and regenerated the summary.
- Primary RSC/ChemRxiv programmatic delivery attempts did not recover Min's numeric supplement in this run. PubMed and Figshare routes supplied Cabana structured tables and the related Liu/Kan supporting files. A zero-byte direct main PDF was removed and the web-read source credited.
- The initial LNMO reconstruction surfaced a contradiction between the Table 1 4b label order and results prose. The final audit preserves both readings and uses the assignment consistent with the repeated prose. Further exact configuration preparation remains gated.
- The sparse historical checkout required reading Git blobs for 22N weights. Original artifacts and all 255 frozen 22P values, five pathways and locked split hashes were verified. No physical calculations, experiments, Git commits or pushes were made.
- Grouping rows and retaining cheap one-path hosts changes the equal-cost comparison. XGBoost acquisition and interaction sensitivities do not justify a production predictor change.

See the results and runtime JSON in the run directories and the figure page checks for package verification.
