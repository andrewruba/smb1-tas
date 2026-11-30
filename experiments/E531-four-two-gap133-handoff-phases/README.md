# E531 · Retune the later gap-133 stacked-brick handoff

R000 is the full-run reference. E479's walking jump from 6902
stops at X791.9375/Y53 on 6924 and adds its last east correction
on 6933, reaching X800.8125/Y69 at camera X680. Its next update
reaches Y72, when the upper side probe leaves the row. An adjacent
A release can move that height boundary. E479 tests walking coasts
with the original A length. E483 rechecks the floor restart on
only its fastest tied native phase and E479. E509's independent
air steering screen uses the distinct camera-X681 running route.

## Bounds

1. Authenticate the E479 original-start `faster-gap-133-shore`
   replay and both E483 paired native archives. Check the actual
   X680 stop, east corrections and Y112 floor. Use E479 and the
   fastest measured E483 whole-position tie for native walking
   variants. From their still-rising 6915 sample, keep the exact
   6902 launch and directional controls. Compare total A holds
   15–22 and independently resume Right+B on 6934, 6935 or 6936
   after the existing Left+B followed by B-only. Keep the remaining
   prefix, the 6951 jump and the 6988 edge tap. Allow at most 48
   changed movies and 22,000 advances through 7054. Track the
   first real zero-raw correction at 6924 or later, last inward
   contact, held camera, floor support and cap pace.
2. From the original and all archived E483 and new variants at
   measured 6944 Y112 support, keep distinct motion states with
   held camera X680 and timer five. Verify the archived dry motion
   through 6964 where the stock geometry applies. Compare every
   ordinary nonnegative grounded input through the last held
   update on 6948 and into fresh running A on 6949–6956. Require
   integer X813 while held and actual shelf before launch. Use
   independently chosen airborne directions through 6964, keeping
   the farthest X for each exact movement state and vertical class.
   Allow eight million advances and 150,000 states per layer.
3. A raw-40 result faster than E479 with gap at least 133, or a
   wider gap with comparable pace, earns the two best prepared
   launches with A1 or A2 and the 6987–6989 edge taps. Limit this
   to 12 additional replays and 9,500 moves through 7054. Verify
   one pace or wider gain from original start. If the first
   comparison finds an extra inward correction or distinct useful
   support, pin that measured diagnostic if a shore gain fails.
   Preserve both controller ports, simultaneous directions and
   original commands. Keep bulk output under ignored `local/experiments/E531/`.

## Results

The two walking batches compare **48 changed movies** in
21,058 native advances. The closest shorter hold, A16, first
stops on 6923 at X790.4375/Y54 and camera X679. Its last east
correction is on 6930, and the dry shore holds only 125 camera
pixels. A18 reaches X792.9375/Y52 at raw 24 on 6924, then snaps
onto the upper row in the next update without the X680 side
hold. The longer A choices similarly lack the required zero-raw
contact and never produce a gap-133 shore. At A17, delaying the
restart past 6933 leaves the side probe at Y72 and reduces the
held X. Both seeds reproduce the existing gap-133 movie with
the 6934 restart, and neither adds an east correction.

Combining the archive and new movies yields **46 distinct actual
6944 floor states**. The model matches 980 dry movement and
camera updates. All grounded and independent airborne choices
in the bounded comparison use **2,923,938 movement checks**.
The last held X is still 813.4375, yielding 133 pixels of gap.
The best capped line jumps on 6951 and ties E479 at X848.3125
on 6964. The next launch date's best line is X848, and the
two newly compared later launch dates trail it. No result
qualifies for a new shore continuation or independent movie.

[Compact evidence](evidence.json) · [Result rows](results.csv)

Reproduction uses the ignored E479 `fceux-gain` trace and the
two E483 `coasts` and `coasts-remaining` archives.

```sh
set -o pipefail
experiment=experiments/E531-four-two-gap133-handoff-phases
python3 -B "$experiment/handoff.py" | diff -u "$experiment/evidence.json" -
```
