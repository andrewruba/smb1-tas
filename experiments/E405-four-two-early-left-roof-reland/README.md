# E405 · Reland the earliest 4-2 roof jump facing left

The verified World 8 pipe latch is 7711 and playable 8-1 starts
on 7933. A correct latch by 7710 can catch playable 8-1 on
7912. Verify the actual pipe and playable split, followed by
the calibrated original-start displayed axe for a gain.

E402's pinned left-facing roof movie reaches X757.0625/Y32
on 7546 with raw and cached eastward speed 40, force 164,
leftward facing, rightward movement and stored Y fraction 56.
E401 and E402 test uninterrupted ground steering from the
earliest roof support. E374 tests early roof relands from
E310's different east-facing force-124 support. A fresh jump
on 7547 can keep E402's facing during flight while preserving
the fastest X pace. A fixed early coast makes the inherited
force on reland larger than an ordinary ground left turn can
carry at that X and date.

## Single controller witness

1. Authenticate the E402 pinned PRG0 movie, original-start
   FCEUX trace and E025 roof geometry. Recheck the exact
   movement tuple on 7546. Match E350's smallest running
   jump and E374's first normal Y32 reland order against
   the prior verified stock movement routines.
2. Keep E402 through 7546. Use Right+B+A on 7547, B alone
   on 7548 and Right+B on 7549–7567. On 7568 apply Left+B
   for a diagnostic brake. Change only these controller-1
   rows and preserve controller 2 and every FM2 command.
   Run this one movie with the direct and restored native
   controls through 7568 within 10,000 native advances, then
   verify it from the original start in pinned FCEUX.
3. Check the predicted first normal Y32 reland on 7567 at
   X809.5625, raw and cached speed 40, leftward facing,
   rightward movement, force 68 and stored Y fraction 40.
   Check the next brake at X811.9375, raw 38 and force 164.
   Verify the reland uses E345's zero signature. The
   release comparison branches immediately after 7567.

## Conditional force and release comparison

1. Reuse the 64 E402 button preparations for the pinned
   7546 pose. Propagate each through the same fixed A1 hop
   and air coast. Check the exact motion, position and
   zero-signature support while retaining an actual button
   path for each compatible reland force. Allow 20,000
   represented preparation and hop updates. Distinguish an
   unsupported grant if any prepared path loses X or changes
   a required state field.
2. Reproduce E345's 56 zero-signature f7630 release targets
   with the authenticated E364 backward comparison and its
   18-million-update cap. From the admitted 7567 supports,
   reuse the exact E397 ground bitsets and its backward
   position and raw speed constraints. Allow simultaneous
   directions, with no additional fresh A or intervening
   run-off. Limit the forward check to 12 million represented
   movement updates, 150,000 states per layer and 90 seconds.
   Mark any capped result as incomplete.
3. A matching release with a controller-backed preparation
   earns up to four changed native continuations through the
   actual World 8 pipe and playable 8-1. Reconstruct all inputs
   and verify warp control 6 and camera X770 before release.
   Preserve controller 2 and the FM2 commands. Limit each
   distinct prefix replay to 10,000 native advances. For up
   to two earlier latches, verify the actual playable split
   and calibrated displayed axe from the original start in
   pinned FCEUX. Keep bulk evidence under `local/experiments/E405/`.

This comparison uses one fixed running first hop, one natural
roof reland and an ordinary final fall. Longer first holds,
fresh second jumps and shifted earlier staircase roots remain
separate.

## Pinned reland and brake

The one-update A press and following coast reach normal Y32
support on 7567 at X809.5625 with raw and cached speed 40.
Facing is left, movement is right, force is 68 and vertical
fraction is 40. This fraction has the zero-signature fall
profile. Left+B on 7568 then reaches X811.9375 at raw 38
and force 164, as predicted. Pinned FCEUX from the original
start agrees on all 23 native RAM samples.

At full X pace, a ground-only last left turn retains at
most force 44. Its doubled-friction follow-up cannot give
force 164 at raw 38 with only two raw-position units of lost
pace. The pinned airborne arrival supplies that distinct
state while settling again on the original roof.

## Force and release result

Each of E402's 64 button preparations preserves the reland's
position, speed, facing and zero signature. The fixed jump
adds 160 to the horizontal force modulo 256. The evidence
maps each reland force back to its authenticated E402 prefix,
followed by the same pinned hop. This comparison verifies
19,200 preparation and hop updates.

The exact ground check completes 5,081,692 represented moves
through 7630 and reaches a peak of 22,093 states. None of the
64 controller-backed roots matches any of the 56 releases.
No pipe candidate qualifies for replay. The verified World 8
latch remains 7711.

[Pinned movie](candidates/early-left-reland.fm2) · [Evidence](evidence.json) · [Result rows](results.csv)

```sh
python3 -B experiments/E405-four-two-early-left-roof-reland/early_reland.py compare \
  | diff -u experiments/E405-four-two-early-left-roof-reland/evidence.json -
```
