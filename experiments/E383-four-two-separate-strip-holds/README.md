# E383 · Bound separate camera holds at the second 4-2 brick strip

E311 enters the intended source pipe on 7161, the World 8 pipe on
7711, and starts playable 8-1 on 7933. The target is source latch by
7160, World 8 pipe by 7710 and playable 8-1 by 7912. The second-strip
route first needs X911.625, raw speed +40 and 132 integer camera pixels
on 6982.

## Starting state and hypothesis

Use the original-start [E130 fast descent](../E130-four-two-shelf-descent/candidates/fast-descent.fm2)
at X810.5625/Y176, raw speed +40 and camera X698 on 6921. The
[E346 west stop](../E346-four-two-second-strip-ascending-stop/candidates/west-stop.fm2)
reaches X851.9375/Y121 with raw speed zero and side timer 16 on 6938.
[E382](../E382-four-two-second-strip-restart/README.md) covers dry
launches on 6922–6928 with one continuous held-camera contact chain.
A new side or deep-foot correction after the first timer expires
could extend the total hold. Check whether such a recovery can keep
enough forward pace even with a favorable camera.

## Bounded comparison

1. Check the pinned E130 and E346 controls and E382's evidence. Read
   PRG0 `PlayerMovementSubs`, `X_Physics`, `ImposeFriction`,
   `MovePlayerHorizontally`, `DoFootCheck`, `DoPlayerSideCheck`,
   `ImpedePlayerMove`, the timer update and `ScrollHandler`. Verify
   the first west-face correction moves one pixel west, resets raw
   speed and writes timer 16. Check the order of timer decrement,
   movement, scroll and collision. Give a later correction a new hold
   as soon as 16 updates after the previous reset, even if the
   camera would stay still on the first unlocked update. Check that
   these ordinary dry brick contacts can apply at most one horizontal
   correction per update. Use the verified terrain and actor boxes to
   identify the scope of this assumption.
2. Give the full approach cap +40 until the first correction, no
   matter when it occurs. That leaves 823 sixteenths of a pixel of
   total loss before the X911.625 bridge gate. For each segment after
   a reset, grant the most favorable force remainder and the largest
   stock dry friction, 456/256. Tabulate the resulting forward
   displacement and pace loss for 1–61 updates. Use the raw +40
   finish requirement to bound the loss after the final reset. Between
   corrections, grant one pixel east on every reset after the first.
   At least one inter-reset gap must be 16 updates or longer. Test
   whether the 823-tick budget can accommodate any additional resets
   or any gap longer than 17 under these allowances.
3. For surviving two-reset intervals, price the second correction
   with each actual sign. An eastward correction requires incoming
   raw speed zero or negative. Verify that positive raw speed cannot
   drop by more than two units per update in the dry airborne path
   between the two contacts, including any horizontal cap change.
   Bound displacement by granting +2 per update from the first reset
   and also bounding each positive sample by the braking necessary to
   reach raw zero at the second. A second westward correction can
   keep the full forward-speed allowance and costs a pixel west.
   Grant all camera positions and all contact dates if the pace bound
   alone excludes a pass. This comparison allows up to 5,000 scalar
   displacement checks and no new controller histories. Report any
   surviving dates and source assumptions before defining another test.

The claimed family starts with an ascending west-face stop on the
second strip, stays on the same dry jump through the separate hold,
and reaches the bridge by ordinary running motion. A changed vertical
arc before the second contact, an actor-assisted move or an earlier
starting state falls outside the comparison. Save the scalar checks,
pinned observations and result under E383. Keep any bulk output under
ignored `local/experiments/E383/`.

## Results

The pinned E346 stop on 6938 moves one pixel west after the running
step, clears raw speed and sets timer 16. The timer is 1 on 6953. On
6954 the camera first moves again, from X740 to X741. PRG0 decrements
the timer before dispatching the game routine (126–141). In player
control, movement precedes `ScrollHandler`, then background collision
(4391–4415). A deep foot jumps straight to `ImpedePlayerMove`
(11215–11220). The ordinary side path calls it once and returns
(11331–11334). Across 159 archived updates, the Goombas are at
X633–739 and the lift stays at X940 with zero horizontal carry. Its
box cannot give the player a second correction at the strip.

Dry airborne control calls friction once when a direction is present
and otherwise coasts (4748–4796). The walking cap is 24 and the
running cap is 40. From positive raw at least 25, the cached absolute
speed selects the running cap. Below 25, either cap preserves
positive speed when accelerating. Subtraction can drop positive raw
speed by at most two. Friction and clamp order come from PRG0
4991–5048 and 5091–5135. The eastward correction requires incoming
raw zero or negative, while the westward correction accepts raw
zero or positive (11547–11578).

The [compact evidence](evidence.json) records 2,196 scalar checks,
including all 256 starting force phases at the eight critical
runway lengths. Regaining raw +40 from zero needs at least 22
updates and costs at least 418 sixteenths of a pixel compared with
running continuously. A 16-update gap costs at least 374 ticks
even with a free pixel east on its closing correction. Granting
an eastward correction regardless of speed rules out gaps of at
least 18 updates on the 823-tick budget. The signed calculation
checks both directions across every available two-reset gap.

| Reset sequence with an expired hold | Minimum granted pace loss | Upper X on 6982 at raw +40 |
| --- | ---: | ---: |
| Two resets, second westward | 840 ticks | 910.5625 |
| Two resets, second eastward | 934 ticks | 904.6875 |
| Three or more resets | 830 ticks | 911.1875 |

The most favorable case remains **7/16 pixel short** of X911.625.
No controller history qualifies for a replay through the bridge or
source pipe. [Result row](results.csv)

```sh
python3 -B experiments/E383-four-two-separate-strip-holds/holds.py \
  | diff -u experiments/E383-four-two-separate-strip-holds/evidence.json -
```
