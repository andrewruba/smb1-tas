# E235 · Check the remaining archived 1-1 flag approaches

R000 reaches playable 1-2 on 2486 and the displayed axe on 17,868.
The earlier section target is 2465, conditional on the measured ending
path and its six-interval timer write by 1816. The best verified direct
flag route leaves X3266.75 on 1413, a quarter pixel short of the X3267
castle probe. The timing score is playable 1-2, then the calibrated axe.

E167 applied all modeled inputs to the two most advanced archived poses
per height and parent. This picked 24 of 162 distinct live E164 approaches
on 1278. E230 used one of the overlooked left-facing states to clear the
first flag-base foothold by a sixteenth of a pixel. It reached a direct
flag grab with a different fraction and direction, and tied playable
1-2. Other measured acceleration and vertical phases at the same body
position can change contact order. E208 covered the separate higher Y141
band.

## Fixed model and bounded replays

Use all distinct omitted E164 poses that meet the original E167 criteria:
early Y48 stair support, exact source frame 1278, active small Mario,
X at least 3145.5, Y145–176, raw speed at least 24, and descending or
steady vertical speed. This is 69 poses each from the stock and faster
surface archives. Pin each archive's full observations and each selected
source movie. The controller rows, including simultaneous directions and
the original second controller, must round-trip on replay.

Use E167's checked E127 movement and tile-contact calculation and its
permissive vertical cut. Recheck the two original-start FCEUX controls.
Apply all effective controller classes every update through 1289, and
merge only identical modeled poses at the same update, retaining one
input history for verification. Use the same reachability cut and the
same scoring as E167. Starting a different root may permit a new direct
flag contact height, earlier contact, or the saved direction and X
fraction required to reach the earlier castle check. Rank these outcomes
by both flag pose and timer projection.

Keep stock and faster-surface arms separate. Each is bounded at one
million live poses and 24 million updates. If an arm reaches a cap,
repeat its roots in up to six same-height arms under the same limits.
The total is capped at 96 million updates per parent, including the
first pass. Stop an incomplete arm at a limit and report only its covered
scope. No emulator runs occur in the movement comparison.

Reconstruct up to six selected controller movies and the standard restored
comparison through 2520. If the model finds no contact that qualifies
for earlier timing, replay up to one strongest reconstructed diagnostic.
The replay ceiling is 14,296 native updates including the controls.
Check the actual flag contact, castle task, timer write, and playable
1-2. An earlier playable 1-2 target earns a pinned original-start replay
through the calibrated axe and ending, with suffix repair if required.
Keep raw archives and generated trial movies under local/experiments/E235/.

```sh
python3 -B experiments/E235-one-one-remaining-flag-roots/remaining.py check
python3 -B experiments/E235-one-one-remaining-flag-roots/remaining.py model stock
python3 -B experiments/E235-one-one-remaining-flag-roots/remaining.py model lead
python3 -B experiments/E235-one-one-remaining-flag-roots/remaining.py replay
```
