# E136 · Carry the faster 4-2 floor through both upstream pipes

R000 finishes in 17,868 displayed frames. E122 enters the
correct source pipe on 7161 and the World 8 pipe on 7711.
Test a different obstacle sequence that could supply enough
X and camera separation for a correct source latch by 7160.
An earlier latch still needs actual 8-1 timing and an
original-start finish and ending check.

## First pipe at running speed

Start from E130's verified [fast far-floor movie](../E130-four-two-shelf-descent/candidates/fast-far-floor.fm2)
at frame 7038, X1103.0625/Y176, raw speed 40, force 124,
facing right, camera 991. The route has 112 integer camera
pixels of separation and about 51 pixels of forward margin
under an immediate-cap projection on 7044. Earlier work
spent that lead entering the X1152 pipe body, then had
too little position left after the Piranha recovery.

Take the first pipe above the Piranha with no intended
horizontal stop. A clean landing at or beyond X1152 at
Y128 could support an earlier jump toward the second pipe.
X+13 can reach the near side at integer X1139, and side
height must be Y135 or higher on screen to clear it. Small
Mario's feet use X+3/+12 and Y+32 on a descending sample.
The Piranha phase and valid ground contact require replay.

From 7038, hold Right+B except for a fresh A on 7039–7047,
held 8, 11, 14, 16, 18, 20, 22, 24, 26 or 30 updates.
Where possible, also compare one Left+B on the update
before A. Preserve all movie commands and controller 2.
The 170 changed trials and restored comparison use at
most 14,778 advances through 7083. Record support on the
near pipe, speed and survival beyond its right side.

A fast live foothold earns a separate second jump toward
the X1248 tall pipe. The target after that crossing is a
lower collision on the east brick strip at X1280–1311.
It has solid tiles at Y144 and open air below. As with the
earlier X864 strip, a controlled leftward foot contact on
descent can move Mario east and hold the camera. Building
separation here must leave enough time and X for the
source pipe. No such effect is inferred from a first-pipe
landing. Keep bulk observations in ignored
`local/experiments/E136/`.

```sh
python3 experiments/E136-four-two-fast-pipe-crossing/near.py --check
python3 experiments/E136-four-two-fast-pipe-crossing/near.py
```

## Run from near-pipe support to the tall pipe

The first batch completes 170 changed histories and its
restoration check. Sixty-six cross the first pipe at raw
40 on 7071. Four give genuine Y128 ground on 7069.
Use the two earliest full-speed 7069 poses from
`j7040-a16-pre0` and `j7042-a14-pre1`, at X1180.5625
and X1180.5 respectively. The first faces right and the
second faces left. A must start on 7070 because the next
ordinary rightward step leaves the near-pipe support.

Use a fresh running jump on 7070 and 1–32 updates of A.
Use Right+B throughout, with the alternative of dropping
Right and preserving B and A for the first four or twelve
updates. Each seed has 96 changed histories and an
unchanged/restored comparison. The total ceiling is
26,486 advances through 7132. Check the first tall-pipe
landings, raw speed, direction, next brick height and
the ability to carry adequate position past X1280.

```sh
python3 experiments/E136-four-two-fast-pipe-crossing/tall.py right
python3 experiments/E136-four-two-fast-pipe-crossing/tall.py left
```

## Target the far brick strip

Both tall-pipe batches complete. Each gives fifteen
running crossings of X1310 on 7121, about twenty updates
ahead of the verified E122 approach there. The right-facing
`hold28-coast00` state grounds on the tall pipe on 7107 at
X1275.5625/Y64, raw 40. The left-facing `hold31-coast00`
state remains airborne on 7108 and can steer toward a
downward foot sample in the brick strip.

Use those two original-start exports. On the airborne
seed, start Left+B on 7109–7118, with Right+B or B alone
until then. Resume Right+B on 7124–7129. In half the
histories replace the preceding Left+B with B alone.
This is 240 changed histories. On the tall-pipe support
seed, leave on 7108 with Right, Right+B, Left+Right+B,
or Left+B. Coast for 0–6 updates with B, then use Left+B
until Right+B resumes on 7124–7133. This is at most
280 changed histories before duplicate and parent removal.

Record actual foot and side contacts on 7121–7138 and
the usable source approach through 7152. The useful
ordinary approach has camera separation at least 132
and X at least 1336.625 on 7152. Keep a verified offset
or surviving lead for a separate source-entry test. The
two batch ceilings are 17,756 and 19,797 emulator
advances respectively, including their direct and
restoration comparisons.

## Verified result

The late-contact batches complete 228 airborne and 280
tall-pipe departure trials. Twelve first-grid schedules
deduplicate. The best live 47/0 approach is
X1330.25/Y152 at raw 24 with 112 pixels of separation
on 7152. The camera is already 1218. No tested contact
adds the required separation to a usable approach.

Pinned FCEUX verifies the [full-speed crossing](candidates/full-speed-crossing.fm2)
from power-on. It is grounded on the near pipe at
X1180.5/Y128 on 7069 and clears the east brick edge at
X1310.5/Y112 on 7121 with raw 40. The latter is 21
updates before the verified wider E122 approach reaches
integer X1310. It still carries separation 112, and
its later inherited suffix loads the other pipe
destination. All 43 overlapping full-RAM samples
match native playback. The crossing remains a useful
fast starting pose for a different source-lip contact.

All five runs total 870 changed histories and five
restoration checks. No earlier source-pipe entry,
8-1 timing or displayed finish was established.
See the [compact evidence](evidence.json).

```sh
python3 experiments/E136-four-two-fast-pipe-crossing/brick.py air
python3 experiments/E136-four-two-fast-pipe-crossing/brick.py roof
cp experiments/E136-four-two-fast-pipe-crossing/candidates/full-speed-crossing.fm2 local/experiments/E136/fast.fm2
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 experiments/E105-eight-four-nearer-fish/verify.py --movie local/experiments/E136/fast.fm2 --out local/experiments/E136/fceux-fast-001 --start 7038 --end 7132
python3 experiments/E136-four-two-fast-pipe-crossing/catalog.py
```
