# Return metadata from the actual WSL2 installation

This macOS session cannot inspect your WSL2 installation. No remote connection or credential inspection is attempted. The diagnostic uses Python's standard library and existing metadata utilities. It never invokes `pw.x`, any solver, an installer or a network client.

1. Copy [collect_wsl_diagnostics.py](collect_wsl_diagnostics.py) to a working directory inside your existing Ubuntu WSL2 installation using your preferred manual transfer. This checkpoint has not been pushed, so it will not appear automatically in a remote checkout.
2. Open your existing Ubuntu WSL2 terminal and change into the directory containing that copied script. Run:

```sh
python3 collect_wsl_diagnostics.py \
  --qe "$HOME/q-e/bin/pw.x" \
  --output cp22h_wsl_diagnostics.json \
  --print-summary
```

The executable argument uses the path you previously reported. If that path does not exist, supply the actual path you know; the script will report absence rather than guess. Optionally add `--pp-dir` followed by an **existing** pseudopotential-directory path. Repeat that option for multiple known directories. The carbon-only directory is useful for inventory, not qualification of Li/Mn/Si/O.

3. Return the generated `cp22h_wsl_diagnostics.json` for review, or paste the printed JSON summary first. Missing utilities are recorded; do not install anything for this checkpoint. Do not run an SCF or GPU workload to fill a missing field.

The script writes only the named JSON. It reads OS/CPU/memory/disk information; the exact executable hash and ELF dependencies; bounded relevant build-file lines; NVIDIA/CUDA/NVHPC/MPI metadata; embedded CUDA native/PTX inventories where available; and hashes of at most 40 existing UPFs per supplied directory. It omits credentials, a general environment dump and payload copies.

Version/build-file strings alone do not prove that a particular binary was built from that source. Native GPU code, PTX compatibility, driver/runtime and intended architecture must be reviewed together. Metadata cannot establish GPU SCF correctness or 127-atom memory/time feasibility. Those remain separate future approval gates.
