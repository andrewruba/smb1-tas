# E450 · Look for a source-pipe camera hold on the plant-free 4-2 line

R000 is the reference. E447's original-start FCEUX movie enters the
source pipe on 7158 at X1348.9375 with zero scroll. The camera is
X1217 and the destination has already changed to 66/8. Its
unbraked native comparison keeps raw speed 40 and camera gap 131
through X1342.75/Y128 on 7152. The sought local change needs a
hold that permits X1348 at camera X1216 or earlier by 7160, while
preserving 47/0 through the entire descent. A successful source
continuation still needs World 8 by 7710, playable 8-1 by 7912
and the original-start calibrated displayed axe.

The verified game moves Mario and scrolls before it checks feet
and sides. At gap 131 ordinary movement cannot gain the missing
camera pixel. A deep foot or a side stop can start the 16-update
camera hold but stops raw horizontal speed and can push Mario
one pixel west. E222 checks the horizontal cost of stops from an
older running bridge. E351 and E398 apply ordered pipe geometry
to different fast routes. E447 checks the shallow-foot running
copy and ordinary ground braking. This comparison retimes the
tall-pipe jump on the plant-free line to look for a new shallow
or deep contact, and recomputes the pace bound from its measured
starting position.

## Bounded comparison

1. Authenticate the E447 pinned movie and the unbraked native
   observations, including the original-start matched control.
   Start at the live Y112 support after 7099 at X1210.25/raw40,
   camera X1079 and destination 47/0. Verify the source tile,
   movement, foot and side checks against the saved game source.
   Compute the earliest possible first reset from this cap line.
   Give the reset the whole capped move before the one-pixel
   west correction, then give up to two raw speed units of
   acceleration or one free eastward reset per update. Check the
   independent E351 ordered source model from the observed X1312.75
   descending root after 7140, making the same favorable motion
   assumptions as E351. Allow at most three million ordered
   movement checks and report any incomplete layer.
2. Replay the E447 anchor and at most 256 changed controller
   histories from its exact 7099 state. Use Right+B through 7163
   outside the edits. Test fresh A on 7100–7103 with holds of 9–24
   updates, plus either no separate brake, Left+B on 7146,
   Left+B on 7148, or Left+Right+B on 7148. Preserve controller 2,
   simultaneous directions, movie commands and the original start.
   Check live 47/0, speed, integer camera gap and camera hold on
   source contact and over the remaining horizon. The restored
   native control must match all pinned RAM samples. Allow at most
   25,000 total native updates for this first replay batch.
3. Prioritize measured states which can still reach the source
   mouth with adequate camera and the intended destination. If a
   real state permits an earlier useful latch, may replay up to
   eight effective Down choices through 7245 and preserve a
   qualifying original-start FCEUX movie. Keep bulk observations
   in the ignored E450 directory. Treat any plain early 66/8 entry
   as a route diagnostic, and scope any exclusion to the actual
   controller grid and the stated game geometry envelope.

## Follow-up at the last camera-safe column

The first ordered comparison reaches its three-million-move
limit during 7157. Complete it with up to nine million checks,
using a tighter favorable recurrence which grants the free
eastward correction only on steps before the terminal foot
probe. `HandlePipeEntry` occurs before the side correction, and
the deep-foot correction exits the routine without calling the
pipe check. Keep the initial cutoff and the relaxed comparison
separate. Quantify first west and east reset position bounds with
this terminal order.

The first native grid's farthest camera-safe state is X1347.75.
The ordered model gets to X1347.9375. Test whether a single changed
controller row reaches this final safe sixteenth on the original
E447 brake before its inherited Down. Replace each individual
7149–7157 row with each horizontal combination, with or without
B. Keep the 7158 Down and other movie rows. Use up to 72 changed
histories and 8,500 native advances through 7163, including the
restored control. Pin at most one legal input witness if it
reaches X1347.9375 at camera X1216 before Down, and record the
actual X, saved scroll and destination at the ensuing attempt.

If the single-row grid stops at X1347.875 on the earlier and later
checkpoints, combine each of those replayed changes with a separate
row from the same grid. Allow at most 112 two-row changes and 9,000
native advances, still retaining the original Down. Pin at most one
movie across both grids if it matches the last safe sixteenth by
7159. Preserve the native trace even when the ensuing attempt still
crosses the camera threshold.

For each paired movie that reaches that exact safe sixteenth by
7159, add Down on the immediately following row. Compare the
actual source foot probe and camera after this single update.
Allow at most seven new histories and 7,300 native advances.
The separately pinned two-edit movie remains the diagnostic
for the original Down timing.

## Results

The basic cap allowance gives 7151 as the first pace-eligible
reset, including a favorable free east correction on the end
update. Once the allowance requires the terminal X before the
foot correction, the latest possible 7151 west reset falls
5/8 pixel short at X1347.375. The first pace-eligible west reset
moves to **7152**. Even granting a fastest dry brake, immediate
low-speed skid and a one-pixel push, a first east reset has its
best terminal bound at **X1347.375** on 7160. These are favorable
position bounds without an assumption that the required terrain
contact is actually available.

The ordered source model reproduces 20 unbraked E447 movement
and collision pairs. It completes **5,327,936 ordered checks**
from the 7140 descending root under the terminal foot allowance.
No state reaches the pipe mouth with camera X1216 or earlier.
The farthest shallow top support is **X1347.9375** at X1216 on
7155 in the relaxed comparison. The 256 real jump/brake changes
complete in 23,611 native advances. They produce 212 first stops,
including 20 at the source on 7148. None keeps gap 132 at the
sampled source poses. The closest camera-safe pose in that grid
is **X1347.75** on 7154, four sixteenths west of the mouth.

Of the 63 one-row tests, the farthest live X at camera X1216 is
**1347.875**. The 111 two-row tests produce seven samples at the
exact **X1347.9375** safe boundary. The [pinned witness](candidates/boundary-sixteenth.fm2)
changes 7151 to Right alone and 7152 to Left+B. It reaches that
last safe pre-mouth sixteenth on 7156 at Y128, raw speed 19,
camera X1216 and destination 47/0. All 16 native samples agree
with original-start FCEUX. Keeping the original Down on 7158
enters at X1349.9375 with camera X1218 and 66/8.

All seven immediate Down attempts find the two source top tiles
`$10/$11` and initially latch with 47/0. The smallest camera
crossing is **X1348.8125 at camera X1217**, with +1 saved scroll
on 7159. The other crossings reach X1218 with +2. All seven
select 66/8 by 7163. The paired-input diagnostic is one
sixteenth from the mouth at the last safe camera position, and
each actual crossing still needs one or more additional held
camera pixels. No earlier intended destination or timing
continuation is verified here.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E450-four-two-plant-free-source-camera-hold
python3 -B "$experiment/contact.py" | diff -u "$experiment/evidence.json" -
```
