# Run accounting

From 21:14:07 CST on 17 December until the release scan at 2026-12-19T04:35:00.379117+00:00 UTC, 1520.9 minutes elapsed. This includes a 23.17 hour gap between the interrupted run and the authorized continuation on 18 December at 22:07:58 CST. The two session windows span 130.9 minutes in total, including a roughly 41 minute wait for disk recovery during the first session. The continuation accounts for 27.0 minutes. The first session ends at its last recorded sample. The union of supervised job intervals covers 83.1 minutes. 109 recorded attempts include 11 nonzero exits, including 3 resource stops, and 1 interrupted task without an exit code. The original waveD20R0_1797569819 record still says running. Its last sample and verified inactive PID are documented in logs/interrupted/20261218_045756_utc/observation.json. The highest GPU sample was 76 °C. The guard uses the smallest free space on either drive. An abrupt change took a sample down to 0.36 GiB.

* Monitored CPU time totals 1.367 CPU-hours.
* Retained CUDA event timings total 56.57 device minutes over 369 records.
* Elapsed time at release includes preparation and waits. Active wall is the union of supervised intervals. CPU is sampled process-tree user plus system time on all attempts. CUDA events are recorded sections of retained solver metadata, including independent reruns but excluding missing interrupted measurements and setup outside timers. Neither includes all monitoring, browser, report rendering or packaging overhead. Times overlap.

[Run totals](../results/Usage.json) · [Solver timers](../results/Device.csv). Individual process logs and workstation details remain in the local archive.
