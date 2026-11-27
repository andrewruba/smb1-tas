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

## Verified results

The opening beam completed 340,928 adaptive updates and passed the
direct/restored R000 check. The largest generated leads were 1/16
pixel on 220 and 223 and 1/8 pixel on 221 and 222. Its furthest
generated and retained endpoints both tie X108.0625 on 240. The
earliest 1/8-pixel movie keeps Mario grounded on 221 at X63.0625
and raw speed 28. Pinned FCEUX reproduces that lead. With the
inherited inputs it trails by 1.1875 pixels on 228 and by 9.5 on
240, where it is still on the ground. The beam produced no
horizontal lead on or after frame 224.

All eleven pipe variants enter on 564 and reach the intended bonus
room on 655. At 655, all twelve native episodes including R000
have the same 2 KiB RAM digest. Two original-start pinned FCEUX
observations confirm both ways to keep speed 40 and preserve Down
at X915.5625/Y112 on 563:

- **Grounded.** Two Right inputs at the previous running cap
  leave force 108 at the pipe landing. Force is 224 before the
  Down press and 16 after it.
- **Airborne.** The 19-update hold reaches X913.0625/Y109 on 562
  and lands at Y112 with Down on 563. Its running speed survives
  and its force changes from 220 to 164.

The retained [airborne Down movie](candidates/airborne-down.fm2)
also completes in pinned FCEUX from power-on. Playable 1-2 is
2486, the internal axe is 17867, the calibrated displayed finish
is 17868 and the ending is 18757. The three screenshots around the
finish match the E001 baseline byte for byte. The first full
replay's offscreen Qt launch timed out without a trace. The
minimal Qt rerun completed. See the [compact evidence](evidence.json).

```sh
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 experiments/E017-acceleration-physics/physics/trace.py --movie local/experiments/E104/beam-001/candidates/layer_x-221-1.fm2 --out local/experiments/E104/fceux-peak-001 --start 196 --end 240
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 experiments/E017-acceleration-physics/physics/trace.py --movie local/experiments/E104/pipe-001/candidates/force-both.fm2 --out local/experiments/E104/fceux-force-001 --start 535 --end 655
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 experiments/E017-acceleration-physics/physics/trace.py --movie local/experiments/E104/pipe-001/candidates/air-h19-right-down.fm2 --out local/experiments/E104/fceux-air-001 --start 535 --end 655
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 scripts/measure_timing.py --movie experiments/E104-one-one-opening/candidates/airborne-down.fm2 --out local/experiments/E104/fceux-air-finish-002 --limit 19000
python3 experiments/E104-one-one-opening/catalog.py
```

Either measured pipe setup still needs 7/16 pixel from a separate
earlier gain. The tested opening histories supply no such lead
and R000 remains the verified benchmark.
