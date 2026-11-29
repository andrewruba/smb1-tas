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
