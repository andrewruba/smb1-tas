# E406 · Reland the early left-facing 4-2 jump with fraction 248

The verified World 8 pipe latch is 7711 and playable 8-1 starts
on 7933. A comparable latch by 7710 can catch playable 8-1 on
7912. Verify the actual pipe destination, playable split and
calibrated original-start displayed axe for a gain.

E402 pins X757.0625/Y32 on 7546 at raw and cached speed 40,
horizontal force 164, facing left and moving right. E405's
one-update A from that support relands in the zero-signature
family and matches none of its 56 releases. A two-update hold
can carry the same early leftward facing to the other fall
signature. The projected f7569 support is X814.5625/Y32,
raw and cached speed 40, horizontal force 212, timer zero and
stored vertical fraction 248. E400 tests the 248 signature
from one different f7546 force and facing. E374's early-hop
bound starts from the E310 east-facing setup.

## Single pinned controller witness

1. Authenticate the E402 retained movie and original-start
   FCEUX trace, pinned PRG0 ROM and E025 roof geometry. Check
   the 7546 motion, Y32 support and clear side bits. Compare
   E350's stock dry running rise, fall and feet-first order
   to the previously verified movement routines.
2. Keep E402 through 7546. Hold Right+B+A on 7547, A+B
   without Right on 7548 and Right+B on 7549–7569. Preserve
   controller 2, other rows and all FM2 commands. Run this
   single changed movie with direct and restored native
   controls, capped at 10,000 native advances, then replay it
   from the original start in pinned FCEUX. Check the first
   normal Y32 support on 7569 with the predicted full X pace,
   left facing, rightward movement, force and stored fraction.
   The subsequent comparison branches at this measured reland.

## Conditional force and release comparison

1. Reuse E402's 64 verified cap-preserving button preparations
   and propagate them through the fixed A2 schedule. Check
   position, raw and cached speed, facing, clear sides and the
   retained vertical signature for each. Keep the mapping from
   each arriving force to a stock prefix. Allow at most 20,000
   represented preparation and hop updates. Label any
   unsupported grant separately if a preparation fails.
2. Reproduce the 416 exact E345 releases on 7630 and 528 on
   7631 with the authenticated backward check and its original
   18-million-update cap per cohort. Use the E397 position
   bitsets and exact horizontal movement from the admitted
   f7569 supports. Preserve simultaneous directions through
   the first ordinary run-off. Allow at most 45 million
   represented forward updates, 220,000 states per layer and
   120 seconds. Report any interrupted date explicitly.
3. A matched release with a real controller preparation
   earns up to four changed native histories. Recover the
   prefix and fall path and require actual warp control 6
   and camera X770 before the final fall. Allow 10,000 native
   advances per distinct replay prefix through 7935. Check a
   live World 8 latch by 7710 and actual playable 8-1. Pin up
   to two actual qualifiers from the original start through
   the calibrated displayed axe. Keep bulk output under
   `local/experiments/E406/`.

The comparison fixes one A2 hop and an ordinary final drop.
Longer first holds, a fresh second jump and other starting
coordinates are separate.

## Pinned reland

The two-update A hold returns to Y32 on 7569 at X814.5625
with raw and cached speed 40, force 212, leftward facing and
rightward movement. The stored Y fraction is exactly 248,
the timer is zero and the side mask is clear. Pinned FCEUX
from the original start matches all 24 native RAM samples.

## Force phases and releases

All 64 E402 controller preparations preserve the measured
reland fields apart from horizontal force. The fixed hop
adds 48 to that force modulo 256. The evidence maps each
reland force to its authenticated E402 button preparation.
The prefix and hop check verifies 19,328 updates.

The exact grounded comparison completes both release dates
in 27,141,127 represented advances, with a peak of 146,919
states. None of the 64 controller-backed origins reaches
any of the 416 releases on 7630 or the 528 on 7631. No
earlier pipe route qualifies for playback. The verified
World 8 latch remains 7711.

[Pinned movie](candidates/early-left-248.fm2) · [Evidence](evidence.json) · [Result rows](results.csv)

```sh
python3 -B experiments/E406-four-two-early-248-roof-reland/medium_reland.py compare \
  | diff -u experiments/E406-four-two-early-248-roof-reland/evidence.json -
```
