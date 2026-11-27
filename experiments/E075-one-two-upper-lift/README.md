# E075 · Reach the 1-2 roof from the upper lift

Parent R000 finishes at 17,868 displayed frames. The aim is to bypass 1-2's
exit obstruction by crossing its roof, then reach the regular World 4 pipe
early enough to start 4-1 on 3960. R000 enters that pipe on 3766 and starts
4-1 on 3981. The earlier pipe target is 3758 under the existing E011 load
phase. Measure the actual playable start for every repaired continuation.

## Route and first search

R000 crosses the first lift gap low, uses the lower member of the second lift
pair, and crosses X2688 on 3594 during the exit clip. E027 reaches the roof
after a ride on the lower member, with its earliest X2688 crossing on 3710.
E064's archived minimum-A movie supports Mario at Y96 near X2310 on the brick
floor above R000's route. Those observations suggest taking the upper member
of the second lift pair without waiting for the lower member to rise.

The verified map shows the first gap at X2208–2319 and bricks across
X2320–2415 at Y128. R000 grounds on the last stair at frame 3371
(X2177.9375, Y112, raw X speed 40), and again on the descending first lift on
3405 (X2262.9375, Y164, raw speed 40). Its one-frame A press at 3406 reaches
Y135 and travels below the brick floor. A sustained running jump can clear the
left side of the bricks if it rises before the side probe enters X2320. A
fresh jump from grounded Y96 could then intersect the ascending upper lift
at X2476, which R000 samples at Y68 on 3491. Platform positioning subtracts
32 pixels from the lift's Y and zeroes vertical speed and force. A clean upper
landing would put a second running jump within reach of the roof at Y0.
These are route hypotheses; the code does not establish the transfers.

Use an exact R000 prefix through 3371. Try a fresh A press on 3372–3380 with
holds of 20, 24, 28, 32, 36, 40, 48 or 56, or on 3406–3408 with each even
hold from 16 through 48. Preserve the original rows until the selected jump
and hold Right+B from that jump through 3470. Count 123 changed histories and
two baseline controls. Maximal native budget is 15,746 frame updates including
prefix and restored/direct control accounting. The first horizon is 3470.
Score genuine grounded Y96 on the brick floor at X2308–2407, along with X
speed, contact frame, and position. There are no downstream timing claims from
this short search. Any later transfer or return family will use a separate
finite definition and a selected original-start movie. Use pinned FCEUX for
any promising crossing or improved result.

See `PlayerPhysicsSub`, `JumpSwimSub`, `SmallPlatformCollision`, and
`PositionPlayerOnVPlat` in the pinned `prg.asm`. The source and observed
starting states are pinned in [definition.json](definition.json).

```sh
python3 experiments/E075-one-two-upper-lift/approach.py
python3 scripts/try_inputs_v3.py --config local/experiments/E075/generated/approach.json \
  --out local/experiments/E075/approach-001
```

Keep generated configs, exhaustive observations and unselected movies in
ignored `local/experiments/E075/`.
