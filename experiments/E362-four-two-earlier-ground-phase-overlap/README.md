# E362 · Match 4-2 ground steering from all 64 earlier roof phases

The verified World 8 latch is 7711, with playable 8-1 on 7933.
A comparable 7710 latch can reach playable 8-1 on 7912. Verify
the real warp activation, destination, playable split and calibrated
displayed axe in pinned original-start FCEUX for any improvement.

E358 changes ground steering from one pinned frame-7584 state and
finds no ordinary release with a favorable 7710 return. E132 already
records 64 distinct horizontal force phases at frame 7560, before
E358's branch. A different joint position and phase at camera lock
could reach an E345 release that these narrower starts miss.

## Bounded comparison

1. Use E132's verified local phase archive and check its stored
   movie, trace and runtime hashes. At frame 7560 require grounded
   X792.0625/Y32, raw and cached eastward speed 40, retained fall
   force 144 and vertical fraction 248. Keep one original movie
   prefix per exact movement state. Recheck E197 ground and roof
   controls. The screen grants the loaded warp geometry, and any
   qualifying movie must actually enter the correct warp mode.
2. Reproduce E345's two exact fraction-248 release cohorts on 7630
   and 7631 with an 18-million-update cap per backward cohort. Use
   E342's verified comparison of the broad pace and relaxed release
   pairs. Derive necessary position and raw speed pairs backward
   from E345. At each frame the stock pace caps X from above because
   every ordinary movement update advances by at most raw 40. Keep
   every remaining exact X for each complete movement tuple. A bitset
   may encode these positions without a width approximation. Count
   individual represented movement advances within the cap.
3. Compare all distinct grounded controller classes without a jump
   or earlier roof departure, preserving simultaneous directions.
   Use exact ground force, speed, facing, direction, running flag and
   timer. Exclude the checked E358 origin at frame 7584 and E345's
   exact fixed positions and motion tuples at frame 7596. Stop at
   100 million movement advances, 600,000 exact states per layer
   or 120 seconds for the ground screen. Report all completed dates
   and any limit reached. Recover actual masks by walking backward
   through the exact layers if a release matches.
4. Give up to eight native continuations to controller-reachable
   matches, using the recovered fall inputs and the known E122
   return and Down timings. Preserve both controller ports and all
   FM2 commands. Require warp control 6 and camera X770 before the
   fall and a correct World 8 pipe latch by 7710. Independently pin
   any earlier latch and the resulting playable 8-1 split and full
   displayed axe timing from the original start in FCEUX. Keep raw
   traces and search output under ignored `local/experiments/E362/`.

## Result

The E132 traces confirm all 64 force phases at frame 7560. The roots
share X792.0625/Y32, raw and cached speed +40, camera X680, warp
control zero, running timer zero and vertical fraction 248. The
backward fall check reproduces 416 exact releases on 7630 and 528
on 7631 with a favorable return.

The position bitset marks the exact distance lost from the capped
pace, in sixteenths of a pixel. An update shifts each set bit by
40 minus the new raw speed. Intersecting with the backward positions
retains every still-admissible X and uses one bit per exact position.

The comparison completes all 71 updates through 7631 in 32,259,344
represented movement checks. The largest layer holds 146,919 exact
position and motion states across at most 9,348 motion tuples. It
removes the one identical E358 root at 7584 and all 64 E345 roots
at 7596. None of the remaining paths reaches any of the 944 exact
favorable release states. No new controller movie qualified for
warp activation or timing replay. The verified latch remains 7711.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
mkdir -p local/experiments/E362
python3 -B experiments/E362-four-two-earlier-ground-phase-overlap/phases.py screen \
  > local/experiments/E362/screen.json
python3 -B experiments/E362-four-two-earlier-ground-phase-overlap/phases.py report \
  | diff -u experiments/E362-four-two-earlier-ground-phase-overlap/evidence.json -
```
