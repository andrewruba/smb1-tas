# Repair the faster 1-2 recovery through the warp

The coast-force lead is now a complete, surviving route into 4-1. It activates
the correct warp four frames earlier, but enters the pipe six frames later than
R000 and reaches playable 4-1 on the same frame, **3981**. This is a useful
transfer and route-repair result, not a frame-rule save or a faster TAS.

This arm used **1,758 explicit entries in five harness runs**, including four
explicit no-op controls, from a 2,500-entry allocation separate from the startup
arm. The remaining 742 entries were unused. All variants use controller inputs
only, including opposite directions. The shared harness, emulator and ROM remain
unchanged. Exact counts, hashes, configurations and retained input differences
are in [run-summary.json](run-summary.json); every explicit entry is in
[screening.csv](screening.csv).

## Outcome and transferable mechanism

| Retained state | Correct warp activation | Pipe entry | Playable 4-1 |
| --- | ---: | ---: | ---: |
| R000 reference | 3720 | 3766 | 3981 |
| First complete repair | 3716 | 3773 | 3981 |
| Threshold-aware return | 3716 | 3772 | 3981 |

The zero-cost coast preparation supplied by the parent arm changes fractional
acceleration force from 196 to 200 without changing X, Y or camera through frame
3548. Later clip recovery gains 1.9375 pixels. That lead moves Mario off the roof
before the inherited jump. Merely jumping earlier descends onto a Piranha Plant;
longer holds hit the ceiling and do not provide safe extra airtime.

Three frames of Left before the old jump preserve a grounded frame at 3663.
A fresh jump at 3664 held for two frames then survives the plant. This consumes
some position lead and changes the camera relationship. The inherited turn stops
with camera 2813, below the required 2816, so a later turnaround is needed to
activate the correct warp. The first repaired return subsequently reaches 4-1.

The return landing provides a second application of threshold-aware acceleration.
One grounded Left+B boost produces speed -25 and force 208. Right on the next
frame adds 152 to the fraction, carries into the signed speed, and leaves -24.
Jumping then selects the walking cap, even though the preceding frame reached 25.
Two Left+B frames instead produce -26/236; Right leaves -25/132. The fresh jump
keeps the running cap of 40 and doubles acceleration because facing right differs
from movement left. Full leftward speed arrives at 3749, three frames before the
first repaired return. Pipe alignment and landing reduce this to one frame saved
at pipe entry. **Track fractional force and facing through the entire setup.**

`X_Physics` and `ImposeFriction` in the verified disassembly implement the cached
speed threshold, facing multiplier and fractional carries. This is an application
of that existing mechanism, not a claim that it is a newly discovered SMB trick.
The negative control `j3740-n1-pR-h4` and successful `j3741-n2-pR-h4` are included in
[selected-checkpoints.csv](selected-checkpoints.csv).

## Bounded families, specified before their trials

First, a read-only observer replayed the parent's existing 61-entry long-roof-hold
search. All 60 changed variants die at frame 3697 or 3699. The unmodified prefix
survives by missing the roof jump and stalling. This replay adds no new input
entries. A state already dead before turnaround cannot test a warp activation
hypothesis, so the search first repairs survival.

1. **Roof-edge phase, 354 entries.** Use the coast-force and immediate-RB ground
   recovery seeds. Branch 3654; end 4100. Clear A during 3661–3670; jump at 3663 or
   3664, held one or two frames. Before takeoff, insert Left or neutral starting
   3655–3662 for one to three frames, ending before the jump. Preserve remaining
   horizontal inputs. Each seed has 176 tuples and one no-op. Nine coast variants
   survive the plant and reach beyond X2945 at frame 3720. The selected latest
   three-frame Left brake reaches X2945.9375/Y91, camera 2813, warp control 1.
   The ground seed's surviving variants miss the intended roof trajectory.
2. **Surviving turnaround and return, 1,171 entries.** Branch 3700 from the
   selected coast survivor; end 4100. Turn at 3706+dt for dt=0..4. Return hop at
   3738+dj for dj=0..8, held four or six frames. Down-only pipe pulse at 3766+dd
   for dd=-2..10. Set RB at turn-3, R at turn-2 and turn-1, LR at turn, then LA for
   five frames and L until hop-3; LB at hop-2, R at hop-1, LA for the chosen hold,
   L through hop+8, neutral remainder through 3790. The Down pulse overrides its
   frame. This yields 1,170 tuples and one no-op, executed as exact 900/271-entry
   batches. The initial unsplit config was rejected before execution by the
   unchanged 1,000-entry harness limit; no trials were run for that rejection.
   Fourteen variants reach correct playable 4-1, all at 3981. The earliest correct
   pipe entry is 3773. Faster pipe entries without control 4 go to the wrong area.
3. **Return running threshold, 233 entries.** Branch 3737 from the first complete
   repair; end 4100. Fresh jump at 3739–3745, with one to four LB boost frames;
   optionally place one R or LR facing-preparation frame before the jump.
   Require the boost sequence to start at or after 3738. Hold A for one, two,
   four or six frames. Keep L through jump+8, then neutral; hold Down alone during
   3760–3785 to catch the first valid pipe entry. Clear inherited jump/Down inputs
   throughout 3738–3790. There are 232 tuples plus one no-op. Ninety-five changed
   variants reach 4-1; the no-op does too. The earliest pipe entry is 3772, and all
   successful variants still reach playable 4-1 at 3981.

All families use the complete correct 4-1 predicate: world index 3, level 0,
mode 1/task 3, engine 8, area type 1, area pointer 194, entrance page 6, X page 0.
No blank target or absence of engine 11 alone establishes success.

## Retained movies and exact suffix

- [coast-roof-survivor.fm2](candidates/coast-roof-survivor.fm2): edge trial
  `coast-j3664-h2-p3661-n3-L`; survives the plant but has an unrepaired warp turn.
- [coast-complete-4-1.fm2](candidates/coast-complete-4-1.fm2): turn trial
  `t2-j6-h4-d9`; valid complete 1-2 route, pipe 3773.
- [coast-threshold-return-4-1.fm2](candidates/coast-threshold-return-4-1.fm2):
  return trial `j3741-n2-pR-h4`; best retained complete 1-2 route, pipe 3772.

The final movie includes the parent's Right coasting preparation at 3509–3517,
then Left at 3661–3663 and the fresh A pulse at 3664–3665. Turn preparation uses
neutral at 3701–3704, RB at 3705, R at 3706–3707, LR at 3708, LA at 3709–3713
and L through 3737. The return uses LB at 3738–3739, R at 3740, LA at 3741–3744,
L at 3745–3749, neutral at 3750–3759, Down at 3760–3785, and neutral through
3790. All later inputs are inherited from R000. The machine-readable differences
from R000 in `run-summary.json` are authoritative, including frames whose
requested mask was already identical to the parent movie.

## Reproduction and evidence

Generators `edge.py`, `turn.py` and `return.py` produce the exact families above.
Use the existing `scripts/try_inputs.py` with each seed and its generated config.
Split the turn list at entry 900 without duplicating the no-op. `observe.py` and
`observe.lua` replay a completed harness job with read-only movement/enemy logs;
they assert restored RAM/frame count and repeated baseline observations.

Run `python3 experiments/E017-acceleration-physics/transfer/repair/catalog.py`
to rebuild the compact evidence from the ignored local runs. It verifies every
generated config against the executed job, movie hashes, no-op comparisons and
unchanged shared harness hashes. It also compares the final selected continuation
against an original-start replay made with the existing E015 read-only probe.
That replay confirms activation 3716, pipe 3772 and correct next-ready 3981;
[original-start-checkpoints.csv](original-start-checkpoints.csv) retains the
relevant state. The manifest records the original probe and all five input runs.

The `first_observed_control4` column is left-censored when a family branches after
activation: the return observer reports 3738 because control 4 was already set.
Use the original-start activation frame, 3716, for comparisons. The parent experiment independently replayed the final candidate from the
original start in FCEUX: pipe entry 3772, correct playable 4-1 at 3981, and
calibrated displayed finish at 17868, tying R000. The final visual endpoint was
inspected. The [parent verification catalog](../../verification/continuation-validation.json)
holds that independent evidence.
No record promotion is justified by these tied next-section and full-run times.
