# Post hoc split of the deletion sensitivity

The joint omission in the locked test reversed the apparent 3C gain over two controls. This diagnostic was designed after seeing that reversal. It changes no original decision, fit, eligibility rule or evaluation assignment. Run `python -B mj1/explore/run.py` from the review root with the same requirements as full verification. The command recomputes four calibration sets and verifies the saved contrasts without writing files.

The question is whether the deletion of two C/20 references (R), two 2.5C development blocks (D) or their combination reverses the comparison. Use the lower-rate quadratic law, fixed hyperparameters, the original 1 s solver and all four exposed 3C evaluation cells. R removes step 4 curves from cells 1 and 4. D removes all 0–900 s data for step 32 from cells 2 and 3, including their thermal features. R and D do not affect any evaluation trace. The [design](tables/design.csv.gz) has 24 or 22 dynamic blocks and four or two references. In [the code](run.py), the original calibration function's trim switch verifies the dynamic row count. The reference selection is made separately before that call.

All six fitted models were regenerated at all four settings. The no-deletion and combined-deletion corners reproduced all 48 frozen trajectory digests exactly. The largest shift from rounded stored outcomes was 4.94e−11 or less. [Receipt](tables/receipt.json), [fits](tables/fits.json.gz), [case endpoints](tables/cases.csv.gz) and [contrasts](tables/contrasts.csv.gz) preserve the checks. There is no same-rate template under 3C exclusion.

| Mean 3C comparison, mAh / A | Neither | R only | D only | Both |
|---|---:|---:|---:|---:|
| BE37 absolute loss | 7.982 / 0.16173 | 7.233 / 0.15140 | 5.467 / 0.14878 | 6.767 / 0.14862 |
| Area loss − BE37 | +11.733 / +0.07710 | +12.233 / +0.08237 | +6.265 / +0.01709 | +4.603 / +0.00840 |
| Sphere loss − BE37 | +2.590 / +0.00910 | +2.546 / +0.00877 | −1.370 / −0.01308 | −2.484 / −0.01754 |
| Electrical loss − BE37 | +5.974 / +0.03152 | +5.418 / +0.02679 | −1.330 / −0.01530 | −2.653 / −0.02122 |
| Seven-mode loss − BE37 | −0.00462 / +0.0000635 | −0.01146 / +0.0000511 | +0.03328 / +0.0004708 | +0.09081 / +0.0006925 |

**D alone reverses both mean comparisons with sphere and electrical.** After D alone both controls have lower taper loss on every cell and lower charge loss on three of four cells. Cell 7 is the charge exception. BE37 itself improves on both metrics, but both controls improve more. BE37's fitted gain rises from 15.375 to 18.734 mΩ. The effect of deletion combines changes to fitted voltage coefficients, thermal terms and the shared prefix offset.

The interaction is the difference of differences, both minus R alone minus D alone plus neither. For the sphere comparison, R moves the initial gain by −0.0439 mAh / −0.00033 A, D by −3.9594 / −0.02217 and their interaction by −1.0703 / −0.00414. For electrical the changes are −0.5564 / −0.00473, −7.3043 / −0.04682 and −0.7665 / −0.00120. The interaction amplifies the mean reversal. R alone preserves the original mean signs for both controls.

This identifies dependence on *which calibration blocks remain*. D also halves the number of examples at the fastest available training rate. Midpoint alerts can arise from quantization, and the same run and channels supply all four comparisons. No causal attribution to an instrument, independent replication, preferred deletion or new significance claim follows.
