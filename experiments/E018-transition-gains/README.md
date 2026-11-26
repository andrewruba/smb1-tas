# E018 — Convert hidden movement state into actual transition gains

## Defined before trials

Execute the [reviewed post-E017 plan](../E017-acceleration-physics/NEXT_TESTS.md)
from commit `6a92ab92e840be684f64460691acb1a023263d5c`. Parent benchmark is R000,
17,868 calibrated displayed finish frames. Alternative parents are retained
input movies, not promoted records; their hashes are pinned in `plan.json`.

The user emphasizes that a local lead is insufficient: save a pre-final frame
rule or complete 8-4 earlier. Favor latent setup changes in acceleration force,
facing, landing/input-filter order and camera/destination state. Preserve useful
full states even when their immediate X or speed is worse; evaluate their later
payoff. No RAM edits or ROM/emulator modifications.

## Objectives and bounded arms

- **Wall / pipe:** airborne Down+Right landing (841 entries), independently varied
  first four grounded frames (4,101), and at most 290 conditional upstream/height
  compositions. Correct next room before 16354, then water and final completion.
- **4-2:** phase pilot, missing acceleration-force class, warp-zone edge/return,
  gated refinements and compositions, at most 3,000 entries including repairs.
  Correct 8-1 before 7933. Existing-movie timing suggests final pipe by 7710 could
  reach 8-1 at 7912, conditional on the same loading path and phase; this is a
  target, not an achieved or globally minimal deficit.
- **Grounded turnaround:** at most 174 entries to test a short extra hop, then a
  threshold-qualified return hop. Require water before 16719 and full completion.

Total ceiling **9,000 explicit emulator entries**, including configured controls
and repeated horizons. Arm maxima sum 8,406; root holds 594 additional entries
for a specifically defined, evidence-backed continuation repair. Finite source
model cases and read-only observations are reported separately; testing a new
model-selected movie in the emulator consumes the explicit-entry budget.
Each config has at most 1,000 entries. No automatic expansion or new shared tool.

Prepare finite generators/configs and commit before their trial family. Retain
source/ROM/runner/movie hashes and no-op/restored-baseline controls. Observe
survival and relevant before/after state before diagnosing a missing destination.
If an earlier correct section appears, prioritize its continuation over breadth.

## Verification and catalog

Keep shared harness, timing scripts, emulators, ROM and prior evidence unchanged.
Use `scripts/try_inputs.py` with exact seed/config paths named in each arm README.
Write full outputs only under ignored `local/experiments/E018/`; retain compact
summaries, selected movies and reproducible generators here. All inputs are
unrestricted; preserve simultaneous directions in exports and playback.

A local pixel gain, faster pipe or earlier room is not a completed run gain.
For 4-2 remeasure ScreenTimer/interval phase and actual playable 8-1; for 8-4
measure actual room and water readiness, then the displayed axe endpoint. Repair
later inputs when a changed arrival desynchronizes them. Only a successful
original-start pinned FCEUX full replay and calibrated timing/visual endpoint
can promote a new record. No promotion is assumed by this plan.

This initial status is active with zero trials. Results and bounds will replace
this paragraph after execution; `results.csv` separates local, section and
full-run savings. The graph changes only if a new full-run record is verified.
