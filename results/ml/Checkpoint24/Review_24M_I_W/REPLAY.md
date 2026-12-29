# Check the published results

This folder contains a review subset of the 24M-I Windows study. The full local handoff is identified by its SHA-256 in [the closing receipt](CLOSURE.json). The receipt and [run metadata](run.json) describe that complete run. All published study files retain their original bytes apart from this guide and the GitHub overview. The verification script and manifest were prepared for this review.

## Verify the review

Download the review folder as raw Git bytes. Run the following with Python 3.10 or newer in that directory. LF versus CRLF conversion can change digests. The script uses only the standard library.

~~~sh
python -B verify_review.py
~~~

It checks the SHA-256 list, recalculates both surface decisions from the RMS terms, and reconstructs the change in the orientation effect from the two wall conditions. It checks the short-pulse results, native spatial denominator and experimental exclusions. These checks operate on reported data. A solver rerun requires the complete package.

## Find the supporting data

- [Independent re-score](checks/rescored.csv) contains the 32 placement and mesh checks for eight arm and drive combinations. The reference ladder and error terms are defined in [Methods](METHODS.md).
- [Summed mass and numerical checks](checks/physics.csv) cover 89,256 steps in 200 trajectory groups. File references point to Windows run data. [Clean replay](checks/clean_replay.csv) records the independent inventory errors and direct F pair.
- [Surface envelopes](results/surface_envelope.csv) give solid-side concentration bounds at each 2 s endpoint in mol/m³. Residuals are direct minus reduced. Treat each trajectory as correlated over time. [Spherical fits](results/sphere) separate calibration through 240 s from the later test.
- [Historical grouping](history/by_network.csv) and [uncertainty](history/bootstrap.csv) use whole networks. [Sources](sources.csv) and the [measurement screen](ELIGIBILITY.md) describe the experimental evidence. The charge extractor requires the separately licensed records listed in [members.csv](eligibility/members.csv).

## Full replay and Mac comparison

The sealed Windows MI_W.zip contains the original detailed replay instructions, geometry, all pilot intervals, signed field snapshots and numerical source. Use its own manifest and REPLAY.md after extraction. From the directory containing the extracted MI_W, the Windows check is

~~~sh
python -B MI_W/scripts/offline.py --out new_check --direct-pair
~~~

After verifying both complete device packets, use the restored kit's pair.py with MI_W/pilot and MI_M/pilot and the --targets flag. Check specimen identity, local currents, geometry, initial state, temperature and interface law before any physical interpretation. A comparison using only matching file IDs cannot validate a charging forecast.
