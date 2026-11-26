# E042 direct-recovery geometry observation

Read-only replay of the exact completed k6-h12 job and its baseline/noop/rb/rba1 histories through8000. No new controller input trial. The E026 observer is copied with only full-RAM collection on6843–6916 and matching repeated-baseline checks added. Original51-field traces, branch snapshot and terminal states must match byte-for-byte; all four terminal RAM states also match the native harness. Full snapshots stay under ignored local evidence.

The plan and worker hashes are saved before replay. Root explicitly authorized this unchanged-input observation without a separate search commit. The purpose is actual loaded terrain and enemy-state interpretation, not assuming the slower parent's tile cache applies.

```sh
python3 experiments/E042-top-clip-force-phase/direct-recovery/geometry/observe.py --out local/experiments/E042/direct-geometry-001 --check
python3 experiments/E042-top-clip-force-phase/direct-recovery/geometry/observe.py --out local/experiments/E042/direct-geometry-001
```
