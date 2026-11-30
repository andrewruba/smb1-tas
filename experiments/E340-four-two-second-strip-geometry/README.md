# E340 · Compare different contact geometry at the second 4-2 strip

E311 enters the correct 4-2 source pipe on 7161 and the World 8 pipe
on 7711, then starts playable 8-1 on 7933. The earlier comparison
needs source destination 47/0 by 7160, World 8 by 7710, and playable
8-1 by 7912. The 6982 bridge screen requires X911.625 and 132 integer
camera pixels. Verify an earlier split at the calibrated axe before
counting a run gain.

## Starting state and hypothesis

Start on the pinned E130 `fast-descent.fm2` at X810.5625/Y176
and raw speed 40 on 6921. E224's joint recovery begins at the
6940 Y118 stop, with the camera at 745. Its last held X876.75 on
6963 is 1/4 pixel shy of X877. E307 covers the same geometry with
right facing. E154 verifies a first inward foot response from a
different side stop, and E178 varies crest steering over fixed
jump profiles. A different jump phase can give an extra correction
or put the floor closer to the final upper side correction. A
more western first stop helps only if it keeps enough inward
contact and bridge pace.

Check `JumpSwimSub`, `DoFootCheck`, `DoPlayerSideCheck`, and
`ImpedePlayerMove` in the verified PRG0 source. Use the measured
E224 brick and floor geometry, including the order of both foot
probes before the side probes. Track vertical speed and fraction
and the actual end of the last camera hold.

## Bounded comparison

1. Screen observed live upper-strip contacts in the E130 edge,
   E154 early-launch and E178 crest archives. Check run, trace,
   and selected movie hashes. Keep the first low foot or side
   stop in each history, together with its complete movement and
   vertical state. Keep distinct vertical geometries, preferring
   at most four poses per geometry with the greatest camera-relative
   position. Include the pinned E130 and E154 controls.
2. Compare fresh jumps on 6923–6926 from the E130 floor. Use an
   uninterrupted A hold of 6–15 updates, or 8–11 updates with one
   A release on the third or fifth update. On the update before
   launch try Right+B, Left+B, or Left+Right+B. Use sustained
   Right+B otherwise, or add one two-update Left+B pulse at a
   relative offset of 3, 6, 9 or 12. Keep A independent of steering.
   Use the bounded controller harness through 6952. Cap changed
   histories at 1,000, with direct and restored controls and at
   most 50,000 native advances. Preserve both controller ports and
   all movie commands. Collect the same first-stop observations.
3. For up to 24 distinct starting poses selected from these sets,
   vary all effective direction and B masks through descent and
   the last held update, and the E224 grounded masks and up to
   one late fresh jump if its path is clear of the bricks. Use
   the same fixed vertical recurrence until the lower floor; report
   different vertical contacts outside this recovery separately.
   Validate the recurrence against the two pinned controls. Merge
   exact states, with a 160,000-state layer limit and five million
   total modeled advances. Score both the 132-pixel hold and the
   optimistic forward projection on 6982. Native-replay up to six
   qualifying or otherwise improved holds through 6982, checking
   the retained trajectory. Independently pin a useful witness
   and any actual bridge qualifier using original-start FCEUX.
   A measured joint pass earns a separate source-pipe continuation.

Keep exhaustive observations and unused exports under
`local/experiments/E340/`.

## Results

The native scout completes **984 changed histories** and the
restoration check, using 37,487 emulator advances. It records 426
first stops. The saved comparisons supply 1,550 distinct movement
and vertical starts across 61 post-stop trajectories with A released.
The selected 24 roots include 14 new scout histories. Their predicted
first lower support ranges from 6955 through 6966. Each has 11 updates
between the last possible correction and that support, so changing
the absolute landing date supplies no additional recovery update on
the floor in these profiles.

The model matches 72 held updates across three original-start
pinned FCEUX controls and completes **2,756,328** advances over the
selected roots. Branches reaching a different upper support are
excluded, as are recoveries that would need to continue after the
camera hold expires. A late ground hop is allowed only in the final
six movement updates, where its rise stays clear of the brick row.
The best result is the existing E130 geometry at X876.75 and camera
X745 on 6963, **1/4 pixel short** of the 132-pixel hold. The E154
comparison reaches X876.6875 with camera X746. None of the new
geometries passes both the hold and bridge screens, so the comparison
produces no new pipe timing or calibrated run result.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E340-four-two-second-strip-geometry/geometry.py scout
python3 -B experiments/E340-four-two-second-strip-geometry/geometry.py screen
python3 -B experiments/E340-four-two-second-strip-geometry/geometry.py report \
  | diff -u experiments/E340-four-two-second-strip-geometry/evidence.json -
```
