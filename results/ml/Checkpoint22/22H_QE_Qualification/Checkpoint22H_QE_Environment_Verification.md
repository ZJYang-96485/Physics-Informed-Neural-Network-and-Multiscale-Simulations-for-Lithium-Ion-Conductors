# Checkpoint 22H — QE environment verification

**WSL2 verification remains pending/requires review. No QE or GPU benchmark is authorized.**

The user postponed the diagnostic until tomorrow. This checkpoint continues independent PP qualification without using macOS hardware as a WSL substitute. No remote connections,credential inspection,installation or engine invocation occur.

| Check | Status | Evidence |
|---|---|---|
| WSL2 OS/kernel | PENDING | Diagnostic postponed by user;no Mac substitute or remote probe. |
| QE executable path/hash | PENDING | Diagnostic postponed by user;no Mac substitute or remote probe. |
| QE version7.6 | PENDING | Diagnostic postponed by user;no Mac substitute or remote probe. |
| build options and source/binary linkage | PENDING | Diagnostic postponed by user;no Mac substitute or remote probe. |
| RTX5080/CUDA architecture | PENDING | Diagnostic postponed by user;no Mac substitute or remote probe. |
| GPU memory | PENDING | Diagnostic postponed by user;no Mac substitute or remote probe. |
| hostmemory | PENDING | Diagnostic postponed by user;no Mac substitute or remote probe. |
| MPI implementation | PENDING | Diagnostic postponed by user;no Mac substitute or remote probe. |
| available storage | PENDING | Diagnostic postponed by user;no Mac substitute or remote probe. |
| GPU nativecode/PTX | PENDING | Diagnostic postponed by user;no Mac substitute or remote probe. |
| linked libraries | PENDING | Diagnostic postponed by user;no Mac substitute or remote probe. |

Use [the collector](collect_wsl_diagnostics.py) and [exact return instructions](WSL_DIAGNOSTIC_INSTRUCTIONS.md). After receiving the full JSON, run:

```sh
python3 integrate_wsl_diagnostics.py --diagnostic /actual/path/to/cp22h_wsl_diagnostics.json
```

The importer treats JSON as data,stores its checksum,and updates this same report and `QE_build_manifest.json`. Missing/inconsistent fields are retained. It never executes embedded commands or authorizes calculations. Refresh the review notebook and artifact manifests after integration using the README commands.

Official [NVIDIA GPU metadata](https://developer.nvidia.com/cuda/gpus) lists RTX5080 as compute12.0. [NVHPC25.3 release notes](https://docs.nvidia.com/hpc-sdk/archive/25.3/hpc-sdk-release-notes/index.html) introduced cc100/cc120 with CUDA12.8. Actual binary nativecode/PTX,compiler/runtime/driver and dependencies must be matched. A CUDA-enabled banner or successful carbon workload alone does not verify the intended spin/PAW/Hubbard build or127atom feasibility.

QE version,source/build-to-binary correspondence,actual GPU memory,hostmemory,MPI and storage must be supplied from WSL. Static metadata is distinct from runtime correctness. No SCF is permitted to fill those gaps in22H.
