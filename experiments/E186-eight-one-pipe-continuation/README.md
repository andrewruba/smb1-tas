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

## Native low-pipe result and independent second jump

The native comparison completes all 810 changed movies. 270 reach low-pipe
support. The earliest running support is X1205.4375/Y112 at raw 40 on
8416, two updates before R000 at the same running pace. An input that
jumps again on the stock frame encounters the extended Piranha in the
changed enemy phase. Earlier second jumps can avoid it, but none of the
fixed eight-update holds reaches the far running floor. The furthest
live X on 8470 is 1298.625 and raw speed 3.

Start from the two independently measured X1205.4375 supports on 8416,
`p8335-j8398-a12-s19` and `p8395-j8398-a12-s19`, and the later support
at X1206.1875 on 8418, `p0-j8400-a12-s19`. The first two have different
acceleration force. The later support starts farther west than R000
at 8418 and lets Mario rise farther ahead of the Piranha encounter.
Test the next A from the first through fifth update after each support,
each held for 1, 4, 8, 10, 12, 16, 22 or 28 updates. Use Right+B
through 8460, or coast with B and A during the jump hold. Restore the
original suffix from 8461. Keep other input rows and commands unchanged.

This gives at most 80 changed movies per support and one direct and
restored comparison through 8590. Score the earliest grounded full-speed
far-floor position at X1310 or farther east and inspect whether the
subsequent jumps remain usable. A continuing route earns an actual 8-2
test from power-on. Replay the best selected route through its observed
checkpoints in pinned FCEUX.

```sh
for seed in first alternate later; do
  python3 experiments/E186-eight-one-pipe-continuation/second.py "$seed" --check
  python3 experiments/E186-eight-one-pipe-continuation/second.py "$seed"
done
```

## Verified far floor and 8-2 check

Each of the three second-jump groups completed 79 distinct changes and
its direct/restored comparison. Forty-six histories reached the running
far-floor checkpoint. Sixteen tied the R000 frame 8458, and the other
qualifying histories were later. The selected [far-floor movie](candidates/far-floor.fm2)
jumps on 8417 and coasts with A and B for ten updates. Pinned FCEUX
confirms X1310.4375/Y128 at raw 40 on 8458. Its position, height,
horizontal speed and active engine match R000 on every update from
8590 through 8717. The route dies on 8718 at the same X1960.4375 where
R000 bounces, and it does not reach playable 8-2 by 11020.

For the [early low-pipe movie](candidates/early-low-pipe.fm2), the
original-start FCEUX trace matches all 27 overlapping native RAM
snapshots. It confirms the low-pipe support at frame 8416. The later
jump ends in death alongside the Piranha on 8421. The first
far-floor timing launch timed out before recording any frame. The
second launch used the minimal Qt backend and completed the 11020
comparison. No section or full-run saving was measured. The route is
a reusable 8-1 prefix past the two pipes for an earlier warp whose
enemy phase needs repair. [Compact evidence](evidence.json)

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E186-eight-one-pipe-continuation/candidates/early-low-pipe.fm2 \
  --out local/experiments/E186/fceux-low-pipe-001 --start 8395 --end 8458
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 scripts/measure_timing.py --limit 11020 \
  --movie experiments/E186-eight-one-pipe-continuation/candidates/far-floor.fm2 \
  --out local/experiments/E186/timing-far-floor-002
python3 experiments/E186-eight-one-pipe-continuation/catalog.py \
  | diff -u experiments/E186-eight-one-pipe-continuation/evidence.json -
```
