# E245 · Start the 8-4 water-pipe return hop from an earlier floor

R000 enters the water pipe on 16549 and first controls in water on
16719. Its displayed axe is on 17,868. The target is actual entry
on 16548 or earlier, correct playable water before 16719, and a
calibrated original-start pinned FCEUX finish with the ending.

E241's transferred turn selects water one update early on 16514
and reaches the mouth deadline at X3406.4375. It needs X3404.9375
or farther west. Its return hop first grounds on 16531 with
raw speed −24. One Left+B update brings the running cache past
25, but a subsequent facing preparation then delays the main
return jump to 16534. At that date a running jump from Y128
cannot clear the pipe side before the last useful crossing.
An earlier ground contact with useful leftward speed may free
that preparation update. It must still select the water room.

## Exact launch comparison

Use the [E241 original-start movie](../E241-eight-four-published-turn-transfer/candidates/published-turn.fm2)
through 16501. Its verified stock small Mario is at X3447.9375/Y128,
raw speed 23, force 252, facing left and camera X3335. It reaches
ground here after a different outbound jump from the E139/E173
anchors. E241 itself tested the original hop on 16511 and mostly
changed inputs after that hop. Compare earlier one- and two-update
A holds and a separate grounded turnaround.

For the hop families, branch from the exact anchor. Inherit B-only
coasting up to the preparation one update before takeoff. Independently
use B, Right+B, Left+B or Left+Right+B on the preparation update.
Jump on 16507–16511 with B and neutral, Left or both directions.
Hold A one or two updates. Use Left+B afterward except for either
no pulse or a two-update Right+B pulse beginning two, three or
four updates after takeoff. Preserve the scheduled A during the pulse.
Continue the selected Left steering through 16534.

For the 24 no-hop schedules, choose the first turn on 16508–16511.
Use B, Right+B or Left+Right+B on that update, followed by Left+B.
Either keep Left or use Right+B two and three updates after the
first turn. Inherit all original movie commands and Controller 2.

Run the 480 hop histories and 24 ground histories in three bounded
native batches through 16534, with direct and restored controls.
Measure water selection, actual grounded Y128 poses, direction,
subpixel X and speed. Keep full trace frames 16524–16534. Compare
to the exact E241 controls. Prioritize distinct loaded footings
by relaxed leftward travel to 16548, then earlier floor; reserve
one for the earliest distinct floor reached before 16531. Keep
up to eight candidates, plus the exact 16531 E241 control root
if it does not already appear. Eligible stock ground roots have
X3426–3468 and are grounded no later than 16532. The return
comparison below stays in actual emulator gameplay.

## Bounded pipe return

From each selected state try A on the next update, or one or two
updates later. On any delay use B, Right+B, Left+B or Left+Right+B
throughout the wait. Jump with Left+B+A, hold A for 3, 6 or 10
updates, and continue Left+B afterward. Compare continuous Left
with one neutral pulse or a Right+B pulse six updates after
takeoff, preserving A. On 16548 try Down or Left+B+Down, then
Down through 16550. All other inputs come from the exact E241
movie. There are up to 1,458 returns in three batches through
16725. Actual water entry and playable water determine progress.
Pin a distinctive new ground contact or best changed return from
power-on. An earlier playable water earns a separately verified
original-start finish attempt.

```sh
python3 -B experiments/E245-eight-four-early-return-floor/return_floor.py check
python3 -B experiments/E245-eight-four-early-return-floor/return_floor.py scout
python3 -B experiments/E245-eight-four-early-return-floor/return_floor.py return
python3 -B experiments/E245-eight-four-early-return-floor/return_floor.py report
```

Bulk output remains under `local/experiments/E245/`.
