# E478 — Check uncovered source descents from the early tall-pipe jump

R000 is the full-run reference. E460's original-start early-tall-pipe
movie clears the obstacle and preserves the plant-free run at raw
40. It has X1342.75 on 7152 at a 131-pixel camera gap. E460 tests
holds of 12 to 40 updates on selected 7098 and 7099 launches and
runs ordered collision checks on six of the observed descent roots.
The closest modeled support has X1347.9375 at camera X1216.

Advancing another ordinary whole pixel from that limit produces
camera X1217. E450 sees 66/8 during descent after trying exactly
that crossing. Check whether a different descent from the same
early launch permits a side hold while enough horizontal pace
remains. Earlier A releases change the gravity before the tall
pipe. They may expose early support and different source geometry.

## Bounds

1. Authenticate the E460 ROM, native descent batch, FM2 inputs and
   pinned original-start reference. Compare the two fastest
   proven clearance prefixes, one on each of 7098 and 7099.
   Keep the preceding near-pipe jump and pad as measured. Try all
   previously omitted continuous holds of 1 to 11 updates,
   retaining Right+B and no new input outside those holds.
   Include a restored control. Observe tall clearance on 7112,
   first source stop, first pipe-top support and safe X through
   7160. Use at most 22 changed tapes and 11,000 native advances
   through 7163, retaining both controller ports and all commands.
   If A6 produces the earlier grounded Y64 cap pose on 7111
   or 7112, start a fresh A jump one or two updates after that
   support. Keep the original A6 launch and compare holds of
   1–8 or 12 on the new jump. Read the live X1256 Piranha slot,
   the later overhead tile and whether the fresh jump creates
   a different source descent without spending longitudinal
   speed. Use at most 36 new tapes and 11,200 native advances.
2. For the archived E460 descents and the new short holds, retain
   observed raw-40, nonascending origins with 47/0, no side hold
   and at most one pixel lost against the cap line at 7146.
   Deduplicate by the complete ordered-model tuple, including
   vertical force and Y fraction, and verify the measured 7147–
   7160 transitions against loaded stock terrain. Compare all
   additional origins in one ordered union, using E450's
   terminal foot bound and the actual camera ceiling. The union
   drops duplicate states after each update. Limit the model to
   30 million advances and report any incomplete layer. Include
   every different root from the fresh jump on the tall pipe.
3. A new measured or modeled safe mouth earns bounded legal
   Down inputs and original-start FCEUX through the descent.
   Confirm 47/0 by 7160, World 8 by 7710, playable 8-1 by 7912
   and the calibrated displayed axe if the earlier boundary
   survives. Pin a distinct useful controller-backed contact
   only if it provides a new source or continuation state.
   Keep bulk data under ignored `local/experiments/E478/`.

## Results

The 22 short holds use 9,601 native advances. The twelve holds
of 6–11 updates clear the first tall side at X1242.75/raw 40 on
7112. The straight continuations lose Mario near the active
X1256 Piranha. A6 from 7098 gives the earliest support in this
comparison at **X1240.25/Y64 on 7111**, with raw 40 and camera
X1109. The 7099 launch with A6 gives support one update later
at X1242.75.

The new footing allows a fresh jump from the tall pipe itself.
The 36 relaunch histories use 11,085 native advances. Both
earlier relaunch dates clear the live Piranha. In all nine
7114 launches the plant catches Mario on 7115. Of the 27
plant clearances, 26 land on the source top with their original
pace and one stops on the source side on 7148. First shallow
support spans 7148–7151. The final camera-safe running position
is X1347.75 on 7154, with only 131 camera pixels.

On the [retained relaunch](candidates/short-tall-pipe-relaunch.fm2),
A6 starts on 7098 and a fresh A2 starts on 7113. The latter
clears the X1256 plant at X1250.25/Y49 on 7115. The first
source-top support comes on **7151 at X1340.25/Y128, raw 40**,
three updates later than E460's support with identical horizontal
pace. The measured vertical state remains airborne on 7150.
Original-start pinned FCEUX matches all 38 sampled native
states. A fresh minimal-mode process supplied the trace after
the earlier launches ended without complete observations.

The archived E460 inputs supply 68 distinct 7146 movement
and vertical states at cap. Six had already been screened.
The 27 new capped relaunch histories add 16 distinct roots.
The ordered collision model matches 2,646 native updates across
the source descents. The union of 78 additional roots completes
**11,575,362 checks**. Its latest first west correction is still
7150, two updates before the first pace-eligible reset under
E450's favorable terminal bound. The model reaches
**X1347.9375 at camera X1216** and
finds zero camera-safe pipe-mouth positions through 7160. This
leaves the intended source latch and World 8 timing unchanged.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
python3 -B experiments/E478-four-two-early-source-descent-coverage/coverage.py \
  | diff -u experiments/E478-four-two-early-source-descent-coverage/evidence.json -
```
