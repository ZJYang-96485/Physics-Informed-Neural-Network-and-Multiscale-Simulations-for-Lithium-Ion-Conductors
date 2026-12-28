# How to check the review

Run these commands inside the `Review_24L_W` directory with Python 3.11 or later. Keep the directory structure and use the checked-in files without line-ending conversion. No GPU, network access or solver installation is needed for the checks.

```sh
python -B src/check.py
python -B src/redraw.py
```

The first command uses NumPy and SciPy. The second also requires pandas and Matplotlib. The tested environment used Python 3.13.5, NumPy 2.1.3, SciPy 1.15.3, pandas 2.2.3 and Matplotlib 3.10.0 with Arial. Other fonts may change the layout. Plots go to `redrawn/`, leaving the published originals in `figures/` intact.

## What is checked

1. [Offline replay](../src/offline.py) verifies the [file index](../INDEX.sha256), recalculates the conservative decision rule, checks the D48F and D113F signed vectors on saved bins and repeats a synthetic junction solve with four deliberate faults. It also checks the 91 tighter grain diagnostics and 3,234 offset pairs.
2. [Summary checks](../src/check.py) compare the forecast digest and recorded timing, recompute all four median bounds and paired decisions, identify the failed imaging case and sum the trajectory step counts. An unresolved case stays in the denominator.
3. [Plotting scripts](../src/redraw.py) draw the ten individual figures from the tables and saved sections. The decision page and contact sheets are supplied as rendered PDFs. The original PNG files matched the ten redrawn PNGs byte for byte in the tested environment.

## Source and limits

The [forecast record](../protocol/all_forecasts.json) was sealed before the first new fine-grid job according to the [campaign timestamps](../results/verification.json). Its SHA-256 digest is `1966eb1e9722a14532aac44dea5081ceefaad547e2f056ab98a8d441aee9ff63`. It lists additional files held in the local archive. The original campaign manifest has SHA-256 digest `60985ac1eb958ea46e723c3277317e43b94770f223fe2263bf69c08c8bb5ada0`. The smaller review has its own checksum index.

The [input ledger](../input_ledger.csv) retains pinned GitHub sources. The [job table](../results/jobs.csv) omits local command lines. The review uses a portable plotting setup and redirects output from `figures/` to `redrawn/`. The [restricted child model](Child_model.md) preserves the source named in Methods. Full solver fields, machine logs, and raw working folders remain local. The CPU replay checks numerical evidence and aggregate decisions. Repeating all 980 trajectories requires the full archive.
