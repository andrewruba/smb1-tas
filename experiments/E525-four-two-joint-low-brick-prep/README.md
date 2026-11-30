# E525 · Compose first-floor phases with the low-brick running jump

R000 is the full-run reference. E520 verifies a clean A17
launch on 6966 with raw-40 lift support and an exact tie with
E512 at the shore. Its A4 launch one update earlier has a
1/16-pixel bridge lead and falls too low for the lift. E521
closes multi-input preparation from the two pinned 6953 held
states. E516 derives 3,072 first-floor phases from capped
head-bump coasts. That comparison maximizes the ordinary run
at cap and never tests these phases jointly with the fresh
running-class A switch.

## Bounds

1. Authenticate E516's twelve E512 head contacts and derive the
   same E516 capped head-bump coast phases, E500 6929 shelf
   departure and fixed 6938 side recovery. Check actual E512
   and E516 dry motion and camera. Compare every derived 6949
   floor through 6953 and retain the farthest X for each motion
   state and held camera. After release, keep the farthest X for
   each motion state and integer separation at least 123.
2. On 6965–6968 compare the running-class fresh-A change and
   independent ordinary airborne directions through update
   eight, preserving nonnegative motion and the actual loaded
   terrain. Record the farthest X at the head threshold
   X904 as well as the cap-line position. Allow 25 million
   movement checks and 250,000 states per layer. Test at most
   two new qualifying leading recipes with A15/A17/A19/A21
   through 7059. Allow 8 changed movies and 8,900 native
   advances, with one original-start pin if a real shore lead
   or a wider equal-pace camera state survives.
3. Separately authenticate E520's native A4 on 6965 after
   Left+B on 6964. After frame 6972, re-press A when its head
   has reached the clear column on 6973. Compare continuous
   A18 or A through 6994, with Right+B or B alone underneath.
   Keep the original button sequence outside that window.
   Allow four changed movies and 7,600 native advances through
   7059. Compare the vertical force, head clearance, actual
   lift support and bridge X to the unchanged A4. The stock
   falling force remains installed after an airborne re-press.
   Confirm the actual vertical and lift behavior before crediting
   any different support or later section gain.

Preserve both controller ports, opposite directions and movie
commands. Keep bulk observations in ignored `local/experiments/E525/`.

If the exact 6965 takeoff improves on E520 without reaching
the long-arc head threshold, use its exact preparation and A4
once through 7059. Allow 7,400 native moves. Pin the result from
original start when the added fraction survives to the bridge,
and verify the actual first lift-side correction and support.

## Results

The pre-reset calculation reproduces all 3,072 E516 derived
floor phases. The combined prep and running-jump comparison
completes **5,481,716 motion checks**. The best 6965 launch
reaches **X901.6875 on 6972**, 2/16 pixel ahead of E512 and
1/16 ahead of E520. A long jump still needs another 37/16
pixels to clear X904 on that update. The launches on 6966–6968
reach the required head column while tying the E512 cap X.
No long jump qualifies for a new shore run.

The same 6965 preparation with A4 clears the brick on 6973 at
X904.1875/Y140. The [pinned movie](candidates/earlier-two-sixteenths.fm2)
reaches **X926.6875/Y146 at raw 40 and gap 123 on 6982**. It
retains both sixteenths carried into the bridge. On 6983 it
reaches the lift from the west at Y150 while the support top
is Y133. The side correction leaves X928.1875 at raw zero.
Two further west corrections follow on 6984–6985. It never
gets dry shore support in the tested window. Original-start
FCEUX matches all 164 native samples.

All four airborne A re-press trials on the original E520 A4
movie match its vertical force, height, collisions and side
timer through 7059. With Right+B they also match every X and
camera sample. B alone changes X on 6987 by removing the first
eastward recovery acceleration, and the camera follows that
change on 7001. It does not change lift clearance. The two
native batches use 14,879 moves. There is no dry-shore gain
or earlier source latch from this comparison.

[Compact evidence](evidence.json) · [Result rows](results.csv)

Reproduction uses the E512 and E516 pinned traces and the ignored
E520 `e512` replay archive.

```sh
set -o pipefail
experiment=experiments/E525-four-two-joint-low-brick-prep
python3 -B "$experiment/prepare.py" | diff -u "$experiment/evidence.json" -
```
