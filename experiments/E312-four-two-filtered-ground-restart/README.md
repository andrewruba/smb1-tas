# E312 · Compare a filtered Right+Down restart at the 4-2 clip

E294 reaches X564.0 at running speed on 6843 with 129 integer camera
pixels. The earlier ordinary source approach needs X564.125 and at
least 132 pixels of separation on that same update. A correct source
entry by 7160 must preserve area 47/0 through descent. Actual playable
8-1 and the calibrated displayed axe determine any run-time gain.

## Exact root and prediction

Use E294's pinned original-start [recovery movie](../E294-four-two-low-force-wall-recovery/candidates/recovery.fm2)
immediately after 6796. Small Mario is grounded at X478.4375/Y128,
camera X361, raw and cached speed 1, horizontal force 184, facing
left and moving right. The running-speed flag is 40, the running timer
is zero, Left is blocked and the side timer is 15.

`PlayerCtrlRoutine` clears the effective directions on a grounded
Right+Down update. `GetPlayerAnimSpeed` still reads the unfiltered Right,
which matches the moving direction. This can clear the running-speed
flag without the skid that clears horizontal force. `X_Physics` sets
the current force before that flag changes, and the filtered direction
leaves the old facing in place. With Right+Down on 6797, the predicted
friction step reaches raw speed zero and force 24. The left-side
correction then gives X479.4375 at camera X361 with timer 16. Plain
neutral should keep the old running-speed flag, while B alone or
Left+B can skid to force zero and leftward movement. The differences
matter to the first airborne acceleration. They require replay.

On E236's zero-speed 6796 floor, Left matches the moving direction
and is already masked by the wall. Matching Left+Down has the same
movement as Left without B there. E297 tested resets without Down
from the exact positive-speed E294 state. E300 varied the earlier
wall fall and A launches with horizontal directions and B. Compare
the distinct E294 grounded action here.

## Bounded controller comparison

Choose one grounded preparation update on 6797, 6798, 6799 or 6800.
Before it, use a uniform sequence of neutral, B, Right+B or
Left+Right+B. Compare neutral, B, Left+B, Right+Down and Right+Down+B
on that update. Keep A released through the selected preparation.
Use Right+B afterward through 6800. This makes 65 fixed input rows
or sequences before deduplication, plus the untouched parent and
restored check. Match all parent samples to the pinned trace. Use at
most 7,200 native advances in this arm, including the original start.

From each preparation date, retain at most one distinct Right+Down
result whose effective movement differs from all three matched
ordinary controls. Count running flag, force, moving direction,
facing, raw and cached speed, collision mask, camera and remaining
hold when checking equivalence. The earliest date retains the
predicted 6797 state if observed. For later dates, prefer farther X
while keeping camera X361 and a longer side timer. Keep the matching
neutral, B and Left+B histories for direct comparison. Preserve the
exact controller prefixes and compare the selected preparation states
against the observations again during recovery.

For each selected family, try fresh A one update after the
preparation or two updates after it, filling the latter gap with
neutral or B. Independently choose all four directions on the launch
with B held, and hold A for one, two or three updates. On the next
airborne update compare Right+B with B only, keeping the chosen A
hold intact. Use Right+B afterward through 6843. This permits at
most 72 policies per prefix, 16 prefixes and 1,152 changed schedules
across two native batches, with untouched and restored controls.
Cap both arms together at 80,000 advances. Preserve simultaneous
Left+Right, all commands and controller 2.

Record actual positions, speed, facing, force, first open Y112 shelf
support and the last camera-held update. Score X, raw speed and
integer separation on 6843. A route needs X564.125, raw 40 and at
least 132 camera pixels to warrant a separate source-pipe test.
Independently replay the strongest qualifying route or most useful
distinct preparation from the original start in pinned FCEUX. Allow
one additional replay if it separates the best held-camera and
forward-pace results. Keep bulk observations and unselected movies
under ignored `local/experiments/E312/`.

## Verified result

The preparation checks match the prediction. Right+Down on 6797
preserves force 24, clears the running-speed flag and retains rightward
movement. The neutral comparator has the same pose but keeps flag 40.
B and Left+B instead leave force zero and leftward movement. All five
preparation inputs move Mario one pixel east with camera X361 and
side timer 16. Right+Down with or without B gives the same measured
movement. The 65 preparation schedules provide seven distinct filtered
states, with one selected on each of 6797–6800.

The two continuation batches complete 1,008 distinct schedules. The
preparation and continuation runs total 68,220 native advances.
Pinned FCEUX independently matches all 30 retained native full-RAM
samples for each changed witness from power-on.

| Route | X on 6843 | Integer camera separation |
| --- | ---: | ---: |
| E294 inherited control | 564.0 | 129 |
| Best matched ordinary control | 559.375 | 130 |
| [Fastest filtered route](candidates/fastest-filtered.fm2) | 551.25 | 126 |
| [Best filtered route with 132 pixels](candidates/held-camera.fm2) | 541.75 | 132 |

The fastest filtered route uses Right+Down on 6797 and holds
Right+B+A on 6798–6800. Its held camera ends on 6812. The held-camera
route waits with neutral through 6799, presses Right+Down on 6800,
then uses neutral again on 6801. It jumps with B+A on 6802–6803 and
Right+B+A on 6804. The camera remains X361 at X493.9375 on 6818,
then advances to X363 on 6819. Its preserved separation costs
22.375 pixels of pace at the 6843 checkpoint. No route qualifies for
the 7160 source attempt or a timing claim.

[Compact evidence](evidence.json) records the preparations, actual
endpoints and original-start replay hashes.

```sh
python3 -B experiments/E312-four-two-filtered-ground-restart/restart.py prep
python3 -B experiments/E312-four-two-filtered-ground-restart/restart.py launch
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 -B \
  experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E312-four-two-filtered-ground-restart/candidates/held-camera.fm2 \
  --out local/experiments/E312/pin-1 --start 6796 --end 6843
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 -B \
  experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E312-four-two-filtered-ground-restart/candidates/fastest-filtered.fm2 \
  --out local/experiments/E312/pin-2 --start 6796 --end 6843
python3 -B experiments/E312-four-two-filtered-ground-restart/restart.py pins \
  | diff -u experiments/E312-four-two-filtered-ground-restart/evidence.json -
```
