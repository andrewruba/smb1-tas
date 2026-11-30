# E470 · Compare the frame-6943 hold and earlier bridge restart

R000 remains the full-run record. E448's pinned 6943 foot path
holds 131.75 pixels at camera X745 on 6966. Its best bridge
reaches X910.625 at raw 40 on 6982, one position pixel and one
integer camera pixel short. It had compared seven of the 64
recorded phase roots and fixed the last held controller row
when testing the later running jump. E449 covers the different
6941 and 6942 dates. E456 closes the 6944/745 contact ceiling.

On E448's best tape, Mario starts 6966 facing 3 and moving east.
Right without B reaches X876.75 at raw 24 and force 132, then
sets facing right. Left+Right without B should keep the same
held X, raw speed and force but retain facing 3. Right+B on
6967 can then use the old facing difference and reach raw 26.
Test whether an earlier Left preparation and fresh A preserves
that gain as the camera releases, using the same principle as
the first-strip E461 result.

## Bounds

1. Authenticate E130, E215, E423 and the E448 original-start
   release trace. In the stock dry 6927 A11 path, compare a
   first descending west reset on 6943 at X744, X745 or X746
   camera. Reuse the E456 granted first-foot sets. Grant the
   full X fraction range at camera plus 111, every four-aligned
   force, cache 0–40, either cardinal facing and either stored
   running-speed class. Fix raw zero, rightward movement, the
   west collision mask and timer 16, with the running timer
   expired. Use the E416 ordered carry to timer 1. Any slower
   first foot with separation one pixel smaller is below the
   target under E423's restart envelope. Limit the three
   superset comparisons to four million checks per camera
   and 160,000 live states per layer. Distinguish synthetic
   bounds and controller-reachable histories.
2. At adjacent cameras X744 and X746, compare exact openings
   for the original 72 force and the recorded 0, 120 and 200
   force origins from 6921. Check the same dry physics and
   probe order and compare exact holds. Allow four million
   requests per camera/force and 360,000 live opening states.
   Preserve a contact witness if the measured scenario earns
   either gap 132 or an adjacent hold of at least 131.75.
3. From E448's pinned force-4 late movie, branch after 6965.
   Compare Right or Left+Right on 6966, each with or without B.
   On 6968–6970 try one Left with or without B before a fresh
   Right+B+A held 1, 2, 4 or 6 updates. Also try fresh Right+B+A
   without the turn on 6968 or 6969 for 1 or 4 updates, and a
   straight Right+B control for each held choice. Through 6982,
   limit the native batch to 116 changed tapes and 10,000
   advances. Score actual held X and bridge position, speed and
   camera independently. Confirm the best genuine gain and the
   unchanged tape in original-start FCEUX. A bridge with
   X911.625 at raw 40 and gap 132 earns the intended 47/0 source
   by 7160, World 8 by 7710, playable 8-1 by 7912 and calibrated
   finish check. Keep FM2 commands and controller 2 intact.

Store bulk output under ignored `local/experiments/E470/`.

### Adjacent-tape continuation

If a controller-backed X746 hold is farther east at the same
date with at least 131 integer pixels, compare its actual
bridge with the X745 winner. Restore each of the four
measured-force prefixes, carry its exact contact and hold,
then compare the straight Right+B continuation and three
restart schedules. Keep Left+Right without B on 6966 for
the restart, and Left with or without B on 6968 followed by
one Right+B+A update on 6969. The third restart keeps Left
without B and extends A to two updates. Allow 16 changed
tapes through 6982 and 10,000 native advances. A verified
advance over the X745 winner at raw 40 and at least 131
integer pixels earns an original-start replay, even if its
fractional held gap is smaller. The two bridge gate conditions
are still independent.

Use E423's broader precontact position screen to check whether
all 16 first-foot fractions granted at X746 can be reached in
the same dry opening. Keep only its admitted fractions and
repeat the same held upper bound, within four million checks.

### Nearby force values at the original camera

If the X745 release is one sixteenth short of bridge pace,
keep its tested controller rows after 6921 and vary the incoming
force by 4, 8, 12, 16 or 20 units in either direction. Compose
only the E215 capped airborne coast histories that reproduce
the measured 6921 start. This changes the initial force while
keeping the same post-6921 controller schedule. Compare at most
ten changed tapes and one same-force comparison through 6982.
Limit this batch to 9,000 native advances. Bank any true gain
that preserves the 6943 foot, 131.75 held pixels and raw 40
on the bridge. Replay a new pace gate witness from power-on.

## Results

The broad synthetic screen covers 167,936 granted first-foot
states per camera in 1,444,687 stock movement checks. X744
has no hold at or above 131 pixels. X745 caps at **131.75**
held pixels, covering the remaining force roots for this
geometric upper bound. A fully granted X746 foot also allows
131.75, but the separate E423 precontact screen limits the
incoming X746 foot to **X858.4375**. Repeating the carry from
that smaller domain caps X746 at **131.25** held pixels.
The eight exact opening checks finish in 11,390,329 checks
and produce 38,201 distinct contacts at X744 and 5,182 at
X746. Each of the four X746 force roots reaches X877.25 on
6966. The synthetic upper bounds do not supply playable
openings for any extra states.

The X745 batch compares 116 configured schedules in 8,971
NES advances. The [earlier restart](candidates/earlier-release-jump.fm2)
adds Left to the last held Right on **6966**. All held X and
force observations tie that E448 control. The unchanged
Right+B on **6967** now reaches raw 26 instead of 25 and
gains the first **1/16 pixel**. Moving E448's Left prep and
one-update A jump to **6968 and 6969** extends the gain to
**15/16 pixel** by 6982. X745 still needs 1/16 pixel of pace
and 1/4 pixel at the held boundary. The ten neighboring force
prefixes and the force-4 comparison take 8,566 NES advances.
The force-0, -8 and -12 realizations also tie X911.5625 while
holding 131.75 pixels. None advances the camera or pace gate.

The 16 X746 trials complete in 9,226 NES advances. At camera
X746, the [force-0 restart](candidates/east-camera-restart.fm2)
hits X857.4375/Y118 on 6943 and ends its hold at X877.25
with force 140 and raw 24 on 6966. The same left-facing
release reaches **X912.0625/Y151** at raw 40 on 6982.
That is **23/16 pixels ahead of E448** and **7/16 past the
position target**, while retaining 131 integer camera pixels.

| Verified route | Last held X / camera | Bridge X / raw speed | Bridge gap |
| --- | ---: | ---: | ---: |
| E448 original | 876.75 / 745 | 910.625 / 40 | 131 |
| Earlier X745 restart | 876.75 / 745 | 911.5625 / 40 | 131 |
| X746 force-0 restart | 877.25 / 746 | 912.0625 / 40 | 131 |

Original-start pinned FCEUX replays match every overlapping
native update for the E448 control and both retained FM2s.
The first Qt startup for each variant timed out before writing
observations. Retrying the identical movies in fresh runtime
directories with the alternate Qt mode supplies the verified
traces. No tape reaches both bridge gates, so source and World
8 timing remain unmeasured in this experiment.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E470-four-two-6943-release-phase
export QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy
python3 -B "$experiment/release_phase.py" bound
python3 -B "$experiment/release_phase.py" edge-bound
python3 -B "$experiment/release_phase.py" adjacent
python3 -B "$experiment/release_phase.py" native
python3 -B "$experiment/release_phase.py" east
python3 -B "$experiment/release_phase.py" pin
python3 -B "$experiment/release_phase.py" neighbors
python3 -B "$experiment/release_phase.py" report | diff -u "$experiment/evidence.json" -
```
