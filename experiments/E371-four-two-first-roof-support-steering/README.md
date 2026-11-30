# E371 · Match ground steering from the first verified 4-2 roof support

The verified World 8 pipe entry is 7711 and playable 8-1 starts on
7933. A comparable latch on 7710 can reach playable 8-1 on 7912.
Any gain needs the correct warp activation, actual destination and
playable split, and original-start pinned FCEUX verification of
the displayed axe.

E310's pinned four-tap movie reaches the main roof at X757.0625/Y32
on 7546, fourteen updates before E362's recorded steering roots.
The retained trace has raw and cached speed 40, force 124, running
timer zero and vertical position fraction 168 at this support.
Different ground steering before the later roots may jointly change
position and motion while retaining the same ordinary no-jump fall.

## Bounded comparison

1. Verify the E310 original-start movie, trace and toolchain hashes.
   Match its first Y32 support, previous airborne update and the
   unchanged warp activation at camera X770 on 7596. Verify that
   the stored fraction is 168 throughout the unchanged grounded
   prefix and compare its complete E206 foot and side collision
   signature with the E345 fraction-248 representative. Only reuse
   those release gates if the profiles agree, including first pipe
   height. Check the loaded E025 roof and leftmost support edge.
2. Reproduce E345's 944 exact return targets on 7630 and 7631, using
   its existing 18-million-update limit per backward fall cohort.
   Use E342's relaxed release pairs and E362's lossless position
   bitsets, with the earlier E310 pace ceiling. Retain every exact
   reachable X and complete ground motion tuple allowed by the
   backward screen. Vary every distinct grounded control class and
   preserve simultaneous directions. Exclude a fresh jump or any
   prior departure from the uninterrupted Y32 roof.
3. Exclude only recorded exact position and motion overlaps with the
   completed E362 roots on 7560, the E358 root on 7584, and E345's
   fixed-position roots on 7596, once their fall profiles agree.
   Report the exclusions separately by date. Use at most 60 million
   represented ground advances, 450,000 exact states per layer or
   120 seconds. Record every completed date and any interruption.
4. Recover actual masks for each qualifying route. Use up to eight
   native continuations with its exact fall, the known E122 return
   and independent Down timings. Preserve both controller ports and
   FM2 commands. Require real warp control 6 and camera X770 before
   the fall, a correct World 8 latch by 7710 and the earlier playable
   split in pinned FCEUX from the original start. Verify the full
   run through the calibrated displayed axe if the split advances.
   Store bulk evidence in ignored `local/experiments/E371/`.

## Result

The pinned E310 replay confirms the airborne update before the Y32
support on 7546. The unchanged lead-in keeps fraction 168 through
warp activation on 7596 at camera X770. Fraction 168 shares E206's
complete foot and side collision signature with fraction 248,
including the 28-update descent to first pipe height. The backward
comparison reproduces all 944 targets for that profile.

The lossless bitset reaches 7631 after **33,030,951 represented
movement checks** across 85 updates. The largest layer contains
146,919 exact position and motion combinations. It removes four
exact E362 duplicates on 7560, one E358 duplicate on 7584 and all
64 E345 duplicates on 7596. None of the remaining steering paths
matches a favorable release. The scope is uninterrupted ground
steering from this pinned earliest roof position. No controller
path qualified for warp activation or timing replay.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
mkdir -p local/experiments/E371
python3 -B experiments/E371-four-two-first-roof-support-steering/first.py screen \
  > local/experiments/E371/screen.json
python3 -B experiments/E371-four-two-first-roof-support-steering/first.py report \
  | diff -u experiments/E371-four-two-first-roof-support-steering/evidence.json -
```
