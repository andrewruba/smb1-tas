# E018 — Convert hidden movement state into actual transition gains

## Result

**No frame rule was saved and no faster 8-4 completion was established.**
The completed round used **7,388 explicit emulator entries**, **7,296 distinct
exported movies**, and **18 harness runs**. A separate finite model checked
**493,776 cases**, validated against 20,480 observed states. All 4,096 early-ground
prefixes were represented; their 381 model-state classes do not imply full
emulator-state equivalence. The 9,000-entry ceiling was not a quota: 1,612 entries
remained unused once the proposed repairs lacked a supported route to the goal.

| Arm | Entries | Actual outcome |
| --- | ---: | --- |
| [Raised pipe / collision](wall/README.md) | 5,232 | No pipe before 16184 or correct room before 16354 |
| [4-2 latent force and return](camera/README.md) | 1,982 | Correct final pipe stays 7714; playable 8-1 stays 7933 |
| [Two-hop reversal](turn/README.md) | 174 | Best changed correct water arrival 16740, 21 frames behind R000 |

The latent mechanisms are real. One earlier Right release changes the force
remainder by 28 without changing the recorded movement/camera/timer fields for
43 frames. Airborne Down+Right bypasses the grounded direction filter and can
enter on landing. A short extra hop preserves fast walking acceleration and
allows a later running-cap jump. Each was followed through its relevant setup
and continuation; none improved the required transition in the tested bounds.

Five selected original-start FCEUX section replays independently verify these
mechanisms, collision effects and a repaired 4-2 return state. They are **not
candidate full-run timing measurements**. No earlier correct section emerged
for record promotion, and no record or history-graph point was added.
[Independent evidence](verification/README.md), [aggregate counts](run-summary.json),
and [selected outcomes](results.csv) preserve that distinction.

### Why the remaining small repairs were stopped

- **Raised pipe:** the flat-ground model’s joint early/late combinations still stop at
  X2435.9375 after Down, 1/16 pixel short. An earlier rightward restore re-hits
  the wall at 16168. Holds 3–8 all have Y72 on that frame; the side sample adds
  24, selecting row 96. Avoiding that row needs Y at most 71. Longer A alone
  changes height too late; an earlier launch/origin or different contact setup
  would be required. This is a bounded geometric constraint, not global proof.
- **4-2:** an apparent 7709 pipe entry selected the middle pipe to 7-1, not 8-1.
  Earlier roof landings were retained and repaired, but carried too much outward
  displacement. The independently checked 7660 landing at X942.0625 could only
  reach X817.0625 by target frame 7710 even with immediate maximum ordinary
  leftward speed; required alignment is at or left of X812.9375. Another ordinary
  timing adjustment after that exact landing cannot bridge the gap. Earlier
  setup changes or collision displacement remain outside this bound.
- **Grounded reversal:** all 144 second-jump variants reached the intended running
  threshold and acceleration, but pipe-side collisions removed speed. The best
  valid changed route recovered into water 21 frames late. More copies of the
  same boost pattern do not address that geometry.

The next plausible work therefore changes an earlier walljump launch/contact or
4-2 roof/drop route. Preserve these input-derived states and limits; do not
repeat the closed mask families as if they were new hypotheses. Shared harness,
timing tools, ROM, emulators and all promoted records remain unchanged.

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

The experiment is closed as `no_gain` for its stated timing objectives.
`results.csv` separates local, section and unmeasured full-run outcomes.
The graph changes only if a new full-run record is verified.
