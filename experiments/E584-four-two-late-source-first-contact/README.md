# E584 · Test a later first source-pipe contact

R000 is the displayed-axe reference. From the real
7112 tall-pipe footing, E581's A2 on 7113 reaches
X1333.5 at the first Y128 contact on 7151. The selected
brake uses one sixteenth and enters with zero saved scroll
on 7161. E529 deliberately skips an ordinary shallow foot
and reaches a deep foot the next update on a slower route.
More useful places for a new camera hold are farther east,
where there is less distance left to run after the reset.
Test the previously omitted long jumps from the same early
tall-pipe footing for a genuinely later first contact.

The verified dry update applies horizontal movement and
scroll before the foot samples. The shallow foot can accept
Down on the first landing, with direction bits still live
for that update because it starts in air. A deep foot can
set the side timer, but resets horizontal speed and leaves
without testing the pipe. A shove must preserve enough pace
to support another ordinary mouth probe by 7160.

## Bounds

1. Authenticate the E581 and E576 original-start movies,
   E581's native A2 cap descent, verified stock game code,
   and the actual source tiles. From the true 7112 top,
   compare fresh A on 7113–7115 held continuously for
   19–35 updates. Keep Right+B otherwise and include the
   A2 short-arc cap control. Replay 52 actual controller
   histories through 7163, within 10,500 native advances.
   Track live 47/0, first shallow versus deep or side
   contact, cap pace and the camera when the first
   pipe-mouth feet would be available.
2. Select up to four actual clean cap running descents
   on 7149, including the unbraked A2. Prefer the latest
   first shallow foot that occurs by the deadline and at
   most one earlier and one later different descent. Verify
   their exact movement and ordered foot/side recurrence
   against the unchanged native paths through the first
   contact. Test all ordinary horizontal/B effects after
   7149 with A released. Record the first side-mask change
   and stop that branch, separately allowing a favorable
   reset recovery with a free east correction or two raw
   units of acceleration each update. Require terminal X
   before any correction. Compare genuine airborne Down
   with each direction/B combination on 7154–7160. Track a
   zero-scroll 47/0 pipe, first shallow mouth contact on
   the same Down, and positive scroll separately. Keep
   actual X and the complete dry movement state. Grant
   no movement from actors. Limit the exact comparison to
   10 million movement checks and 200,000 states per root.
   End a branch at its first clean shallow foot after
   testing Down on that update. When the sides are clear,
   a settled Y128 branch cannot hit the upper source side.
   E529's measured minimum return excludes fresh A by the
   deadline. Require any attainable later walk-off to be
   too far west for the terminal mouth even with cap pace.
   Keep the already measured dry brake as the control for
   that horizontal timing. A broad first pass carrying the
   settled feet was halted at the layer limit.
3. Pin one real new useful contact, earlier entry, or
   first-landing Down diagnostic from the original start.
   For a diagnostic, prefer one pixel of saved scroll
   and observe the destination all the way through the
   transition. Verify World 8 by 7710, 8-1 by 7912 and
   calibrated axe if the intended 7160 gate improves.

Keep both controller ports, FM2 commands and opposing
inputs. Bulk output stays under ignored `local/experiments/E584/`.

### Pass the top row on the deeper long jump

The live 7113 A19 falls at speed four and reaches Y138
at the 7151 reset. If a small earlier brake keeps both
feet west until 7153, the first contact could instead
come on the pipe's Y176 body row. A shallow contact
there may leave horizontal speed intact, even though
the body tiles differ from the entrance tiles.

From the actual 7140 row of that one long jump,
compare all ordinary airborne horizontal/B effects
through 7153. Require forward motion and the actual
fall phase. Keep clear paths only until first contact
and count all real deep or lower support geometries.
Use 200,000 moves and 40,000 states per layer. Check
the existing rightward path with the same loaded last
brick and both pipe rows. If a viable lower Y144 foot
appears, use the one original-start allowance on its
strongest actual position and velocity. Press effective
Down on the landing and again on 7160. Verify the expected
body contact, any same-update side stop, camera, speed,
source side bits and destination through 7163. Retain the
movie as a witness to the contact or the intended descent.

If all paths from the 7140 state touch by 7152, start
from the preceding measured 7139 state and open 7140 as
one extra brake update, within the same limits. The exact
last-brick collision check still applies to both branches.

## Results

All 52 changed native tapes and the restored control use
9,866 advances. Holds A19–35 converge to one descent per
launch date. The reference A2 supplies a fourth phase.
All first contacts occur on **7151**.

| Launch | First contact | X after contact | Raw speed |
| --- | --- | ---: | ---: |
| 7113 A2 | Shallow Y128 | 1333.5 | 40 |
| 7113 A19–35 | Deep Y138 | 1332.5 | 0 |
| 7114 A19–35 | Deep Y134 | 1332.5 | 0 |
| 7115 A19–35 | Shallow Y128 | 1333.5 | 40 |

The exact comparison matches 26 native updates and checks
144 movements from the four 7149 roots. None moves the
first foot to the mouth. The most favorable recovery from
either deep contact allows at most **X1340.625 on 7160**,
7.375 pixels short of X1348. The clean shallow routes are
the same ordinary brake case already measured in E581.

From the 7140 state, 16,668 ordered movements leave 116
states clear on 7151. They all stop on 7152 at Y142. One
more brake update from the 7139 state adds 29,232 checks.
It finds nine states still clear on 7152. Their 81 pad
effects on 7153 all land briefly at Y144 and take a
same-update west correction.

The [original-start witness](candidates/lower-body-contact.fm2)
uses Left on 7140–7150, neutral on 7151, Right on 7152 and
Right+Down on 7153. FCEUX matches 28 inherited observations
and all 14 changed updates through the first contact. At
incoming **X1332.9375/Y146**, only the right foot touches
the body tile `$14`. The foot snaps to Y144. The next
side check moves Mario one pixel west and stops him at
**X1331.9375**, camera X1200 with timer 16. Down is
effective on the first body contact and again on 7160.
Both updates stay in ordinary play with destination 47/0.
Even the favorable recovery allowance gets only to
X1338.0625 on 7160. The lower contact verifies a later
camera hold and leaves the frame rule unsaved.

[Compact evidence](evidence.json) · [Native results](results.csv)

```sh
set -o pipefail
experiment=experiments/E584-four-two-late-source-first-contact
python3 -B "$experiment/late_contact.py" | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/late_contact.py" --csv | diff -u "$experiment/results.csv" -
```
