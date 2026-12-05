# Hardware and actual execution

Existing Mac environment: macOS-26.5.2-arm64-arm-64bit; 8 logical CPUs; 16.00 GiB physical RAM and 2.93 GiB available at preflight. Training used CPU with one numerical thread per worker and sequential jobs. MPS availability was queried in this environment and recorded without assuming an external GPU.

The 21 successful nested/deployment task jobs consumed 174.242 measured stage seconds in their latest completed runs. The additional controlled fits, research, preparation, rendering, failed attempts and review are recorded separately; this number is not the full project work time. Successful fit lineage contains 576 entries, plus the explicitly excluded 24-fit pilot. Model/job payloads occupy 217.64 MiB. Per-job peak RSS and CPU utilization were not instrumented and cannot be reconstructed retrospectively.

Actual baseline-to-record wall time is 45.33 minutes at this finalization. It includes authoring/research and interruptions, not only computation. No overnight duration is invented. No packages were installed or upgraded, and no physical or Windows/WSL job was run. See hardware_resources.json, stage_state.json, all_fit_lineage.json and execution_summary.json for exact evidence.
