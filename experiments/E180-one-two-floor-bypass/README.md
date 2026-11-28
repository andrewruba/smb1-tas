# E180 · Run under the middle shelves in 1-2

## Starting state and hypothesis

Benchmark R000 reaches playable 4-1 on frame 3981 and finishes on 17,868
displayed frames. [E177's low running arc](../E177-one-two-midcourse-jump/candidates/low-running-arc.fm2)
passes beneath the Goomba that defeats the faster high jump, crosses the
floor gap, and reaches X1352.6875/Y176 at raw running speed40 on 3040.
Pinned FCEUX measures a 2.25-pixel X lead there. The next neutral stretch
brakes Mario on the floor, reducing raw speed to 37 by 3044 and 25 by 3060.

The byte-identical game's `OnGroundStateSub` calls `ImposeFriction` even
without a direction. `JumpSwimSub` skips friction on neutral airborne
updates. The unchanged shelf route was still airborne during the input
sequence that lost speed on the lower route. Keep Right+B across the flat
floor under the shelves, then use a high running jump over the next Goomba
group to rejoin the first pipe. This changes the route after the original
Goomba encounter. Existing E177 snapshots show solid floor tiles below the
shelf through at least X1616 and active approaching Goombas near X1574, X1597
and X1621 on the R000 replay at 3100.

## Bounds and score

Replay the exact pinned E177 low movie through 3040 in ordinary controller
playback. Run Right+B up to each takeoff on 3108–3116, then hold A for 20,
24, 28, 30, or 34 updates. Compare continuous Right+B to releasing the
direction at takeoff and resuming original steering after 3155. From 3156
through 3310, inherit the stock A pattern with offsets of −1, 0 or +1.
Also compare two fixed running controls through 3310, with no A and with
unchanged stock A. There are 272 distinct changed movies from that prefix,
one unchanged parent and a separate restoration check. The native budget
through 3325 is 81,130 frame updates.

Score the actual grounded floor at X1530 or farther on or before 3112,
running support on the first pipe (R000 X1640.4375/Y128 at frame 3156),
and the next flat section at X2030 or farther (R000 frame 3312). Track
Mario's movement, support, camera and enemy state. Treat a changed arrival
as useful only if it survives the Goomba group and the later pipe line.
A meaningful continuing lead earns a separately bounded test with the warp
approach, correct World 4 pipe and playable 4-1 scored against R000. The
conditional earlier entry is 3758, compared with R000's 3766. Pinned
FCEUX from the original start verifies selected outcomes. Generated files
and bulk observations stay in ignored `local/experiments/E180/`.

```sh
python3 experiments/E180-one-two-floor-bypass/floor.py
python3 scripts/try_inputs_v2.py \
  --movie experiments/E177-one-two-midcourse-jump/candidates/low-running-arc.fm2 \
  --config local/experiments/E180/floor.json \
  --out local/experiments/E180/floor-001
```

## Results

Gameplay pending.
