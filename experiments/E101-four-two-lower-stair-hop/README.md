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

Pending. [Selected measurements](results.csv).
