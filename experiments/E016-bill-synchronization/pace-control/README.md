# Direct Mario approach control

**The fastest tested no-fireworks control reaches the pole101 frames earlier,
but starts8-3 at13185—63 frames later than R000.** It jumps directly across the
columns and completes an ordinary ending with the castle walk. Removing the
Bill wait is therefore a real local pace gain, but does not win this comparison.
The arm completed **1,425 explicit entries /1,415 distinct movie hashes**; all
five harness and observer restoration checks passed. No new direct-engine5
finish occurred in these bounded families.

The retained [no-fireworks control](candidates/direct-ordinary-no-fireworks.fm2)
has pole12374/clock342, fireworks255 (none), readiness13185. The retained
[earliest pole control](candidates/early-pole-three-fireworks.fm2) reaches12362
atclock343, causing three fireworks and readiness13248. These are complete
next-level screening movies, not verified full-game improvements. Root independently confirmed the no-fireworks control
and13185 readiness in pinned FCEUX; its manifest and trace hash are included
in `run-summary.json`.

## Bounds recorded before execution

E016 plan commit2f86eb7 precedes this arm. The objective is to measure an actual
fast approach without deliberate waiting for the Bill, then compare the real
ending type, clock/fireworks and correct8-3 readiness. This is a control for
synchronization, not an assumption of a two-second lead. Initial allocation:
3,000 explicit entries. Shared harness/emulator unchanged; controller edits only.

R000 grounds after12287 atX3258.125/Y96 on the first isolated column. It then
brakes, drops and backtracks into four narrow walljumps, reaching the taller
column top around12399. The adjacent taller column is48 pixels higher. A fresh
jump from the earlier top may clear it directly, although a side collision may
need a repair. Existing baseline screenshots establish this geometry; source
`CheckForJumping` requires a fresh A while grounded.

First family, defined before trials: R000 branch12286, end13400. Hold RB from
12287 through12530 and put A on12288 for1–32 frames. Preserve all later inputs.
32 variants plus an explicit no-op =33 entries. Observe next-level target,
first pole engine4/5, actual clock, fireworks and castle-walk distance. Retain
intermediate landings if the first direct jump fails, then define its repair.
Target: world7/level2, mode1, task3, engine8, area type1, area pointer33,
entrance page8, equivalent to baseline8-3 ready13122. Every run includes the
unchanged no-op and baseline restoration controls.

The33-entry first family clears the taller column. A12288 held32 reaches the
pole base around12362 but is too low for pole control; it lands atY176 and is
later hit by the original Bill. Shorter holds6/16/24 land earlier and provide
an ordinary finishing jump opportunity. These partial arrivals are not times
at which the pole or next level has actually been reached.

Second family, defined before trials: same R000 branch12286/end13400 and RB
12287–12530. Cross first A12288 holds6/16/24/32 with a finishing A starting
12348–12380 step2, held1/2/4/8. This is4×17×4=272 tuples plus no-op,273 entries.
Preserve inputs after12530; score actual pole clock, fireworks, castle walk and
8-3 readiness, including ordinary endings as a comparison control.

The273 finishing-hop entries produce real ordinary endings. Earliest pole
control12363 has clock343/three fireworks and readiness13248. The best
no-fireworks control has pole12374, clock342, ordinary engine4 then5, castle walk
toX3555 and readiness13185:101 frames earlier at the pole yet63 frames slower
at8-3 than R000. This is a measured pace comparison, not a fixed ending-cost law.

Third family, defined before trials: the short direct holds6/8 can land on the
tall column top around12310. A second jump there may shape the final descent
into the pole base more precisely than a ground hop. R000 branch12286/end13400;
RB12287–12530, firstA12288 holds6/8/10/12, secondA12308–12316 holds1–12. This is
4×9×12=432 tuples plus no-op,433 entries. Observe direct engine5 and actual
castle-walk behavior separately: ordinary pole clipping would not establish
Bill-assisted castle-walk skip. Retain no-fireworks readiness as the objective.

The433-entry top-jump family finds no direct engine5 finish. Its relevant
boundary is a descent one pixel too deep to land on the pole base: first6,
second12308/hold4 reachesX3444.6875/Y166 and stops; hold5 instead lands on top
atX3445.6875/Y160 and enters ordinary flag control. A small horizontal phase
change may distinguish this from a general failed clipping strategy.

Fourth family, defined before trials: two343-entry batches, both R000 branch
12030/end13400. Prefix either R000 or E015's uncorrected fast-cannon approach
(encoded as controller edits), then directA12288/hold6 and RB through12530.
Six second-jump shapes:12308/hold4 or5,12309/hold3 or4,12310/hold3 or4. Add Left
orLeft+Right on12325–12355 step5 for1–4 frames, then resume RB. There are
6×7×4×2=336 tuples plus the six unpulsed shape controls and one R000 no-op per
prefix:686 entries total. This tests the inherited speed fraction and late
horizontal phase together; all other edits retain the specified jump pulses.
A direct-engine5 ending still needs castle-walk classification and full target.


## Final observations and synchronization implication

The last686 entries produce no direct-engine5 ending or improved no-fireworks
readiness. The fast prefix advances the earliest ordinary pole from12363 to12362,
but keeps clock343 and three fireworks. Of1,420 noncontrol entries,762 reach
8-3 within the horizon. All5 explicit no-ops reproduce R000 readiness13122;
automatic baseline rows and observer replays are excluded from the entry count.
The unused1,575-entry allocation was not spent on a wider blind refinement.

| Measured route | First pole control | Clock / fireworks | 8-3 ready |
| --- | ---: | --- | ---: |
| R000 Bill-assisted ending |12475, direct engine5|338 / none|13122 |
| Fast ordinary no-fireworks control |12374, engine4|342 / none|13185 |
| Earliest tested ordinary control |12362, engine4|343 / three|13248 |

R000's pole-to-ready interval is647 frames; the no-fireworks control's is811.
The164-frame difference is illustrative, not a universal glitch cost: gameplay
clock, pole height, route and interval phase differ. Engine5 alone also cannot
establish the Bill castle-walk skip; these control movies reach roughlyX3555,
whereas R000 stays nearX3442 until its transition.

The direct column jump proves the long walljump loop is unnecessary for a fast
Mario approach when Bill alignment is removed. It does not make the existing
Bill travel faster. R000 takes246 frames from lower right flight12225 to its
Bill stomp12471, then4 frames to pole control12475. Matching the no-fireworks
control's12374 pole with the same contact geometry would require a stomp12370
and right flight about12124. At12124, unchanged R000 Mario is onlyX2851.4375,
well before the final cannon's rightward acceptance thresholdX3097. This is a
counterfactual timing target explaining the needed upstream change, not a legal
input result or proof that all other Bill setups are impossible.

## Evidence and reproduction

`run-summary.json` pins every batch, config/tool/result hash, selected movie,
read-only observer result and original-start native probe. `screening.csv`
contains one row per explicit entry; `selected-checkpoints.csv` and
`comparison.csv` retain decisive movement and ending observations. Exhaustive
traces and trial movies remain under ignored `local/experiments/E016/pace-*`.

Run `generate.py`, `finish_hop.py`, `top_jump.py`, or `clip_phase.py --part 0/1`
with `--out <new-config.json>`, then the unchanged
`scripts/try_inputs.py --config <config> --out <new-run> --timeout 240`.
All families use R000 as the harness parent; `clip_phase.py` encodes its alternate
prefix as input edits. Reobserve with the unchanged experiment-local
`experiments/E015-bill-route-rebuild/double-stomp/micro_observe.py --run <run> --out <new-observed>`.
The retained complete movies were also replayed from power-on with E015's
read-only `double-stomp/finish_probe.py`, through13400. The earlier direct-jump
failure probe uses E010's unchanged read-only probe. `summarize.py` verifies
original recorded output hashes and rebuilds this compact catalog.
