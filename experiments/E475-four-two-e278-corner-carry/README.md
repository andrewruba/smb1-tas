# E475 · Improve the actual E278 corner fall before frame 7658

R000 is the full-run comparator. The correct World 8 entry is
7711 and playable 8-1 is 7933. E471's conditional return requires
a frame-7658 first support at X938 or farther west at raw −24
and facing 3 for its best restart phases. E471 independently
pins E278's actual X941.3125 support on that date. E343 and
E345 screen older ordinary routes against the 7710 mouth gate.
This comparison also asks whether the same physical E278
prefix permits a smaller measured gain at first support.

Begin after 7620 from original-start E278 b7602-3-d7630-1.
Mario is X941.75/Y32, raw 40, force 140, facing right and moving
right, with the ordinary stock gravity and camera lock X770.
The movie brakes at the cap, sets facing 3 with both horizontal
directions on 7624, then leaves the roof at X957.0/raw 14 on
7630. It holds Left throughout the fall. Small differences in
the last ten ground steps may lower the launch X or residual
eastward velocity while keeping 7630 and the same facing. Test
whether a different direction near the descending roof corner
can retain a smaller first-support X.

## Bounds

1. Authenticate the pinned E471 comparison, the E278 native
   archive and exact starting FM2, the stock source and E145
   loaded terrain. Check all 38 inherited movement updates
   from 7620 to first support against the ground and fall
   models. Run every effective grounded direction/B class
   with A unchanged through 7630, keeping exact position,
   horizontal force and motion. Require no first roof release
   before 7630, facing 3 at release, and the ordinary fixed
   fall. Prune only when ordinary cap cannot reach the actual
   foot edge by 7630.
2. Continue with all four stock airborne horizontal effects
   through first Y128 pipe height on 7658. Use actual ordered
   feet and sides, prior collision bits and dry gravity for
   the physical E278 vertical state. Exclude new roof relands
   and the independently bounded east wall. Prefer less X
   at raw −24 and facing 3. Preserve exact motion and path
   for a winning pose. Use a favorable airborne recovery
   bound with up to two raw units of acceleration and extra
   westward position for potential small corrections. Keep
   paths through X941.3125 to verify the control and measure
   any sixteenth-pixel gain. Allow up to eight million exact
   moves and 200,000 states per layer, indicating cutoffs.
3. Replay one useful modeled lead and its same-prefix control
   in pinned FCEUX from power-on through first support.
   Preserve both controller ports, simultaneous directions
   and every FM2 command outside the intended changes. A
   qualifying earlier support receives E471's tested return
   to actual World 8 Down by 7710, playable 8-1 by 7912
   and the calibrated axe. Keep bulk output under ignored
   `local/experiments/E475/`.

## Results

The native control agrees with all six overlapping E471
original-start FCEUX samples through the right-pipe landing.
The ordinary movement calculation reproduces all 38 native
updates from 7620 through 7658.

The exact comparison completes **2,515,274 moves** and retains
5,102 possible frame-7630 departures after the position cutoff.
The widest layer has 84,981 states. Only one full movement and
vertical state survives on each frame from 7648 through 7653,
and each is the inherited E278 pose. The surviving trajectories
then have the same capped movement and six distinct forces at
the first Y128 support, all at **X941.3125/raw −24/facing 3 on
7658**. That is 3.3125 pixels east of E471's best conditional
cutoff. The six different forces correspond to the capped
coasts already carried forward in E471.

This closes the exact same-date continuation from the specified
E278 state with its ordinary fall. No new first-support position
qualified for a replay. Roof relands and changes to the already
measured starting prefix remain outside this experiment.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
set -o pipefail
python3 -B experiments/E475-four-two-e278-corner-carry/corner_carry.py \
  | diff -u experiments/E475-four-two-e278-corner-carry/evidence.json -
```
