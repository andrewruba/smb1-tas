# E080 · Change the last staircase descent into the 1-1 flag base

## Hypothesis and objective

Parent record R000 reaches playable 1-2 at 2486 and finishes at 17,868 displayed
frames. [HappyLee reported a one-frame miss in 1-1](https://tasvideos.org/Forum/Topics/19992?CurrentPage=4&Highlight=467171#467456).
Locally, [E047](../E047-flag-moving-direction/README.md) verified a 1.125-pixel
castle-walk gain with moving direction 1 at the low flag grab. That candidate
still misses the preceding castle collision by 0.25 pixel and writes the six-tick
timer on 1817. The [earlier conditional write is 1816](../E054-route-prerequisite-audit/ending-clock/README.md),
with playable 1-2 at 2465 if the later transition follows its measured path.

E047's extra 5/16 pixel at the flag approach causes a right-foot landing on
the base on 1281 at Y160. It leaves the ordinary flag-lowering delay. E047's
source model exhausts horizontal masks for its original Y sequence, and its
one-frame modified jump with a fixed contact tail misses horizontal alignment.
This test changes the preceding stair leap and permits a different starting
height and descent phase before the first base contact. It includes running
off the last support without a second leap. A landing with the proper Y nibble
can support a fresh A press. A deeper sample can instead enter the horizontal
correction path, which uses the stored direction and the speed sign. A later
reset permits a different approach to the narrow shaft. These are game-code
possibilities whose controller reachability is the purpose of the test.

See `DoFootCheck`, `LandPlyr`, `DoPlayerSideCheck`, `HandleClimbing`,
`PutPlayerOnVine`, and `ImpedePlayerMove` in the pinned `prg.asm`. The thin
shaft checks the player X nibble 6–9 and then preserves X fraction and moving
direction while snapping integer X. The ordinary follow-up screen must check
castle clock, timer write, intended 1-2 readiness and actual downstream play.

## Fixed scouting batches

The [generator](scout.py) checks three complete exact movies before use. The
`stock` parent is R000, `phase` is E047's six-input force setup with moving
direction preserved at the grab, and `lead` is E047's earlier 5/16-pixel
advance with its ordinary-flag-delay witness. The branch is after 1212, where
the stock player is X2983.4375/Y64, grounded and moving right at raw speed 40.
The force-only parent shares that state. The earlier parent has its measured
fractional X lead. Use pinned native nesl and the unmodified Japan/USA PRG0 ROM.

For each parent, change only A on 1213–1275. Use an initial A hold from row
1213 of 0, 1, 2, 3, 4, 6 or 8 updates. Independently use no further A press,
or a one-, two-, three- or five-update hold beginning 1226–1244. Takeoff
attempts can fall on airborne frames. Every other controller bit, both ports
and all original movie data outside this range are inherited. The parent's
contact inputs are unchanged through 1292. There are 539 explicit entries,
including one exact parent repeat, per base movie, 1,617 total entries, and
three automatic direct/restored baseline comparisons. The total budget is
133,476 native updates. Retain full snapshots on 1276–1292 and the observed
support, contact, flag grab and engine-5 milestones.

Generate with `python3 experiments/E080-one-one-stair-descent/scout.py PARENT`
for each `PARENT` in `stock`, `phase`, `lead`. Use the unchanged V2 input harness:

```sh
python3 scripts/try_inputs_v2.py --config local/experiments/E080/generated/stair-PARENT.json \
  --movie MATCHING_PINNED_PARENT.fm2 --out local/experiments/E080/stair-PARENT-001
```

The initial horizon scores contact only. A changed competitive contact will
be evaluated in a fixed follow-up through 1-2 and independently replayed from
the original start if it improves actual section timing. Full trial dumps and
unselected movies remain in `local/experiments/E080/`.

## Stair-descent observations

The three scouting batches completed 1,614 changed policies and three exact
parent repeats, with three baseline restoration checks and 133,476 native
updates. Five changed histories reach engine 5 at 1288. They all preserve
moving direction 2 and reach the pole with at most 1/16-pixel X fraction.
E047's retained partial gain uses moving direction 1 and fraction 7/16.

Two changed phase-parent histories reach Y176 ground on 1284, a frame
earlier than R000. They reach X3157.3125 with zero raw X speed, force 56,
moving direction 2 and right collision mask 254. The inherited Right
update on 1285 causes another leftward ejection. This gives a measured
start for a separate input search that can change the timing of the fresh
jump and its horizontal input. The [native scout evidence](scout-evidence.json)
records the exact candidates, observed masks and counts.

## Bounded contact continuations

The inherited tail misses the turn or fresh A timing for these descent poses.
The separate contact search begins after 1278, before the first base collision.
It uses 27 exact original-start scout histories. For each parent, select its
control, three specific measured approaches (including the early floor or
no-final-leap setup), and the furthest-right qualifying live state in each
populated Y band from 145 through 176. Break position ties by raw rightward
speed and trial ID. The Y-band selection requires X at least 3146 and raw
rightward speed at least 24. Exact branch RAM duplicates within each parent
are grouped before selection. The [frozen plan](contact-plan.json) lists every
seed and pins the full branch RAM, movie bytes and verified source.

Use controller-only branching over frames 1279–1293. Each seed has its own
maximum width 192, and each retained path tries all 16 combinations of
Left, Right, B, and A, including opposite directions. The ranking rewards
proximity to integer X3158–3161, floor support and rising Y162–167. Keep
diversity across X, Y, movement state, direction and velocity using the
fixed phase quotas in [the worker](contact.lua). This is a finite heuristic.
A changing route can be pruned even if its later inputs would improve.

An active child's full savestate supplies its continuations. The worker
uses full RAM equality only as a within-layer search heuristic and protects
the unchanged seed when it is still live. It validates the exact scout
branch and repeats each complete 1078–1293 suffix using the original common
state. It logs every generated direct engine-5 grab before pruning and counts
the ordinary engine-4 grabs separately. The cap is 1,244,160 expansions plus
12,741 common-prefix and fixed validation updates. No writes to game RAM
or registers are used. A changed viable grab earns a bounded timing replay
through 1-2 under its own definition.

```sh
python3 experiments/E080-one-one-stair-descent/contact.py --check
python3 experiments/E080-one-one-stair-descent/contact.py \
  --out local/experiments/E080/contact-001
```

The contact beam completed 907,344 expansions and all 27 independent seed
repeats. All 708 direct engine-5 edges grab at Y164. The earliest grabs
stay at 1288. The four moving-direction-1 edges all reach it on 1288 with
7/16-pixel X fraction, matching E047's best geometry. The 432 later edges
use moving direction 2 and have clock 369 rather than 370. The later grab
and the smaller timer could partly offset each other, depending on the
observed castle walk and interval. Score the actual transitions.

## Fixed timer and section replays

[The timing generator](replay_grabs.py) groups the 708 logged edges by
grab frame and their observed movement, camera, collision and clock bytes.
It retains the first input history for every resulting class, 87 fixed
replays including one R000-equivalent movie. The selected seed provides
the exact history through 1278 and the beam provides inputs until the grab.
The automatic baseline and restoration run compare the original R000 path.
Use V2 through 2520, with at most 129,504 advances, and measure direct grab,
castle, six-tick timer write and the intended next playable section.

```sh
python3 experiments/E080-one-one-stair-descent/replay_grabs.py
python3 scripts/try_inputs_v2.py --config local/experiments/E080/generated/grab-timing.json \
  --out local/experiments/E080/grab-timing-001
```

The generated config SHA-256 is
`79d76fcadb559e9c5af307e7e6b8d4d026dc8beb6b163d7b7ae34a57d0586b4b`.
Selection provenance SHA-256 is
`f0ef58dd03b7187d0ff0d747dcb5adb526eb3be8883cfdcb7f999800376792b8`.

## Timing outcome

All 88 logical episodes and the restoration control completed. All 87
exported representative inputs reproduce their selected flag-grab RAM.
The earliest castle task 2 remains 1414 and the earliest six-tick timer
write remains 1817, one update past the conditional gate. Every history
reaches correct playable 1-2 on 2486. The best later-grab class starts
engine 5 on 1289 with clock 369, starts castle task 2 at 1416 and writes
the timer on 1818. The shorter game-clock conversion recovers one of the
two updates lost before the castle task.

Pinned FCEUX independently replays that later-grab history from power-on.
It uses the same first interval decrement at 1838 as R000 and reaches 1-2
on 2486. All 8,192 RAM bytes across the four selected native milestones
match the original-start FCEUX trace. See the [contact evidence](contact-evidence.json),
[timing evidence](timing-evidence.json), and [FCEUX evidence](fceux-evidence.json).

The earlier floor support remains a measured local route result. This
descent and recovery family does not advance the calibrated section.
