# Checking the published results

Download the review folder with the directory structure and file bytes intact. Run `python -B verify.py` in that folder with Python 3.9 or later. Only the standard library is needed. The [checksum list](../SHA256SUMS.txt) covers every distributed file except itself. [Provenance](../Provenance.csv) records source and published digests for files from the sealed Windows run. The README, review guide, verifier, Git line-ending rule and review manifests were created for this publication.

The verifier checks the D48 ZIP, recomputes the means in the main table, requires both placements to pass for each paired decision, checks the paired improvement and reads the reported bootstrap bounds. It cross-checks texture signs and the native versus averaged local decisions at 900 s. It does not rerun the solver or resample the bootstrap.

For waveforms, read [primary](../results/fresh_curves.csv.gz) and [refined](../results/fresh64_curves.csv.gz) trajectories as gzip-compressed CSV. For the separate D48 demonstration, extract [W_to_I.zip](../W_to_I.zip) into an empty folder and follow the enclosed REPORT.md. Keep its 32³ calibration distinct from the predictive test.

The original full run contains 6,283 indexed files. Its SHA-256 manifest digest is `f5d649bf4d3d2de7bcde5ef16d18d00756a9c2c7eb5be7460f43be15ccfc53fa`. The original machine logs, large arrays, complete solver workspace and historical archives remain local. Links to omitted evidence in the source reports have been converted to plain text. The [review index](../README.md) contains the current navigation.
