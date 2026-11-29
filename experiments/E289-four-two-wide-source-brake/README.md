# E289 · Brake into the 4-2 source pipe with the wider camera

The E288 wider movie enters the pipe on 7161 at camera X1215 and
X1348.4375, carrying one pixel of saved scroll. The camera then moves
during the pipe descent, and the parser replaces the intended
destination 47/0. The E236 remake enters on the same update at camera
X1216 with zero scroll and reaches playable 8-1 on 7933. Test whether
a different brake keeps the wider camera's extra pixel through the
descent. The main target is the intended playable 8-1 before 7933,
followed by the calibrated axe timing from the original start.

## Exact starts and movement

Use both E288 original-start replays after 7151. The wider start is at
X1333/Y128 with camera X1200, and the remake is X1333.5/Y128 with
camera X1201. Both are grounded at raw speed 40. Match the saved
horizontal fields, scroll and positions on every subsequent control
update through their latches on 7161 before trusting the model.

E222 verifies open side contacts and the X1344/X1360 top pipe
metatiles. The small-player foot offsets are +3 and +12, so integer
X1348–1356 can use the pipe. In the retained Y128 posture, scroll runs
before the foot check. To hold the destination, require zero integer
displacement on the latch and camera X1216 or west. Camera displacement
matches positive whole pixels while Mario is running at the observed
offset. Keep the exact acceleration remainder, cached speed, facing,
movement direction and running timer in the comparison. Read
PlayerCtrlRoutine, ScrollHandler, DoFootCheck and HandlePipeEntry from
the verified source. E121 evaluated the same grounded physics from a
slower approach, and E210 evaluated the deadline allowing artificial
airborne movement and landing.

## Bounded comparison and replay

Compare all ordinary grounded direction and B movement classes from
7152 through 7161, preserving Left+Right and Up+Down masks. Use no
fresh A and keep nonnegative speed. For the search, effective Down
serves as the latch input on a single update. Any earlier effective
Down movement class can be represented by another input with the
same movement and no pipe latch. Deduplicate each frame by exact
movement state and traveled distance, then require the observed
pipe approach and camera condition. Stop if either root exceeds
150,000 live states or five million distinct movement evaluations.

For each deadline, separately grant up to two pixels of initial
eastward position in sixteenths and move the camera by the matching
integer amount. This holds the integer separation and other starting
movement fields fixed. Report the minimum offset in this comparison
as a model target. This comparison introduces no moved or modified
starting states into the game.

Replay up to two distinct qualified wider entries from power-on in
pinned FCEUX through 7940. Keep both controller ports and the exact
original movie outside the planned brake. Compare the source latch,
camera and destination through descent, intended warp room, World 8
entry and playable 8-1. If a changed run reaches playable 8-1, verify
the calibrated final timing on the strongest selected movie and
check the ending. Use pinned replay because the archived public
title inputs diverge before gameplay in the native harness. Keep
bulk data and unselected movies in ignored local/experiments/E289/.

## Verified result

The calculation matches 20 archived movement and scroll updates.
The exact searches evaluate 50,306 remake and 39,696 wider movements.
Before keeping a prefix, the search allows an immediate reduction
to walking speed 24 and a two-unit change per update. It keeps
prefixes only when these allowances and the extra two pixels could
reach the mouth while reducing the final speed below one pixel per
update. The comparison covers ordinary nonreversing grounded motion.

| Start after 7151 | Extra X needed for 7160 in the model | Qualified exact states on 7161 |
| --- | ---: | ---: |
| Remake at X1333.5 | 0.75 pixel | 18 |
| Wider at X1333.0 | 1.25 pixels | 46 |

Both selected wider brake histories replay from power-on and match
the modeled latch on 7161 at **camera X1215 with zero saved scroll**.
One reaches X1348.9375 and the other X1348.875. Both preserve 47/0
throughout descent, gain playable warp-room control on 7236, enter
the World 8 pipe on 7711, and reach playable 8-1 on 7933. Their
full RAM matches the remake from the entry animation on 7235
through the last measured frame, 7940.

The retained [wider camera entry](candidates/wide-camera-entry.fm2)
completes at **17,868 displayed frames**. The timing replay detects
the internal axe on 17,867 and the ending on 18,757. The three
captured frames show the playfield sprites, their disappearance at
17,868, and their return. The revised brake makes the wider route
playable through the intended warp and the ending. The one-pixel
camera difference is gone by room entry, and there is no timing
gain. The 7160 values are conditional position targets for the
two exact late movement starts, excluding new contact geometry.

```sh
python3 -B experiments/E289-four-two-wide-source-brake/brake.py screen
python3 -B experiments/E289-four-two-wide-source-brake/brake.py play --index 0
python3 -B experiments/E289-four-two-wide-source-brake/brake.py play --index 1
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 -B scripts/measure_timing.py \
  --movie experiments/E289-four-two-wide-source-brake/candidates/wide-camera-entry.fm2 \
  --out local/experiments/E289/finish-wide-0 --limit 19000
python3 -B experiments/E289-four-two-wide-source-brake/brake.py report \
  | diff -u experiments/E289-four-two-wide-source-brake/evidence.json -
```
