# E310 · Reach the 4-2 warp roof through the lower stairs

E122 starts playable in the intended warp room on 7236, enters the
World 8 pipe on 7711 and starts playable 8-1 on 7933. The timing
target is an actual World 8 pipe latch by 7710, followed by earlier
playable 8-1 and an earlier calibrated displayed axe. A faster stair
contact alone is a setup observation.

## Exact staircase test

Use the pinned E122 `world-eight-7711.fm2` through frame 7465.
Mario is at X554.5625/Y32 on the raised mushroom platform, facing
right with raw and cached speed 40 and horizontal force 88. Keep
Right+B on 7466–7560 and add A on exactly 7466, 7513, 7525 and 7537.
These are four single-update A presses. Restore the inherited rows
from 7561 onward. Preserve controller 2 and all movie commands.

The arithmetic uses the E155 movement order with the loaded E025
warp-room terrain. It matches 176 unchanged E122 updates on
7421–7596. The four-tap route predicts full-speed footings at
X667.0625/Y128 on 7510, X697.0625/Y96 on 7522, X727.0625/Y64 on
7534, and X757.0625/Y32 on 7546. This last sample is the first
horizontal chance to reach the main roof with the right foot and
is 14 updates before E122's roof landing. The original X pace can
still trigger the warp on 7596. E123 and E146 change the opening
floor and lower entry steps. E101 starts its later lower-step
comparisons after 7525, past the first two new A presses.

Run this one changed schedule in the bounded native controller
harness with its direct and restored controls through 7600. Cap
this run at 8,000 emulated advances. If the native replay confirms
the predicted footing and retains the warp, independently replay
it from power-on in pinned FCEUX and compare the full RAM through
the lock. A measured main-roof support on 7546 with raw speed 40
qualifies for the follow-up below.

## Bounded follow-up from the measured roof

- **Early relanding.** On the verified staircase movie, launch from
  the roof on 7547–7559, before E122's recorded contact. Use Right+B
  and A held 1–32 updates, then Right+B through 7620. This is at
  most 416 histories. Score the actual reland and the retained
  vertical fraction. Only a dry-fall collision profile distinct
  from E162 and E206 qualifies for a grounded roof-release follow-up.
  Use the E206 collision signature and E131's recorded release
  policies with matching 7620 motion. Compare at most two distinct
  profiles, up to eight archived release continuations per profile.
- **Earlier airborne turn.** On that same movie, launch on
  7568–7585 with a 17–33 update A hold. Compare Right+B or Left+B
  on the update before launch, then Right+B until sustained Left+B
  begins on 7614–7631. Preserve A if still scheduled. Compare the
  first clean fall and any reland close to the roof edge. E197 and
  E253 begin the fresh hop on 7586 or later. E271 starts from
  grounded 7620 states and uses no new A. This arm tests at most
  11,016 distinct input combinations through 7665.

Use the E131 return allowance and E145 collision order to rank
right-pipe support. Require correct warp control and track the
phase of roof contact, first Y56–63 clearance with westward speed,
and the first Y128 support. Allow at most 1.4 million arithmetic
movement updates across both arms. Retain at most 12 leading
distinct replays across the two arms, using the native harness
through 7665 with direct and restored controls and a ceiling of
9,600 native advances. Where an earlier roof reland and strongest
right-pipe support are distinct, verify at most two selected
histories from the original start in pinned FCEUX.

A route that can still reach X812.9375 by 7710 earns at most eight
fixed returns from its exact support. Compare sustained Left+B and
Left alone, with either effective Down on 7710 or an airborne
Left+Down request on 7710. Repeat these four with Left+B on the
last horizontal update before the request. Preserve the other
inputs. Read actual World 8 latch and playable 8-1 through 7940.
An actual earlier arrival earns a separately retimed original-start
replay through the displayed axe and ending. Keep unselected
movies and bulk logs under `local/experiments/E310/`.
