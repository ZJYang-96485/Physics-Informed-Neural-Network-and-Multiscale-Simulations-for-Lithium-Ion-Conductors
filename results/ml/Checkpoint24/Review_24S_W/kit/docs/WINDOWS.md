# Windows runbook

Use one fresh local D directory outside synced folders and the repository. Prior storage recovery does not replace a live check. All limits below are inherited from the compact research budget. Do not clean up, compress, move, deduplicate, change Windows settings or write research data to C. Keep the kit and inputs read-only.

| Resource | Limit |
|---|---|
| C free | At least 12,416 MiB (12,288 reserve + 128 margin) |
| D free on admission | At least 162,944 MiB (162,560 reserve + 128 margin + 256 budget) |
| D run tree | 192 MiB during production and 64 MiB protected for final replay, 256 MiB absolute total |
| Host | Confirmed AC and at least 25% of physical RAM available |
| Time | Original 15 h deadline, final 2 h reserved for replay and review |

Monitor live free space independently on both volumes. The cap includes code, work, cache, transient peaks, histories, verification, review folder and any copies. Count logical bytes rounded to at least 4 KiB per entry, with extra margin for large allocation units. A check is a snapshot, not a reservation.

## 1. First PowerShell session

Run from the extracted kit's root. Resolve the two source paths using your local project, replacing the placeholder. The paths can point to separate verified archives. Keep these variables for the session. In a resumed session restore the recorded deadline, run path and token. Do not recompute them.

```powershell
$ErrorActionPreference = 'Stop'
$start = [DateTime]::UtcNow
$deadline = $start.AddHours(15).ToString("yyyy-MM-ddTHH:mm:ss'Z'")
$env:PYTHONUTF8 = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
$run = 'D:\S24_' + $start.ToString("yyyyMMdd'T'HHmmss'Z'")
$guard = (Resolve-Path -LiteralPath '.\tools\space_guard.py').Path
$limits = @('--run',$run,'--mode','compact')
python -B .\tools\verify.py
if ($LASTEXITCODE -ne 0) { throw 'Check kit integrity and Python' }
$raw = python -B $guard @limits
if ($LASTEXITCODE -ne 0) { throw "HOLD $raw" }
$admit = $raw | ConvertFrom-Json
if ($admit.status -ne 'OK' -or !$admit.volume_token) { throw 'HOLD. Incomplete admission.' }
$token = $admit.volume_token
$checkArgs = $limits + @('--check','--token',$token)
New-Item -ItemType Directory -Path $run -ErrorAction Stop | Out-Null
function Test-Research24SBudget([int]$PendingMiB = 8, [switch]$Finish) {
    $monitorArgs = $checkArgs + @('--pending-mib',"$PendingMiB")
    if ($Finish) { $monitorArgs += '--finish' }
    $message = python -B $guard @monitorArgs
    if ($LASTEXITCODE -ne 0) { throw "HOLD $message" }
    $live = $message | ConvertFrom-Json
    if ($live.status -ne 'OK') { throw 'HOLD. Missing live status.' }
    $live
}
Test-Research24SBudget
$temp24s = Join-Path $run 'temp'
New-Item -ItemType Directory -Path $temp24s -ErrorAction Stop | Out-Null
$env:TEMP = $env:TMP = $env:TMPDIR = $temp24s
$env:MPLCONFIGDIR = $env:XDG_CACHE_HOME = $temp24s
$env:OMP_NUM_THREADS = $env:OPENBLAS_NUM_THREADS = $env:MKL_NUM_THREADS = '1'
$cp = '<existing local path to results\ml\Checkpoint24>'
$q = (Resolve-Path -LiteralPath (Join-Path $cp 'Review_24Q_W')).Path
$r = (Resolve-Path -LiteralPath (Join-Path $cp 'Review_24R_W')).Path
python -B .\tools\guarded_job.py --run $run --token $token --deadline $deadline verify --q $q --r $r
if ($LASTEXITCODE -ne 0) { throw 'Inspect original archive bytes' }
```

The generic live guard also supports stricter C and D floors. If a site requires stricter local limits, propagate them throughout the controller and every check before launch. Never silently relax them. Preserve the token, UTC deadline and run identity locally, excluding the volume token and private paths from any published review. No extra disk space is required to run a preflight. A missing drive, invalid path, AC loss, low memory, volume change or malformed response is a hold.

## 2. Production and replay

Outside the supplied panel controller, one coordinator must poll the guard at least every 10 seconds during long steps and immediately before a batch or write. Include the simultaneous upper bound on pending writes in MiB. Use in-memory outputs and one guarded writer. Check the deadline and time contingency before launching each step. Use the supervised child pattern in tools/run_panel.py for longer research scripts. Run the following with the same live token after reading the protocol and freezing the plan.

```powershell
Test-Research24SBudget
python -B .\tools\run_panel.py --q $q --run $run --token $token --deadline $deadline
if ($LASTEXITCODE -ne 0) { throw 'STOP. Inspect the panel diagnostic and last accepted receipt.' }
Test-Research24SBudget
python -B .\tools\report.py --receipts (Join-Path $run 'panel')
if ($LASTEXITCODE -ne 0) { throw 'Score verification failed' }
```

The controller uses one panel child at a time, one numerical thread and an 8 MiB combined write allowance. Each atomic receipt must be under 1 MiB. It checks resources before admission, at five-second intervals during a long child solve and before receipt commits. It stops its own child on a hold and leaves prior receipts intact. A single panel child over 30 minutes triggers diagnosis. Never erase a partial run. A .pending file is never counted as a successful receipt. After a successful live recheck, resume using the same command, token, path, interpreter, locked plan and deadline. It validates the identity and receipt digests. The lock file is a coordination artifact. Keep the original date and deadline even after an interruption.

Use the guarded_job.py examples from TOOLS.md for kit diagnostics during production. The suite's mock test uses a private temporary directory, so run it only after redirecting TEMP and TMP. For final checks after production has stopped, use e.g. `Test-Research24SBudget -PendingMiB 32 -Finish` adjusted to actual remaining writes. Continue monitoring until the review closes. No extra 64 MiB beyond 256.

## 3. HOLD means stop promptly

On initial failure, return the live JSON, per-volume shortfall and the specific blocking condition in chat. Do not poll for hours. On a mid-run loss, stop writers immediately. Preserve completed receipts. Record the last accepted job in chat, not on unsafe disk. Resume only after confirmed recovery and only inside the original deadline. If the production allocation alone is exhausted, a separate successful finish check may allow bounded packaging. Never delete inputs, move files to another volume or bypass the guard. If inputs are missing, tell the user exactly which file is unavailable and continue independent permitted tests. Avoid unattended waiting.

Storage guards have been unit-tested on synthetic snapshots. The live Windows resource APIs must pass on this laptop. They cannot prevent a sudden change caused by other programs.
