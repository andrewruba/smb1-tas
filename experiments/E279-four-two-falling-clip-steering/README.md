# E279 · Steer during the falling 4-2 brick clip

R000 begins playable 8-1 on 7933 and reaches the displayed axe on
17,868. E122 and the E236 remake enter the correct source pipe on 7161,
reach playable control in the warp room on 7236, and enter the World 8
pipe on 7711. Try to recover at least 5/8 pixel before the long source
approach while preserving the delayed camera. The score is the first
playable 8-1 update and eventually the calibrated displayed axe.

## Starting state and hypothesis

Use the exact E236 remake FM2 through update 6790, with the original-start
pinned FCEUX trace from E237 as the reference. At that point, Mario is at
X473.5625/Y118, with camera X361, raw speed 0, cached speed 2, horizontal
force 96, facing and moving left, side timer 16 and collision mask 253.
The next six original updates use neutral input. The block pushes Mario
one pixel east on each update until he lands at X479.5625/Y128 on 6796.

Airborne friction uses the side-masked direction. The following collision
test can use the resulting speed to repeat the correction or let Mario
start moving. A different correction or force on the way down could change
the launch while there is still enough side-timer coverage to hold the
camera. E254's independent direction choices end at 6790, E265 begins at
6794, and E242 begins from the grounded 6796 state. See the local game code
at `prg.asm:4165–4188`, `4783–4789`, `5091–5128` and `11547–11583`.

## First scout

Independently set player-one Left and Right on 6791, 6792 and 6793, including
both together. The 64 schedules include the original control. Preserve all
other bits, including the remake's A and B throughout. Inherit the original
movie through 6843 after the three edited rows. Use the existing native
replay harness to restore the 6790 state, replay an unchanged control and
observe full RAM through 6843. Compare the branch and the complete unchanged
trace to the pinned archive. Report the first positive raw speed, the first
grounded Y128 support, the 6812–6816 shelf samples, and the end position,
speed and integer camera separation.

The ordinary source-approach screen requires X564.125 on 6843, operating
at running cap, with integer player X minus camera X at least 132. At that
position, camera X432 is the limit. The remake has X563.5 and camera X431.
An earlier positive-speed update or a new floor or shelf state is a useful
observation for a separately defined continuation. A direct pass earns a
source-entry evaluation under a separately bounded plan.

## Destination and timing gates

For the measured 4-2 source geometry, effective Down must align both feet
on the source pipe at X1348–1356/Y128–132 by 7160. The useful destination is
47/0. At camera X1216 the enemy parser's rounded reach is X1504. At X1217
it reaches X1520 and can load 66/8. A camera of at most X1216 with
nonpositive saved scroll is sufficient to keep 47/0 in the measured setup.
E260 replays the early Down at X1216 with saved scroll +1, reaches X1217
one update later and rewrites the destination on 7162. E128 verifies that
starting the 7160 descent at camera X1217 with zero scroll also loads 66/8.

The ordinary descent is 48 updates and the measured correct room setup is
27 more. A correct 7160 entry would therefore target playable warp-room
control on 7235, followed by the World 8 pipe on 7710 and playable 8-1 on
7912 if E122's continuation keeps its relative timing. This would beat the
7933 split by 21 updates. These later times are targets for replay.

## Results

The nesl control reproduced the E237 title-screen input divergence. At
6790 it had Mario at X40/Y176 with camera X0. The exact pinned remake had
X473.5625/Y118 with camera X361. The native output was retained for
calibration, and its candidates supplied only controller movie files.

The same 64 schedules ran in pinned FCEUX with the original title inputs
intact. The first and restored controls match every one of the 54 archived
RAM observations. Every altered schedule lands on the lower floor on 6796.
The earliest positive speed remains 6798, and 55 changed schedules reach
the open shelf in the observed 6812–6816 range.

Seven Left-only schedules tie the remake at X563.5 and camera X431 on
6843. Their change lowers the cached raw speed from 2 to 0 before the
floor, and all seven rejoin the remake's full RAM by 6797. The separate
[original-start replay](candidates/left-on-6793.fm2) with Left on 6793
matches every RAM byte on 54
observations. The 56 schedules containing Right lose at least 1.9375 pixels
by 6793. Their best inherited continuation uses neutral, Right, then Left.
It lands with force 144 at X475.5 and reaches X528.1875 and camera X405 on
6843. The best changed history is therefore still 5/8 pixel short of the
source screen. This closes the tested direction-only interval with the
inherited launch. No schedule qualified for a pipe or split trial.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
python3 -B experiments/E279-four-two-falling-clip-steering/steer.py check
python3 -B experiments/E279-four-two-falling-clip-steering/steer.py run
python3 -B experiments/E279-four-two-falling-clip-steering/steer.py pinned
python3 -B experiments/E279-four-two-falling-clip-steering/steer.py verify steer-nnl
python3 -B experiments/E279-four-two-falling-clip-steering/steer.py report \
  | diff -u experiments/E279-four-two-falling-clip-steering/evidence.json -
```

The pinned reference input and traces are local under `local/experiments/E236/`
and `local/experiments/E237/`. The driver stores generated movies and both
replay observations under `local/experiments/E279/`.
