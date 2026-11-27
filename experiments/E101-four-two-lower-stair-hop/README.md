# E101 — Reach the 4-2 staircase from the earlier lower step

E017's retimed movie enters the World 8 pipe on 7714 and starts playable
8-1 on 7933. Entry by 7710 may reach playable 8-1 on 7912 under the same
loading phase. Verify both the actual section and the calibrated finish
from power-on for a timing candidate.

E072 did its first jump on 7527 or later. Its observed lower approach
hit the stair side and lost horizontal speed. The upper roof route still
has to travel to its right edge, drop, and return to the left warp pipe.
This test instead jumps from the late chamber entrance on 7526. The
movement calculation predicts a Y64 foot landing at X737.0625 with raw
speed 40 on 7540. This reaches the lower stair before the right side
probe X+13 meets the next column beginning at X752.

The verified block buffer has the next stair across X752–767 and the
left roof wall across X768–783. An earlier lower support may let a
fresh A preserve the running jump profile, with time to prepare a
left-facing contact before the side wall. `ImpedePlayerMove` can zero
actual X speed while retaining cached speed for a following fresh A.
This is a separate test from the later roof drop in E094. The chamber
gate requires live X784 or farther east at Y64 or deeper, then camera
X770 and warp control 6. Only the correct World 8 pipe counts.

## Lower-step scout

Use the pinned [E017 movie](../E017-acceleration-physics/camera/candidates/coast-nine-frame-retimed.fm2)
through 7525. It is grounded at X699.5625/Y96 and raw speed 40. Try
first A on 7526–7529 with holds of one to twelve updates. During A use
Right+B, Right, or neither horizontal input. Hold Right+B on the
remaining updates through 7549. The 144 histories include the exact
three-update running jump prediction. Observe the actual first Y64
support, cached and actual horizontal speed, and where the side timer
refreshes. Use the original PRG0 game, controller 1 edits, original
power-on, and read-only replay observations. Preserve controller 2 and
movie commands. Keep unselected outputs in ignored `local/experiments/E101/`.

```sh
python3 experiments/E101-four-two-lower-stair-hop/scout.py
```

## Results

The 144-history scout finds 36 Y64 contacts, 15 at raw speed 40 in
the scored stair band. It reproduces X737.0625/Y64 at raw 40 on 7540
with a three-update A hold. A shorter launch on 7526 is already grounded
at X724.5625/Y64 on 7535 in the power-on FCEUX trace. Use that
[lower-step movie](candidates/lower-step.fm2)
to test a second fresh jump before the first side collision.

### Early jump and cached jump

For the early family, branch after 7535. Jump on 7536–7541, with A
held for one to six or eight updates, using running right, A alone,
or Left+B with A. Also test an optional three- or six-update Left+B
brake beginning 7546, 7550, or 7554. Preserve scheduled A during each
brake. Run the 882 histories through 7586.

For the cached family, branch from E017 after 7525 with the first A
held 7526–7528. Omit Right, preserving B and any A, on the last 0, 9,
12, 13 or 14 of the rows through 7540 to change fractional force along
the running line. Press Left+B on 7541 to make the first side contact
while facing left. Jump on 7542 with holds of two, four, five, six or
eight updates. Hold A+B for the first one or three updates of that hold,
then Right+B+A. Try an uninterrupted Right+B tail and the bounded brake
options in `hop.py`. When a brake is used, release the horizontal
direction for two updates before resuming Right+B.

The cached sequence with 14 omissions, A held six, three initial A+B
updates and Left+B on 7564 is the strongest modeled shallow contact.
It predicts two inward corrections through X758.125/Y46 on 7565.
That would be useful evidence about the wall even without reaching the
X766 inner side probe. Read-only source analysis puts a simple new
uninterrupted jump from the western Y48 foothold short of X766. Actual
inner support and the live chamber are scored separately in both
batches. Observe through 7586 before defining a pipe continuation.

```sh
python3 experiments/E101-four-two-lower-stair-hop/hop.py early
python3 experiments/E101-four-two-lower-stair-hop/hop.py cached
```

[Selected measurements](results.csv).

The early and cached batches complete 882 and 495 histories. Their
highest-step landings number 132 and 275 respectively. The early
family grounds at X755.125/Y48 on 7552. The cached sequence matches
the model through the second inward correction, reaching X758.125/Y46
on 7565 and then X757.125/Y48 on 7566. Neither batch reaches the inner
support or the chamber-side gate.

### Consecutive controller changes near the roof side

Branch after 7535 of the lower-step movie and after 7562 of the
[cached-contact movie](candidates/cached-contact.fm2), at X755.75/Y34
and raw speed 24 just before the foot sample. Reuse E099's full-state
search while scoring the active 4-2 chamber, heights around the stairs,
and inward motion. Try all horizontal combinations with A and B at
each update through 7586. Keep at most 144 states, protect the inherited
path, and verify the original path after restoration. Paths that have
already landed on top of the roof are deprioritized by excluding them
from the changed pool. The chamber needs live X784–838 and Y64–176.
Keep the best Y48 support and deepest low position on each update.
The two ceilings are 117,504 and 55,296 expansions.

```sh
python3 experiments/E101-four-two-lower-stair-hop/adaptive.py early --attempt 2
python3 experiments/E101-four-two-lower-stair-hop/adaptive.py cached --attempt 2
```

The first attempts stopped before emulation because the job serializer
does not accept a Boolean. The retry uses the same finite definition
with an integer mode flag.
