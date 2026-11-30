# E425 · Check the frame-7576 second jump after a left-facing A6 reland

E311 enters the World 8 pipe on 7711 and starts playable 8-1 on
7933. A correct latch by 7710 can catch playable 8-1 on 7912.
This comparison uses Small Mario's stock controller jump and game
timing in the original single-player NES Super Mario Bros. It
fixes the first jump to a six-update A hold and the second jump
to a 32-update A hold starting on 7576.

## Starting movie and predicted state

Use E402's pinned `left-facing-zero-roof.fm2` through 7546. Small
Mario is grounded at X757.0625/Y32 with raw and cached speed 40,
leftward facing, rightward motion, horizontal force 164, running
timer zero, and stored Y fraction 56. Hold Right+B+A on 7547–7552
and Right+B on 7553–7575. The stock running arc predicts the first
ordinary roof reland on 7575 at X829.5625/Y32 with raw and cached
speed 40, horizontal force 76, the same facing and direction,
timer zero and stored Y fraction 216. This state remains predicted
until the original-start replay.

At this full-speed X, the earlier E310 start cannot face left
until its first cap-preserving turn on 7552. A left-facing first
hop on 7553 with A2 or on 7555 with A1 can reland on 7575 with
horizontal force divisible by eight. A launch on 7554 would need
a 22-update running arc. A left-facing cap reland followed by
one ground update cannot keep both raw 40 and leftward facing.
A final cap-preserving ground Left from rightward facing leaves
horizontal force at most 44. Recheck this reasoning in the stock
movement branches and the reconstructed E374 states. A different
second-launch root can still converge to an already checked drop.

## Bounded comparison

1. Authenticate the original-start E402 movie and trace, E025
   roof geometry and pinned PRG0. Compare the A6 schedule once
   in the offline native harness with direct and restored
   controls and at most 8,000 native advances. Replay that one
   changed movie from the original start in pinned FCEUX through
   7575, with at most 8,000 completed movie advances. Compare
   every overlapping RAM sample and require the predicted
   normal support and complete movement state. Report a
   mismatched state separately. Stop the later comparison if
   the measured state cannot authenticate the planned root.
2. Reuse E402's 64 authenticated controller force preparations
   and propagate each through the same A6 schedule. Verify full
   cap, matching geometry and unchanged motion fields through
   the reland, allowing only horizontal force to vary. Include
   the 26 predicted new full-speed force phases congruent to
   four modulo eight and greater than 44. Preserve both
   opposing direction pairs, controller 2 and every FM2
   command. Do not change the first takeoff date or A hold.
3. Check the 7576 running takeoff with exactly 32 A updates.
   Its first downward Y32–36 gate is on 7632. Reproduce E356's
   **2,242** gate states and E374's **26** extra gate states
   for this cell from their authenticated local receipts and
   movement code. Limit the older first reland reconstruction
   to running takeoffs no later than 7555 and ordinary ground
   movement through 7575. Retain the same independent
   necessary X and raw-speed relations. Allow up to eight million
   relaxed/backward checks, 24 million represented moves for
   the older exact reconstruction, and 150,000 movement states
   per layer and 120 seconds per exact pass. Keep a failed or
   partial reconstruction explicit and do not subtract the
   affected old states based on a count alone.
4. From the measured reland and verified force preparations,
   allow every distinct stock second-jump horizontal input
   effect. At the 7632 gate subtract old states only at identical
   X, complete horizontal motion, frame, vertical state and
   fall collision profile. Reuse the exact E350 collision order
   to score any remaining states through first right-pipe height
   against the required mouth X812.9375 on 7710. Allow up to six
   million new represented moves within the same width and time
   bounds. Report real starting positions separately from X
   allowances used in movement maxima.
5. A projected qualifier earns up to eight million predecessor
   checks and 45 seconds to recover the actual input rows.
   Play at most four recovered native schedules through 7935,
   each under 10,000 advances. Require actual warp control 6
   and camera X770 before the descent and a real World 8 latch
   by 7710. Verify playable 8-1 and the calibrated displayed
   axe in pinned FCEUX from the original start before claiming
   a speedrun gain. Store full traces under `local/experiments/E425/`.

This comparison fixes both launch dates and A holds. It leaves
other early roof jumps and other second-jump cells outside its
scope.

## Pinned A6 reland

The [A6 movie](candidates/left-a6.fm2) changes only controller 1
on 7547–7552. All 30 native and original-start FCEUX RAM samples
match. On 7575 Small Mario lands at **X829.5625/Y32**, with raw
and cached speed 40, leftward facing, rightward motion, force
76, timer zero and stored Y fraction 216. The 64 verified E402
force preparations preserve the same reland in 1,856 movement
checks.

## Exact downward gate

The older reconstruction takes 7,889,619 movement checks and
reproduces all 2,242 E356 and 26 additional E374 gate states.
It also confirms the 26 new left-facing full-speed phases at
the launch, including the measured force-76 state. The second
jump reaches the first downward gate on 7632 at vertical state
Y33, speed 4, move force zero and stored fraction 64.

| Second launch | A hold | Downward gate | Admitted states | Exact archived overlap | New descent states |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 7576 | 32 | 7632 | 2,172 | 2,172 | 0 |

The new comparison uses 67,122 movement checks. Every admitted
downward X and motion tuple is present in the archived gate
set with the same vertical state and fall profile. No new
descent or timing trial qualifies. The verified World 8 latch
remains 7711 and playable 8-1 remains 7933.

[Evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E425-four-two-7576-left-second-drop/a6_relay.py compare \
  | diff -u experiments/E425-four-two-7576-left-second-drop/evidence.json -
```
