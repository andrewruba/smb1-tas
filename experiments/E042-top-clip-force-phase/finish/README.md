# E042 — restore the reference suffix at the tied 8-1 boundary

The selected pipe movie reaches correct playable8-1 at7933 in native replay
and original-start FCEUX. Its inherited E017 warp-zone retiming also changes
controller rows through8000, including the required LR7934/RA7935 startup.
The first full FCEUX replay therefore fails after the tied transition and never
reaches the axe by19000. Preserve that failed replay in
`local/experiments/E042/fceux-pipe-finish-001/`; do not call it a completed tie.

Define exactly one changed complete movie before its trial: preserve the
selected k2 pipe movie through7932 and restore R000 controller-one rows from
7933 through the original end. Commands and controller two already match and
are preserved. The generator checks every byte and the original reset. This
changes34 rows, all within7933–8000. At7933 the entrance handler changes to
normal control without moving Mario from the new controller input; neutral
also restores the saved-pad alignment before LR/RA. The matching area, movement
and interval observations do not establish complete state equality: coin counts
differ. Completion remains untested at definition.

This deterministic suffix repair has no input grid or conditional trials.
Use the existing original-start pinned FCEUX timing tool directly: the purpose
is to verify the complete finish and displayed endpoint, which the bounded
native input harness alone cannot establish. This is one new controller history;
the earlier unchanged full replay is observational, not another input variation.
No RAM, register, ROM or emulator changes are made.

`generate.py` reconstructs the exact movie and input manifest. Commit this
definition and candidate before executing:

```sh
python3 experiments/E042-top-clip-force-phase/finish/generate.py
python3 scripts/measure_timing.py --movie experiments/E042-top-clip-force-phase/finish/candidates/k2-complete.fm2 --out local/experiments/E042/fceux-spliced-finish-001 --limit 19000
```

Require actual axe/victory events,
the calibrated displayed endpoint, the late ending and visual endpoint checks.
R000's displayed finish is17868. Do not infer a full tie merely from the tied
8-1 start, and retain any failure or unexpected timing as observed evidence.

The independent read-only reconstruction predicts SHA256
`d2c38490696bedf91f4cb9fc4149c72bec68a7791a8fa184ec731cfbbade0701`.
Root owns this deterministic repair, FCEUX, timing evidence and count update.

## Executed result: startup restored, full continuation still fails

The one committed history ran from clean commit `5726123` in original-start
pinned FCEUX through19000. It reaches correct8-1 at7933, and all12 shared logged
movement/area/interval fields match R000 through8026. Y first differs on8027:
R000 is173 and the repaired route is165. This is consistent with an earlier
bounce, but the limited timing trace does not prove its cause. No axe, victory
or late ending occurs. This is a failed continuation, not a completed tie.

`catalog.py` reconstructs the exact candidate and checks toolchain/source hashes,
target and matching observations; `results.json` retains the measured failure.
The full logs stay in `local/experiments/E042/fceux-spliced-finish-001/`.
Restoring the already full-verified E017 local warp-zone suffix is a separate
one-entry definition in `../finish2/`; it must be tested before claiming a finish.
