# E376 · Bound renewed jumps from the shallow 4-2 stair foothold

The current verified World 8 pipe on 7711 starts playable 8-1 on
7933. The earlier boundary needs an actual World 8 pipe by 7710
and playable 8-1 on 7912. An entrance through the left staircase
would save the eastward trip over the roof if Mario could reach the
chamber and meet the warp activation conditions.

## Starting state and scope

Use [E252's retained foothold](../E252-four-two-shallow-stair-rebound/candidates/descent-top.fm2)
at frame 7560, X759.375/Y48, and verify it and its approach against
the pinned offline FCEUX replay. E252's adaptive search tested the
slightly farther west grounded parent at beam width 256. E347
stopped each dry Y64 stair launch at its first deep support.
This experiment allows repeated fresh ordinary jumps from Y48
with any sequence of grounded waits and same-height relands.

The known small-player feet sample X+3 and X+12 at Y+32. Y32
support returns to the roof and ends this staircase route. At Y48,
the right-side probe reaches the roof from X755 and the inner left
probe first reaches it from X766. Between those probes the right
contact stops nonnegative raw speed and pushes one pixel west.
The deep descending foot branch can instead push a pixel east
with left-moving raw speed and skips the ordinary side checks.
Use E025's loaded terrain and the verified PRG0 order in
`PlayerBGCollision`, `DoFootCheck` and `ImpedePlayerMove`.

## Bounded comparison

Run a monotone envelope from the pinned X maximum. Each closure
pass grants every supported launch position up to that X, even
if a wait or walk could not reach it. Grant every dry jump class,
release after any one through 32 A updates, every signed raw
speed in stock movement bounds, and arbitrary friction carry
within the two-unit change. Also grant a walking speed drop and
a low-speed skid. A launch from the right-side contact zone has
nonpositive incoming speed. Observe the actual head, foot and
side order at each fixed-point X. A deep foot takes the moving
direction from signed raw speed and may use either remembered
direction at zero. Keep only ordinary in-band arcs through a
same-height reland. A solid head impact, landing on Y32 or below
Y48, or exit west of X704 ends this route family.

Check for a pre-correction X766 inner side sample at Y48 or
deeper. Otherwise stop at a stationary X envelope or after 16
closure passes, with at most 96 profiles per pass, 64 updates per
arc and signed raw speeds from -40 to 40. The analysis grants
unlimited waits as a conservative superset of the 150 updates
to the gate. Ordinary grounded movement can cross the X755
right-side threshold by under one maximum step then loses one
pixel. That leaves it west of the measured X759.375, so it
cannot expand the envelope by itself.

If the envelope admits an inner sample, use the ordinary offline
E099 input worker from the measured E252 movie, at width 256
and at most 120 updates of A, B and both direction controls
(491,520 expansions). Pursue at most two distinct live chamber
states in pinned FCEUX, then check warp activation, World 8 pipe
and playable 8-1. An earlier split requires a calibrated axe
measurement from power-on before a record claim. Any exported
movie keeps commands and controller 2 unchanged, including
simultaneous directions. Store raw observations under
`local/experiments/E376/`.

## Complete the westward tails

The 64-update pass reached the cap in 11 of 96 profiles. All
remaining airborne poses were at Y77–94 and west of X727.1875
with downward speed four. The best observed Y48 reland tied
the pinned launch at X759.375. Continue only those incomplete
profiles from update 65 to the first support, Y207, or update
100, whichever comes first. No new launch positions or input
relaxations are introduced. A tail that reaches the model's
first inner side sample still qualifies for the native check.

## Result

The verified terrain and movement model reproduce all eight
updates in E252's pinned foothold trace. The complete envelope
covers 96 profiles in 5,012 profile updates and represents
2,389,404,424 relaxed horizontal transition alternatives.
All eleven westward tails end within the amended bound.

The farthest repeat descent reaches X759.4375/Y45. The farthest
renewed Y48 support is X759.375, equal to the pinned start. The
launch envelope is therefore stationary after one pass, with
no X766 inner side sample. Waiting and repeated same-height
ordinary jumps from this foothold stay west of the chamber
gate under the stated bounds. No native search or timing
trial qualified. The model ends an arc at a solid head hit,
another landing height, the west exit, or Y207. Routes changing
support height fall outside this closure.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E376-four-two-shallow-reland-envelope/relands.py \
  | diff -u experiments/E376-four-two-shallow-reland-envelope/evidence.json -
```
