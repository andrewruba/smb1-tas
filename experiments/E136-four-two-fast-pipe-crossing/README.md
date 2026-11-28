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
