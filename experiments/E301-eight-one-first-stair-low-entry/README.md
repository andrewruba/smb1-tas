# E301 · Enter the first broken 8-1 step from below

R000 reaches playable 8-2 on 10979. Its 8-1 flag grab on 10344
already skips the slide, but the castle walk delays task 2 until
10470 and the ending timer until 10703. The timer must be written
by 10685 to catch the previous 21-frame boundary and reach
playable 8-2 on 10958, assuming the observed ending and loading
phase hold. The distinct route here omits the jump from the
second pipe and approaches the first broken stair from its west
gap. A retained low foothold could lead to a rising Y165–167
flag grab at X6006–6007 and next-update castle task 2. Score the
actual playable 8-2 split and, if earlier, the calibrated displayed
axe from power-on against R000's 17,868 frames.
[E017 ending audit](../E017-acceleration-physics/eight-one-ending-audit.md) ·
[E062 terrain audit](../E062-low-entry-prerequisites/terrain/README.md) ·
[E054 timing](../E054-route-prerequisite-audit/ending-clock/README.md)

## Starting pose and collision checks

Start after update 10218 in `movies/reference/happylee-smb-warps-1715M.fm2`
(SHA-256 `66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`).
The saved E017 and E025 traces put Small Mario at X5708.375/Y144 on
the second pipe, raw and cached speed 39, horizontal force 88,
vertical position fraction 168, and facing and moving right. The
original presses A on 10219 and lands on top of the first step.
Use the [pinned FCEUX 2.8.0, NTSC, original PPU and shown ROM](../../docs/SETUP.md).
The verified Japan/USA PRG0 ROM SHA-256 is
`f61548fdf1670cffefcc4f0b7bdcdd9eaba0c226e3b74f8666071496988248de`.

The last left-foot support on the west floor disappears at X5741.
The gap is X5744–5759. For the first column at X5760, the right side
first overlaps at X5747, the right foot at X5748, and the head at
X5752. Descending with a foot inside on Y181–191 invokes the invalid
foot response. An eastward response subtracts one pixel and clears
raw speed. A response with stored westward movement and nonpositive
speed can instead add one pixel. Require Y192 ground, retained foot
overlap on the next update, and X5752 head overlap for the proposed
short jump under the column. Record them separately.

## Bounded comparison

Translate the existing [E127 movement model](../E127-one-one-flag-contact-model/screen.py)
to E025's loaded 8-1 terrain, preserving signed raw speed, facing,
cached speed and fractions. First reproduce the original A arc on
10219–10240 against E017. Compare the three stock dry fall forces
96, 112 and 144 across all 256 position fractions after a step off
from Y176, downward speed zero and vertical move force zero. The
first Y181–191 opportunity is the fifth falling update or later. To
reach X5748 after the first one-pixel west correction from the last
clear X5746.9375, Mario needs at least +33 raw speed. Even allowing
+2 per update, the four preceding speeds must be at least 25, 27,
29 and 31. Their seven pixels exceed the 5.9375 pixels available
from the X5741 step-off. A terminal descent from the pipe has at
most three updates at Y181–191. Grant the first rightward contact
the maximum 2.5-pixel move from X5746.9375. After its west correction,
Mario is at most X5748.4375 with raw speed zero. Even two full
eastward corrections only reach X5750.4375 before landing. The
landing update can add at most 0.125 pixel before its own side
response, leaving the X5752 head probe at least 1.4375 pixels away.
Check possible retained foot support separately.

The preliminary read-only calculation omitted A and screened one
Left+B pulse starting on 10219–10239 for 1–22 updates, followed by
0–8 updates of neutral or B, then Right+B. Its 8,316 schedules end
by 10314 and give no modeled Y192 foothold. No emulator was used for
that screen. After the definition is committed, compare at most
these three changed original-start controller histories through
10256 in pinned FCEUX, with the archived unchanged movie as control.
All changed histories keep A released inside the window.

| History | Controller 1 after 10218 |
| --- | --- |
| Pipe run-off | Right+B on 10219–10256 |
| Legal-height near miss | Left+B on 10219, neutral on 10220–10227, Right+B on 10228–10256 |
| Deeper first side contact | Right+B on 10219, Left+B on 10220–10236, neutral on 10237–10238, Right+B on 10239–10256 |

The staged branches predict X5746.9375/Y192 on 10240 while still
falling and X5747.375/Y182 on 10239 with raw speed zero, respectively.
Verify these poses and the first contact in original-start playback.
Preserve the entire parent prefix, movie commands and controller 2.
Use the pinned observer with full RAM on 10217–10256. Place bounded
observations and intermediate movies in `local/experiments/E301/` and
retain only selected movies and compact evidence under this experiment.

A real interior foothold warrants a separately defined continuation
through the broken stairs and to the flag. For one late no-firework
case, a clock-195 grab on 10456 and task 2 on 10457 project task 4 on
10685. This depends on the stock clock, music and loading path. An
earlier section requires an actual playable 8-2 frame before 10979.

## Results and conclusion

All three original-start FCEUX replays completed. None finds Y192
ground. The straight pipe run-off is stopped near the first step at
X5746.375/Y176 and drops past the step. The closest legal height is
**X5746.9375/Y192 on 10240**, **1.0625 pixels west** of right-foot
overlap. The deeper first side contact reaches X5747.375/Y182 on
10239. That collision stops horizontal speed while the feet are
still above the lower landing band. Its later X5752.75 on 10256
comes at Y248, below the player background collision window.

Pinned playback matches the committed pose predictions and the
movement model agrees on all 80 compared active updates across the
three changed histories, plus 22 movement updates in the archived
stock arc. The three changed replays share identical full RAM at
10217 and 10218. No new flag continuation qualified. Playable 8-2
and the displayed axe were unmeasured for these changed movies.

[Legal height movie](candidates/legal-height.fm2) ·
[First side contact movie](candidates/first-side.fm2) ·
[Compact evidence](evidence.json) · [Results](results.csv)

```sh
python3 -B experiments/E301-eight-one-first-stair-low-entry/compare.py model
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E301-eight-one-first-stair-low-entry/compare.py replay
python3 -B experiments/E301-eight-one-first-stair-low-entry/compare.py report \
  | diff -u experiments/E301-eight-one-first-stair-low-entry/evidence.json -
```

The replay command expects unused `local/experiments/E301/fceux-*`
output directories. `model` and `report` read existing data only.
