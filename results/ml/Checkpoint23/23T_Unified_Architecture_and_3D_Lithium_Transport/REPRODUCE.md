# Verify the 23T review results

This is a selected review release. From this folder in a checkout of the review branch, run the following command with standard Python 3.

~~~shell
python check_results.py
~~~

The script checks the 44 numerical tests, compares cell and face counts, computes median refinement changes, recovers paired geometry effects, and calculates model errors from individual test cases. Model errors weight each geometry parent equally. The joint counts weight each case once. A match verifies the published summaries, without rerunning the solver or training.

- [Review manifest](Review_Manifest.csv) records file sizes and SHA-256 values for this selection, excluding the manifest itself. The original digest column identifies local release files. A different digest denotes a review copy with updated navigation or scope notes.
- [Executed notebook](notebooks/Checkpoint23T_Review.ipynb) contains the saved analysis. Its code needs modules and arrays from the complete archive. If GitHub does not render the notebook, the [figures](figures/Contact_Sheets.pdf) and [reports](reports/Executive_Report.md) present the main results directly.
- [Source manifest](data/Source_Manifest.csv) records the inputs to the underlying study. Archive paths identify provenance and do not imply that source payloads are redistributed in this branch.
- [Execution record](logs/Stage_Ledger.md) and [timing](logs/Campaign_Expenditure.json) describe the original campaign. [Release verification](bundle/Release_Verification.json) describes the separate 507-file local reproduction archive. A fresh extraction regenerated 229 steady fields and 17 tables. Its ZIP checksum applies to the local reproduction bundle only.

The review preserves the scientific content and tables. The local package also includes the numerical code, 3D arrays, raw input copies where permitted, model weights, editable SVGs and VTK exports. The notebook's live execution and the full reproduction sequence belong to that package.
