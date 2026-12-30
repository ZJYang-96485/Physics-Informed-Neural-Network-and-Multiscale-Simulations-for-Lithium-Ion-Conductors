# Reduced forecast validation, before direct histories

After permission to score the locked interim bundle, the scorer opened the native labels. No target-dependent changes to modeling, selection, thresholds or implementation followed this read. The matching direct-history experiment is a separate frozen comparison on this same retrospective record. The reduced scores here provide pipeline evidence. Use the final branch for decisions.

The interim forecast receipt has SHA-256 `06dea56273b184a4b15b2d2ac2363d07b3664f2327b8cda8fccf8c4139213052`. Its separate working score receipt has SHA-256 `0bd32d631af8957269d5a25466dc4bd7e2f609140636480c4888fda01b03efa1`. The independent scalar replay verified Q, T, D and Y plus all biases on 1,512 pulse-model rows, as applicable, within 5.0×10⁻¹¹ mV of the tables. This includes 42 models, the two historical relative-only controls among them. The table audit verified 84,816 paired gain entries. Byte reproduction of all score outputs passed.

For pulses 25–36, Q, D and Y errors in mV were 3.345019, 0.494303 and 0.462107 for B. The selected area sphere gave 3.288804, 0.256915 and 0.301033. The 37-mode addition gave 3.272284, 0.288555 and 0.359263. Its 0.016520 mV nominal Q gain against the sphere fell below 0.456267 mV combined sensitivity. Neither branch cleared the screen. The historical one-pole rest-only forecast recovered 0.262758 mV endpoint and 0.277209 mV curve errors. Comparing all 36 native rows to archived 24N features gave maximum absolute differences below 5×10⁻¹³ mV in D and jump, below 2×10⁻¹⁴ mV in the late jitter scale and zero in the late slope.

Before scoring, an initial synthetic fixture assumed that a sparse rest grid would clear the sensitivity check. That assertion failed. Tests now include the original sparse case to confirm that timing blocks a rest win, together with a denser grid that clears and an incomplete case that fails. No threshold was relaxed.

The coordinator jobs were `sReduced`, `sAuditReduced` and `sBytesReduced`. The first used `score.py --run .`, the second `verify_scores.py`, and the third `score.py --check`. Common arguments were `--bundle work/electrode/reduced --parquet <charge.parquet> --out work/scoring/reduced`. The signed interim evidence stays in the local working tree. Source digests at first label use follow.

| Program | SHA-256 |
|---|---|
| score.py | 1862c20f77c1ebc0f813010c64750f4801934b19326d38861ee9bf3567d1ba7a |
| signals.py | 86f08ca4593ba32c4f733e097ab347b68f998ee420233d6c71986c1c2b8cc642 |
| verify_scores.py | 5d0f7d8e552743c1207dd9701b5f9c63c6f63bd4d8a1e646b7b8995c72f23204 |
