# E100 — Use the running jump from the upper 1-2 seam

R000 enters the World 4 pipe on 3766 and starts playable 4-1 on 3981.
The measured E011 loading phase puts the conditional earlier pipe gate
at 3758. Verify the actual next section and calibrated displayed axe
from power-on for any time-saving candidate.

E099 reaches its upper support at Y48 on 3572. Its fresh A on 3573
has cached horizontal speed 1 and bumps the ceiling on 3578. It later
reaches Y32, drops into the warp room and loads the correct mapping on
3718, but misses the earlier World 4 pipe alignment. If the first Y48
support preserves cached running speed, `ProcJumping` can choose a higher
vertical profile for the next A. The game may clear actual X speed
during `ImpedePlayerMove` while retaining that cached byte.

Branch after 3540 of E075's upper-lift run-off at X2600.4375/Y128
and raw speed 40. The archived E075 long jump from 3545 is near Y49
at first wall contact. A three-update airborne brake may let the right
foot sample the wall before the side probe stops the jump. Observe the
new support and cache before defining its fresh-jump continuation.

Hold Right+B through 3580, with A from 3542–3550 for 23–29 updates.
Try the unbraked schedule and each three- or four-update Left+B brake
beginning 3562–3566, preserving any scheduled A. This gives 693 histories
and the ordinary baseline and restore controls. Use the pinned PRG0 ROM,
controller inputs only, and read-only gameplay observations. Preserve the
power-on prefix, movie commands, and controller 2.

```sh
python3 experiments/E100-one-two-running-roof-hop/support.py
```

Raw observations are under ignored `local/experiments/E100/`.

## Results

The first batch completes 693 changes. There are 104 Y48 supports,
all with cached speed at least 28. The proposed 3545 launch and airborne
trim reach X2676.4375/Y48 at 3571 with actual speed 0, cached speed 40,
and force 104. A second seed on the same frame is X2676/Y48 with force
160 and the same cached speed. No fixed running suffix reaches Y32.

Branch from each support after 3571. Press fresh A on 3572 with any
horizontal mask and with or without B. Continue A alone for a total
hold of one to eight updates. Follow with neutral, Right, Left,
Left+Right, or Right+B through 3587. The 320 histories per support
include the proposed Left+Right+A and A-only continuation. Observe the
first brick bump, vertical speed and Y32 landing. No pipe timings are
claimed at this horizon.

```sh
python3 experiments/E100-one-two-running-roof-hop/hop.py --seed forward
python3 experiments/E100-one-two-running-roof-hop/hop.py --seed aligned
```

[Selected measurements](results.csv).

The 640 immediate-jump histories test both supports. The ceiling bump
first occurs on 3575 at Y28, three frames before the corresponding E099
bump. Forward seeds produce 112 grounded Y32 observations, with 96 on
3578. The farthest is X2678.3125, at zero actual X speed and camera
X2563. The aligned seed bumps the ceiling but does not reach that support.

### Accelerate from the earlier Y32 support

Branch from X2678.3125 moving right and X2678.1875 moving left, both
grounded Y32 with raw X speed zero on 3578. The two seeds differ in
horizontal force and movement direction. Retain both original-start
movies. Try the 16 horizontal/A/B masks on each update through 3607
with width 160 and the usual full-state restore checks. Run one priority
for faster rightward progress and one that also favors separation at
most 124 pixels after crossing the safe part of the shaft. The E099
worker ranks paths near Y32 and penalizes a refreshed side timer. Its
adaptive policy is warranted because the next useful A edge depends
on landing. Continue each retained state with Right+B through 3662.
Each seed and ranking has at most 74,240 expansions. Score both camera
position and approach height and verify any worthwhile continuation.

```sh
python3 experiments/E100-one-two-running-roof-hop/release.py --seed east --ranking progress
python3 experiments/E100-one-two-running-roof-hop/release.py --seed east --ranking close-camera
python3 experiments/E100-one-two-running-roof-hop/release.py --seed west --ranking progress
python3 experiments/E100-one-two-running-roof-hop/release.py --seed west --ranking close-camera
```

In the first four runs, the timer cost was applied only after X2686.
The abrupt score drop pruned movement into the seam. Both priorities
returned identical observations per seed. All four remained below X2688
at the adaptive cutoff. The best roof result was X2770.25 at camera X2637
on 3662, behind E099. Repeat both rankings and both seeds with the same
bounds and a timer cost applied consistently across the window. Add
`--attempt 2` to the commands to preserve the first outputs.

The revised runs first cross X2688 at Y32 on 3594. This is one frame
earlier than E099's earliest native Y32 crossing. The side timer refreshes
on that crossing and the running continuation loses distance. The best
combined position and camera state on 3662 is X2793.8125/Y32 at camera
X2663. E099 reaches X2806.1875 and camera X2676 on the same frame. The
closest camera separation in the revised runs is 129, above the 124
needed to reach warp activation while grounded on the middle pipe.
No retained roof state qualifies for a faster return continuation.

The eight adaptive runs execute 518,144 expansions and the three fixed
batches execute 1,333 changed histories. Two pinned FCEUX 2.8.0 power-on
replays confirm the cached speed 40 at Y48 on 3571, the Y28 bump on 3575,
the Y32 support on 3578, and the best combined roof state on 3662.
See [observations and hashes](evidence.json). Neither the next playable
section nor the calibrated axe was timed for these diagnostic movies.

```sh
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 experiments/E017-acceleration-physics/physics/trace.py --movie experiments/E100-one-two-running-roof-hop/candidates/early-upper-entry.fm2 --out local/experiments/E100/fceux-entry-001 --start 3568 --end 3583
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 experiments/E017-acceleration-physics/physics/trace.py --movie experiments/E100-one-two-running-roof-hop/candidates/best-roof-approach.fm2 --out local/experiments/E100/fceux-roof-001 --start 3570 --end 3662
```
