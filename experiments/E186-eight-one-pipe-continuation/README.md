# E186 · Carry the earlier-warp 8-1 route over the two pipes

R000 begins 8-1 on 7933, 8-2 on 10979 and finishes on 17,868 displayed
frames. E175 clears the first gap and the next Koopa on the E117
route with an earlier 4-2 pipe and tied 8-1 start. The changed enemy
contact timing affects its landing. The movie later blocks against the
side of the first pipe at X1203.875/Y118 on 8421. R000 instead gets
Y112 support at X1210.4375 on 8418 and jumps over the tall pipe. The
recovery is relevant to testing an earlier 4-2 split with a new 8-1
enemy phase. Replay the actual next section before a timing claim.

## Starting state and hypothesis

Use E175's pinned [one-update jump](../E175-eight-one-gap-continuation/candidates/next-koopa.fm2)
through 8330, with X990.4375/Y176 and raw speed 40. It is just 1/16
pixel behind R000 at that point. The unchanged inputs coast on its
earlier landings and later retain raw 34 on the jump toward the low
pipe. `OnGroundStateSub` applies friction on the ground. The running
direction plus B maintains the running cap during those extra ground
updates. A new high running jump can then align the feet with the low
pipe. `CheckForJumping` needs a fresh A on ground, so move the next
A edge independently and verify both pipe transitions.

## Fixed controller comparison

From 8331 through 8395, compare the original player-one inputs,
running right only on 8331–8335 with the original A, or running right
throughout while preserving every original A edge. From 8396 through
8454 run right with one fresh A starting 8396–8405 and held for 10,
12, 14, 16 or 18 updates. Compare no second jump with an eight-update
second A hold starting 15, 17, 19, 21 or 23 updates after the first
launch. Omit overlaps and schedules without an A release between jumps.
Resume the inherited movie on 8455 and observe through 8470. All
other inputs, original commands and controller 2 stay inherited.

There are 810 distinct changed schedules, one direct control and one
restored control, with at most 122,010 emulator updates. Measure live X, ground on
the low pipe, passing the tall pipe and first subsequent floor support.
Compare the R000 checkpoint X1310.4375/Y128 on 8458. A live changed
running route that reaches the floor and keeps a useful position earns
a separate bounded continuation toward playable 8-2. Replay the best
new case from power-on in pinned FCEUX. Test the calibrated displayed
axe and ending if a continuation reaches 8-2 by 10979.

```sh
python3 experiments/E186-eight-one-pipe-continuation/scout.py
python3 scripts/try_inputs_v2.py \
  --movie experiments/E175-eight-one-gap-continuation/candidates/next-koopa.fm2 \
  --config local/experiments/E186/pipe.json --out local/experiments/E186/pipe-001
```

Keep the raw run outputs in ignored `local/experiments/E186/`.
