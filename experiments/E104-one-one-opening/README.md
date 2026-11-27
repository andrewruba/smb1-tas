# E104 — Carry a faster 1-1 opening into the first bonus pipe

R000 starts playable 1-1 on 196, reaches running speed 40 on 228,
enters the first bonus pipe on 564 and reaches the underground room
on 655. R000 stays at raw speed 40 every update from 228 to the pipe
top landing on 558. The goal is to enter by 563 and carry the lead
through the bonus room and flagpole to playable 1-2 by 2465. R000
starts 1-2 on 2486. The [conditional ending gate](../E047-flag-moving-direction/README.md)
is a six-interval timer write by 1816. A record requires original-start
FCEUX completion, the displayed axe endpoint, and ending verification.

`HandlePipeEntry` checks Down and the two different pipe top tiles.
At this pipe the left/right tiles occupy X912 and X928 at Y144.
Small Mario's feet require integer X at least 916 and a valid
descending sample that lands at Y112. The original frame 558 ending
position is X903.0625, raw speed 40, facing 2 and force 220. Five
uninterrupted running updates reach X915.5625, 7/16 pixel short.
`PlayerCtrlRoutine` filters Down while grounded when a horizontal
direction is held. Down alone on 563 can reduce speed to 39,
increasing the required lead to 1/2 pixel if the force is too low.

The source predicts two legitimate input setups for preserving
running speed on the Down frame. The first adds Right to airborne
536 and 537, raising the retained force by 144 modulo 256 without
changing position at the running cap. Right+B from 559 through 562
then leaves force 224 rather than 80 before Down. The other keeps
A held for 19 updates from 535, predicts the pipe landing on 563,
and uses Right+Down while Mario is still airborne at controller
filtering. Both retain the same 7/16 minimum distance from
the original line. These are source predictions until replayed.

## Opening input search

Run from exact R000 power-on with the unmodified NTSC PRG0 NES game.
Branch after frame 196 at X40/Y176 with speed and force zero. Choose
each of the 32 masks made from Right, Left, Down, B and A on every
next update through 240. Keep Left+Right masks intact and retain
both-port original history outside the experiment window.

The experiment-local worker adapts [E037](../E037-startup-input-beam/README.md).
It uses complete emulator savestates and read-only observations.
The normal bounded harness runs fixed histories and does not pick
new controller states on each layer, so it is used for separate
fixed entries below. Rank by X plus three updates at the current
horizontal speed and select at most one state per movement bucket.
Use up to 256 retained states, reserving up to 96 each for grounded
and airborne motion, then fill from the same ranking. Protect the
record path. Exact 2 KiB RAM merging is a layer heuristic and does
not replace the full savestate. The search is bounded by 360,448
adaptive updates in addition to direct and restored parent controls.
Keep full logs and exports under ignored `local/experiments/E104/`.

An opening position at least 7/16 pixel farther right on the same
frame at running speed can justify adapting the subsequent obstacles.
An earlier intermediate lead without enough later X is diagnostic.
Keep distinct grounded and airborne states for that comparison.

```sh
python3 experiments/E104-one-one-opening/beam.py --check
python3 experiments/E104-one-one-opening/beam.py
```

## Fixed pipe timing controls

Starting after 534, test five force schedules consisting of no
added Right, Right on 536 only, 537 only, both, or all of 536–538.
Preserve A in those rows. Follow each with Right+B on 559–562 and
Down on 563. Separately hold A for 18, 19 or 20 updates from 535,
crossed with Down alone or Right+Down on 563. These 11 changed
histories restore the existing Down on 564 and all other later
inputs. Score engine-3 entry and correct underground control by 655.
At most 2,107 native updates include the separate R000 control and
restoration. Replay the force and airborne candidates from power-on
in pinned FCEUX when their decisive state is reproduced.

```sh
python3 experiments/E104-one-one-opening/pipe.py --check
python3 experiments/E104-one-one-opening/pipe.py
```
