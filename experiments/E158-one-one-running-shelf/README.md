# E158 · Jump onto the 1-1 bonus shelf at running speed

R000 starts the bonus room on 655 at X24/Y48 with zero
horizontal speed. It lands on the bottom at 689, takes a
walking-speed jump to the coin shelf and lands at X61.375
on 707 with raw speed 24. It enters the sideways exit on
766 and resumes surface control on 1048. The experiment
targets an actual pipe entry by 765 and then the measurable
playable 1-2 gate on 2465. The full-run benchmark is 17,868
displayed frames and an improvement requires original-start
replay in pinned FCEUX 2.8.0.

In verified PRG0, `X_Physics` checks B and the running
timer on the ground. Airborne cached speed below 25 skips
that check. Cached speed at least 25 selects the high
jump and maintains the running cap in flight. The early
E103 group tested a walking jump on 690–692 and the later
running group started on 696–702. A running jump can reach
a descending sample at Y128 on its fourteenth update if
A is held for seven. That can land a 692–695 launch on
705–708 if Mario gets over the wall without losing speed.

## Fixed first jump screen

Branch after 655 in the exact original-start R000 movie.
Press Left for 0–6 updates, then Right through the first
floor landing on 689. Run on the bottom starting 690 and
try one of five patterns before the jump. Use Right+B
throughout, use Left+Right+B on the first or last update,
alternate Left+Right+B with Right+B, or press Left on the
last update. Start Right+B+A on 692–695 and hold A for
6, 7, 8, 9, 10 or 12 updates, then hold Right+B through 724.
The 798 unique changed histories allow at most 55,855
updates including the automatic control and restoration
comparison. Preserve all original commands and controller
2 inputs. Observe the bottom launch, shelf-side contacts
and actual Y128 support, plus raw speed and facing after
landing. Define a continuation only from measured states.

```sh
python3 experiments/E158-one-one-running-shelf/scout.py --check
python3 experiments/E158-one-one-running-shelf/scout.py
```

Candidate dumps and traces stay in ignored
`local/experiments/E158/`.

## First scout and pinned checks

The 798 changed episodes completed. There were 361
first-shelf hits and 90 later shelf samples at raw speed
at least 25. The most favorable first-shelf states for a
running finish are X58.0625/Y128 on 708 and X60.5625/Y128
on 709. Granting either an instant running cap of 2.5 pixels
per update still reaches only X170.5625 on 753. The ordinary
descending exit arc needs Mario at X173 on 753 to put his
left foot past the shelf and reach floor height by 765.

Six trials share a first launch from cached speed 25 on
694. The preceding contact has already cleared raw speed
to zero, and the high jump itself reaches Y171 but loses
another pixel horizontally against the shelf. The selected
scout checks independently replay one such high jump and
the X60.5625 low jump from power-on, over 689–724. Compare
every observed RAM byte on shared frames in that range.

## Alternate final jump replay

The stock first shelf landing retains the fastest approach
to the last ledge. In the ordinary walking-jump profiles
from the bottom on 690, a nine-frame hold needs to keep X
below 51 through 701, while a ten-frame hold needs to stay
below 51 through 700. At raw cap 24, the upper bounds for
landing are X58.4375 on 706 and X61.4375 on 707. Even
granting acceleration of two raw units on every update
from either landing and an eventual cap of 40 gives
X172.4375 and X172.9375 on 753. The stronger bound is
1/16 pixel short of the ordinary clearance threshold.

A shorter middle hop could put Mario back on the shelf two
updates earlier without changing X. Check whether that
leaves a useful different state at the pipe. Keep exact R000
except for row 711 Right, row 731 Right+B, rows 732–733 A
alone, and row 734 neutral. This reduces the middle hop to
one A update and expands the final hop to two. A measured
shelf landing on 730 would enable the earlier takeoff. The
prediction is X173/Y130 on 754 and simultaneous floor
landing and pipe entry on 766. Replay the one variant from
power-on twice in pinned FCEUX, once with a detailed trace
on 706–770 and once to compare playable 1-2, displayed axe
and the ending. No record claim follows from a local tie.

## Verified outcome

FCEUX matches all 33 shared full-RAM snapshots in each
of the [high jump](candidates/wall-high-jump.fm2) and
[low shelf](candidates/low-shelf.fm2) replays. On 693 the
high jump history is X51.0625/Y176 with raw speed zero
and cached speed 25. The following jump starts at Y171
and the shelf pushes Mario west to X50.0625 again.
The low route lands on 709 at X60.5625/Y128, with raw
speed 24 and facing 3.

The [opening motion envelope](opening_motion.py) reuses
the E127 movement recurrence and grants horizontal motion
without any terrain through the first floor and setup.
From the ordinary 689 landing, the first possible raw
speed +25 before launch is on 693. The minimum X at that
speed for the 693–695 preparation states is 52.0, 50.625,
or 49.0625, respectively. Even braking at two raw units
per update covers 8.4375 pixels during the nine updates
before the earliest safe height, too much to avoid the
shelf side. A clean launch on 697 or later reaches at
most X170.9375 on 753 even with full speed after
clearance. This envelope covers collision-free launch
preparation. The observed cached-speed launch after a
side correction is a separate interaction.

For a direct jump from the west wall, the first possible
support is on 673. On the earlier 670 sample the leftmost
unimpeded approach is X14.625, too far right for the foot.
The verified E110 contact on 673 has X13.9375 and raw
speed zero after correction. Granting a gain of two raw
units per update up to 24, the earliest possible shelf
touch is 704 at X52.1875. Granting the same acceleration
up to 40 from there gives X171.1875 on 753. The bound
covers the direct jump and a single shelf landing.

The [shorter middle hop](candidates/short-middle-hop.fm2)
lands on the shelf at 730 and clears the lip at
X173/Y130 on 754. It enters the side pipe on 766,
returns control on 1048 and reaches playable 1-2 on 2486.
The full replay ties the displayed axe at **17,868** and
the late ending at **18,757**. The captured display first
shows the axe removed on 17,868. Two initial FCEUX
launches produced no observations before timing out.
The two serial reruns completed. The [compact evidence](evidence.json)
records the successful replays and bounds.

The tested first-shelf launches and the changed middle/final
jump yielded no frame rule. A new route would need a way
around the early shelf-side stop or an exit that avoids
the ordinary clearance and fall sequence.

```sh
python3 experiments/E158-one-one-running-shelf/catalog.py
```
