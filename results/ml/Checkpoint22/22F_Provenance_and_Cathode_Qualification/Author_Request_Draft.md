# Unsent author-request draft — FP-DeErr original DFT references

Status: draft only; no message sent and no contact made.

Thank you for releasing FP-DeErr. We verified the repository reference checksum
and reproduced the README's 106-material count and nine nominal-species cases.
For the 93 Li paths listed in `metadata_recovery_matrix_93.csv`, could you share
or point us to record-linked original reference files and their calculation IDs?

1. Pristine parent/CIF and original crystallographic citation; ordered source
   endpoint POSCARs, atom mapping, mobile-ion index, explicit periodic image
   vector, defect count, and source-to-reference path orientation.
2. Endpoint and original DFT-NEB INCAR/KPOINTS; POTCAR dataset names, versions,
   and hashes only (no licensed POTCAR payload), numerical U values, MAGMOM,
   charge/NELECT convention, and final moments.
3. Endpoint relaxation and electronic convergence logs; original NEB optimizer,
   spring/tangent/climbing settings, iteration history, projected force residual,
   and termination/convergence status. Final exported seven-image arrays are
   already available, so there is no need to resend those.
4. A parent/path correspondence clarification for the eleven IDs in
   `parent_overlap_adjudication.csv`, including their pristine parent and vacancy
   configuration. Approximate host matches will stay excluded meanwhile.

We distinguish the manuscript-derived global metadata from verified run-specific
inputs, and do not assume that the public static-on-FP generator reproduces the
original DFT-NEB reference protocol. A small mapping CSV plus original run logs
for an initial subset would be useful if the full archive cannot be released.
