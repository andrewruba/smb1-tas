# E442 · Combine landing phases and the 4-2 right-pipe restart

R000 is the record at 17,868 displayed frames. The original-start
E122 and E434 returns reach X815.1875 at raw −40 on 7710,
latch the World 8 pipe on 7711 and start playable 8-1 on 7933.
Score any additional westward sixteenth retained at the final pipe.
The early mouth requires X812.9375 or farther west on 7710.

## Inputs and bounded comparison

Use the pinned E122 and E311 routes from their already capped
airborne pose on 7653. Both land on 7659 at X937.75/Y128,
raw −24, facing 3 and moving left. E434 tests a fixed E311
three-coast input and one-row movement changes on E122. Its
later paired changes keep the E122 landing phase fixed. E131
and E345 stop after ranking or observing the right-pipe
support. Compare the exact joint landing-force and grounded
restart choices, and include the earlier pinned E131 landing
on 7657 at X944.0625 and raw −24.

In stock PRG0, the first grounded Left+B uses the doubled
running friction while the old facing is 3, then faces left.
A rightward or simultaneous ground input can prepare a new
opposite facing at a cost set by the carried horizontal force
byte. The following backward-facing jump uses doubled
friction. The `LRAir` branch skips friction during a coast.
For E122/E311, compare all seven possible counts of Left
updates on 7654–7659 at the −24 airborne cap. Use the
analogous three capped updates on 7655–7657 for the early
E131 landing. Keep the original B bit and all other bits.
Assign the Left updates at the end of the window. Combine
the measured landing states with every distinct ground input
class, and all four horizontal directions in the air, from
support through 7670. Allow one fresh A launch no later than
7666. Allow an additional arithmetic arm with all 64
four-aligned phases for the shared 7659 geometry to bound
still-unseen approach force. Record that arm as a grant
without an FM2.

Match stock position, speed, force, facing, timer and cache
through the capped fall and the first return ascent. Reuse
E121's exact horizontal model. Keep the westmost X for each
exact movement and launch state. Grant two raw speed units
per update up to raw −40 to keep states within two pixels
of the observed frame-7670 X. This screen grants clean post-jump air and
ignores vertical eligibility. Limit each measured or granted
arm to 1,500,000 movement advances and 80,000 simultaneous
states in a layer. Keep projected peaks on the intermediate
updates as well as 7670.

Replay both current routes as complete restored native
controls. Replay up to six new measured model leaders and
one diagnostic from the earlier E131 window if available.
For each, compare the first jump held for one or three
updates, with the inherited final jump and its one-update
neighbors. Allow up to 42 changed tapes and 36,000 native
updates through 7712, including the controls. Require warp
control 6 and camera X770 on the return, and verify that the
intended World 8 pipe accepts Down by 7711. Pin up to two
distinct useful results from the original start in FCEUX
through playable 8-1. Any native pose at the early X gate
earns a separate Down-only replay and calibrated finish
check. Keep full output under ignored `local/experiments/E442/`.

### Carry the earlier pipe restart through the second landing

The first native batch confirms that the early E131 support can
rebuild raw −40 on 7667 with the model's X. It lands on the next
pipe on 7683 in the three-update first jump. Its inherited neutral
inputs cost 32 sixteenths by 7710. Use the same early restart and
the same one- or three-update first jump. Hold Left+B from
7671 through the final approach, preserving A except to test the
three second-jump dates already in the first batch. Compare
dedicated Down on 7711 and on 7712. This adds at most twelve
changed tapes and 9,000 native updates through 7712. Score
westward position on 7710 against the best E131 continuation
in the first batch and E122. Any new gain with the valid World 8
latch earns one pinned original-start check through playable 8-1.

## Results

The horizontal code reproduces 40 archived gameplay updates.
The four model arms complete 784,786 movement advances. E122 and
E311 each contribute seven controller-reachable landing-force
values. E131 contributes four from its alternate descent.
All 64 four-aligned force values granted at the shared frame-7659
position also tie the best paces of E122 at 7669 and 7670.
The best peak is X917.6875 at raw −40 on 7669. The shared
position, speed and facing on the 7659 landing therefore need
a different geometry or motion before the landing to improve
this exact ordinary-restart screen.

The first three native batches replayed 42 changed tapes and
three restored controls in 25,784 updates. Grounded movement
briefly gained 2/16 pixel over E122 and 3/16 over E311 at 7662.
That lead was gone by 7670. Six changed tapes reached the
World 8 latch on 7711. The best matches E122 and E434 at
X815.1875 on 7710.

The earliest E131 support makes a distinct playable route. One
airborne coast on 7655 selects landing force 84 while preserving
the X944.0625 landing on 7657. The restart uses
Left+B, Right, then Left+A. It reaches raw −40 on 7667, two
updates earlier than E122. The [selected movie](candidates/early-right-pipe-return.fm2)
takes the next support on 7680 and holds Left+B through the
next jump, preserving the capped displacement. Its X816.6875 on
7710 is 2 pixels farther west than the inherited-return trial
from the same restart, 1½ pixels behind E122 and 3¾ pixels
east of the early mouth. The twelve follow-up tapes took 8,466
native updates including the control. Six valid World 8
entries occur on 7712. Pinned original-start FCEUX matches all
59 sampled RAM states on the selected tape and confirms
playable 8-1 on 7933. With that same restart and uninterrupted
horizontal carry, a 7657 landing would need X940.3125 or
farther west to reach the 7710 position target. The required pipe
height would still need a separate playback check.

The position and cap-recovery gains belong to the earlier E131
route. The best verified World 8 latch stays 7711. See the
[compact evidence](evidence.json) and [result rows](results.csv).

```sh
set -o pipefail
python3 -B experiments/E442-four-two-right-pipe-phase-restart/restart.py report \
  | diff -u experiments/E442-four-two-right-pipe-phase-restart/evidence.json -
```
