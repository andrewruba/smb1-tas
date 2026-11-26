# E042 finish2 — restore the verified warp-zone continuation

## Completed result: verified full tie

The single candidate completed from the original start in pinned FCEUX:
source pipe7163, correct warp7238, final warp pipe7723, correct8-1 at7933,
underwater16719, axe/victory17867, displayed finish17868 and late ending18757.
This is a verified full tie with R000/E017, **zero frames saved**, and no record
promotion. The promising fractional-gain branch has now been followed through
actual completion. Both earlier failed full replays remain preserved.

Actual source provenance is commit `3f8f909`, **dirty=true**; all16 frozen
definition/dependency pins match committed bytes. The exact movie, executable,
ROM, timing scripts, settings, complete19,000-frame trace and recorded events
are checked by `catalog.py`. Its late-ending predicate includes the zero ending
timer, separately from reaching task4 or the calibrated finish.

Root visually inspected17867/17868/17869: sprites disappear17868 and return
17869, matching E001. All six endpoint capture hashes also exactly match the
previously verified E017 capture set. Compact actual measurement/provenance,
capture hashes, timing checkpoints and the one-entry result are retained in
`evidence/result.json`, `evidence/checkpoints.csv` and `results.csv`.

```sh
python3 experiments/E042-top-clip-force-phase/finish2/catalog.py
```

This command reads existing evidence only. It checks the original README pin
historically; the pre-execution checker below intentionally rejects this later
outcome edit. No new emulator execution or controller histories were added by
the catalog.

## Original definition

One deterministic candidate, defined before execution. Preserve the selected
k2 pipe movie through7237; from7238 through its final17868 input row, copy only
controller1 from E017's `coast-nine-frame-local.fm2`. Preserve the original
headers, controller2, reset/command bytes and every earlier row. The generator
checks265 changed P1 rows, all within7239–7999, and the complete resulting hash.
Root reviewed, committed and authorized the single execution after this definition.

The original selected k2 movie reaches the correct warp7238 and8-1 at7933, but
its inherited retimed warp suffix holds Right over the intended8-1 startup.
The first deterministic repair restored R000 from7933; its actual FCEUX replay
still fails. Movement agrees with the verified route through8026, followed by
Y165 instead of173 on8027. That is consistent with a changed stomp timing;
the sparse timing trace does not independently prove an enemy-handler cause.
Both failed original-start replays remain intact outside this directory.

The proposed donor is a stronger concrete reference than an assumed later
state: the exact E017 local movie hash was replayed from the original start
in pinned FCEUX, reaching axe17867, displayed finish17868 and late ending18757.
Its final warp pipe is7723, whereas the retimed suffix enters7714. These arrivals
still share8-1 frame7933, but that equality does not establish enemy or complete
machine-state equivalence. This repair restores the earlier divergent interval.

At7237 and7238 the selected k2 and E017 original-start FCEUX traces agree in all
20 logged non-frame fields, including position, speed/force, area, interval and
visible-sprite count. They differ earlier at source entry7163 in subpixel X,
speed and force. No complete branch RAM/state comparison is available between
these traces. Thus the recorded arrival agrees, while compatibility of the
full continuation remains a test. `evidence/comparison.csv` and
`source-evidence.json` preserve exact source paths/hashes and bounded facts.

Use the established original-start FCEUX timing measurement through19000,
with PAL0/NewPPU0 and the pinned ROM/emulator. Observe the full actual route,
axe handler, displayed endpoint and late ending. Compare with the calibrated
17868 convention and visually inspect the before/after endpoint if reached.
Do not infer success from equal8-1 arrival or movie length. This direct full
replay is appropriate for one exact whole-suffix splice; no bounded search,
new controls or extra controller histories are included. Any further repair
requires a separate finite definition. No record promotion is claimed.

```sh
python3 experiments/E042-top-clip-force-phase/finish2/generate.py
python3 experiments/E042-top-clip-force-phase/finish2/check_definition.py
```

Root owns the original-start FCEUX launch, first `finish/` failure evidence,
global metadata/commits and any promotion. This definition owns only `finish2/`.
