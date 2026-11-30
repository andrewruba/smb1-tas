# E358 · Match ordinary 4-2 ground steering before the camera locks

E122 and E311 enter the correct World 8 pipe on 7711 and reach playable
8-1 on 7933. A comparable 7710 latch can reach playable 8-1 on 7912.
Use actual warp activation, the destination and playable split, and the
original-start calibrated displayed axe to score any improvement.

E345 excludes the qualifying ordinary falls from its 64 exact E132
movement states at the same frame-7596 roof position. E343 checks ten
measured shifted preparations. E356 investigates a prelock jump.
Ground steering during the twelve updates before the usual lock
could jointly change X and horizontal force while retaining the stock
dry fall. A changed position or movement state may reach an exact
E345 release that the fixed roots missed.

## Bounded comparison

1. Use the pinned E122 history through the frame-7584 E197 state at
   X852.0625/Y32, raw and cached +40, camera X740 and warp control
   zero. Validate E197's unchanged and changed control traces through
   the original lock, together with E345's verified ground movement.
   Give the model the favorable loaded shaft and camera lock. A real
   controller playback must produce warp control 6 and camera X770
   before the release and the correct warp destination on entry.
2. Reproduce only the fraction-248 E345 backward targets on 7630 and
   7631, with the original 18-million-update limit per cohort. Check
   that E342's broader frame-7620 pace envelope admits the same
   relaxed roots and covers all geometric releases by frame 7633.
   Reuse the exact E145 fall and the favorable return bound. The
   starting fraction stays 248 on grounded updates because this arm
   has no fresh A press, ordinary roof reland or earlier run-off.
3. Match these targets from 7584 through 7631 with distinct E345 ground
   input classes and exact X, force, speed, facing, movement direction,
   running flag and timer. Use backward relaxed X and raw-speed
   reachability to prune. Deduplicate force and timer setup paths by
   exact state. Remove any pose on frame 7596 already in the E345
   fixed-position E132 set. Report genuinely new motion at the old
   X separately from changed X. Use at most 18 million ground
   advances, 180,000 states per layer or 90 seconds. Report if a
   date is unfinished.
4. A qualifying release earns up to eight native return schedules
   and Down timings with the matched fall inputs and the known E122
   return. Preserve both controller ports, movie commands and any
   simultaneous inputs. Check actual activation, latch by 7710 and
   the playable 8-1 split, then verify any earlier latch and full
   displayed axe timing from the original start in pinned FCEUX.
   Keep bulk evidence in ignored `local/experiments/E358/`.

## Result

The backward fall check reproduces 416 exact target states for 7630
and 528 for 7631 with the pinned vertical fraction 248. The wider
frame-7620 E342 position envelope gives the same relaxed qualifying
pairs and covers all 820 geometric releases by 7633.

The search completes the frame-7584 to frame-7631 comparison in
11,697,693 movement checks, with a largest layer of 140,436 states.
At frame 7596 it removes nine exact duplicates of the E345 roots.
It retains 28,664 states at 24 shifted positions from X880.5625
through X882 and 101 new motion states at X882.0625. There are 535
release transitions that match a target position and speed, including
107 with matching facing and running flag. Zero match the complete
motion required by a favorable fall.

No new controller movie qualified for activation or timing replay.
The result covers ground steering without a jump from the pinned
E197 state. It preserves the existing 7711 verified World 8 latch.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
mkdir -p local/experiments/E358
python3 -B experiments/E358-four-two-grounded-prelock-steering/grounded.py screen \
  > local/experiments/E358/screen.json
python3 -B experiments/E358-four-two-grounded-prelock-steering/grounded.py report \
  | diff -u experiments/E358-four-two-grounded-prelock-steering/evidence.json -
```
