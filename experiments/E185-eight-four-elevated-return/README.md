# E185 · Turn back after the elevated water-pipe crossing

R000 enters the water pipe on 16549, reaches playable water on 16719,
and finishes on displayed frame 17868. The timing gates are an actual
correct pipe entry by 16548, playable water by 16718, and an earlier
displayed axe and ending in pinned original-start FCEUX playback.

## Starting evidence

[E066](../E066-pipe-top-turn/README.md) gets onto the outbound water-pipe
top, jumps over the plant, and selects water before landing on the floor
east of the pipe. Its rebuilt route turns left on the loaded floor on
16511, twenty updates before R000's return landing. Its fastest verified
return takes seven extra updates to reach playable water. E066 varied
five initial coasts and three brake times, then held Left+B until the
last return jump. [E142](../E142-eight-four-ground-recovery/README.md)
varied every ground input from the stock and camera recross approaches.
It used different starting histories.

In E066's saved `c4-l16493-j16535-h10-d16546` run, Mario reaches loaded
ground on 16510 at X3457.125 and raw speed 9 to the right. After the skid,
he reaches X3457.0 and raw speed −2 on 16511. The saved trace on 16532 is
X3441.375 and raw speed −21. The generous E139 return projection puts this
state at X3406.4375 on 16548, 1.5 pixels east of X3404.9375 and 1.8125
pixels farther west than E142's best projection. The projection grants a
two-unit raw speed increase per update and a suitable landing and Down.
It is a timing discriminator, with no earlier pipe implied.

Use E066's exact original-start `early-floor-turn.fm2` through 16480.
The first short jump from the lip has already begun on 16474. Varying
the time Mario coasts at running speed may adjust his acceleration
remainder before the brake. A brief B-only interruption during the brake
also changes travel before the loaded landing and the facing and speed
available to start leftward motion. `X_Physics`, `ImposeFriction`,
`GetPlayerAnimSpeed`, and `ScrollHandler` give the relevant order. The
actual water selection and loaded ground come from playback.

## Bounded controller comparison

On 16481–16518 use Right+B until the brake, then Left+B. At the very
start use B alone for 0–8 updates. Start the brake on any update from
16490 through 16497. Either brake without interruption, or after 3, 6,
or 9 braking updates hold B alone for one or two updates and then resume
Left+B. Use no fresh A in this window. The 504 configured controller 1
schedules include one unchanged repeat and preserve original commands
and controller 2. The original movie and restored baseline supply two
automatic checks. The native frame limit is
35,708. Record the earliest loaded Y128 floor for each eligible movie
through 16518, including the player's actual location, motion and camera.

From each earliest measured floor pose, use the checked ordinary ground
arithmetic from E121/E134 to try every Left, Right, B and Down combination
through 16532. Check against all 22 already recorded ground updates from
the E066 reference. The model requires open collision bits, zero side
timer and loaded water at the starting frame. It covers flat ground from
X3422 through X3506. Keep the furthest-west X for the same update and
exact horizontal movement state. Record any earlier crossing of the west
boundary separately. Prune positions that would still be more than eight
pixels east of the mouth under the relaxed 16548 projection. The screen
has a ceiling of 20 million updates and 750,000 retained states per layer.
A ceiling hit leaves the comparison incomplete.

Repeat the strongest twelve distinct predictions using the exact NES
controller histories and ordinary native playback through 16532.
Verify the best measured change from power-on in pinned FCEUX. These
model and playback stages assess the approach and recovery. A pose within
the optimistic deadline, or measured early contact with the pipe's east
edge and an affordable recovery, earns a separately defined jump and Down
test. A proposed saving requires the real water transition and calibrated
finish.

```sh
python3 experiments/E185-eight-four-elevated-return/route.py check
python3 experiments/E185-eight-four-elevated-return/route.py scout
python3 experiments/E185-eight-four-elevated-return/route.py screen
python3 experiments/E185-eight-four-elevated-return/route.py replay
```

Raw output and unselected movies stay under ignored `local/experiments/E185/`.
The definition precedes gameplay.

## Observed ground and return projection

All 504 configured schedules and both automatic checks completed. Of
those schedules, 344 reach qualifying loaded ground. The earliest places
Mario on the floor on 16506, while he is still moving right. The ground
screen evaluates 1,524,272 updates and retains 2,309 terminal movement
states. All twelve selected native replays match the predicted position
and full horizontal movement state on 16532.

The [leading controller history](candidates/elevated-recovery.fm2) uses four
initial coasting updates, begins braking on 16491, and coasts again on
16494–16495. On 16510 Mario is on the loaded floor at X3457.0 with raw
speed 10 to the right. On 16532 the changed floor inputs give
X3441.25 at raw speed −21. The relaxed 16548 return reaches **X3406.3125**,
an eighth of a pixel farther west than the archived elevated route and
**1.375 pixels east of the mouth**. No ground state qualifies for a
jump and Down continuation within this comparison.

Pinned FCEUX 2.8.0 replay from power-on matches all 33 native full-RAM
observations on 16500–16532. This verifies the selected ground approach
and recovery. The 16548 position is a projection from that verified state.
There is no earlier pipe latch, water arrival, or displayed finish.
[Compact evidence](evidence.json)

```sh
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E185-eight-four-elevated-return/candidates/elevated-recovery.fm2 \
  --out local/experiments/E185/fceux-elevated-001 --start 16500 --end 16532
python3 experiments/E185-eight-four-elevated-return/catalog.py \
  | diff -u experiments/E185-eight-four-elevated-return/evidence.json -
```
