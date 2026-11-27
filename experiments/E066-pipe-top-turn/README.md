# E066 — Turn back from the top of the outbound 8-4 pipe

Parent R000 completes in 17,868 displayed frames. It clears the water-return
pipe heading right, drops to the lower floor, loads water destination 2/0 and
returns with a second jump onto that pipe. The return entry occurs on 16,549
and playable water starts on 16,719. This experiment tests a different route:
land on the pipe during the outward pass, then aim to turn in the air and
land back on it without using the lower floor.

## Initial landing screen

The loaded pipe occupies X3392–3423, with top Y112 and supported small Mario
Y80. The two foot probes at X+3 and X+12 allow support somewhere in integer
X3380–3420. Side probes can block lower arrivals and the Piranha Plant occupies
the middle during the relevant phase. A fresh A must follow actual ground
support and a release of A. These checks follow `CheckForJumping`,
`PlayerBGCollision` and `DoFootCheck` in the verified source.
[E039 prior trace and geometry](../E039-turnback-input-beam/README.md)

Start on R000 at the first floor landing after frame 16,449. Its position is
X3323.25/Y128 with horizontal speed40. Hold Right+B until the first jump.
Enumerate all first A starts on 16,450–16,462, A holds of 5–15 updates, and two
horizontal schedules from launch through 16,498. Right+B continues running
or Mario coasts with B alone. Releasing A selects the stronger falling force
once Mario has cleared the short minimum rise. The target is to hit the
pipe top on the downward pass with time and momentum left for a fresh launch.
There are 286 changed histories, one automatic baseline, one restoration
control, and at most 30,561 native updates including the original prefix.
No return repair or added gameplay beyond 16,498 is included in this screen.

Record the first live normal-control Y80 ground support at X3380–3420 and
at the far portion X3408–3420, through frame 16,494. Retain the entire
16,468–16,498 observation window for each history so a transient touch,
Piranha contact and durable support can be distinguished. E039's archived
useful rows include pipe clearance in this window but no grounded Y80
sample. Those logs do not represent every discarded state. This test
explicitly selects the separate pipe-launch route.

A suitable support state can justify a separately frozen outbound jump and
airborne-return test. Turnaround timing must include actual destination
selection, pipe entry and first comparable water control. Only a verified
original-start full replay into the calibrated display endpoint before
17,868 meets the timing goal.

```sh
python3 experiments/E066-pipe-top-turn/generate.py
python3 experiments/E066-pipe-top-turn/generate.py --check
python3 scripts/try_inputs_v3.py --config local/experiments/E066/generated/landing.json --check
python3 scripts/try_inputs_v3.py --config local/experiments/E066/generated/landing.json \
  --out local/experiments/E066/landing-001
```
