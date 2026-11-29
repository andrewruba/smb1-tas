# E277 · Land at running speed on the first eastward platform step

E263 verifies that the first 8-4 horizontal platform can add one pixel
to Mario's own motion. Its fastest combined update is 2.8125 pixels at
raw speed 29. Test whether a later running fall can combine raw speed
40 (2.5 pixels) with the full eastward carry for a 3.5-pixel update.
This is a movement test. R000 enters the first-room pipe on 15747.

## Starting state and fixed comparison

Branch from the original R000 controller movie after 15623. The pinned
E025 trace shows grounded X990.0625/Y128 at raw +40, force 216 and
facing right. Slot 4 already holds the horizontal platform, loaded on
15599. E027 measures its first positive integer step on 15728, from
X1067.875 to X1068. E076's `shore-15650-20` control walks off the shore
on 15649, then first stands on the platform 16 updates later at Y176
with raw speed 40. Its first contact includes the platform's leftward
carry on that same update.

In `RunLargePlatform`, the game tests overlap before moving the platform.
`PositionPlayerOnHPlat` then adds that update's platform step to Mario's
world X and saves it in `$03a1`. At the first eastward step, the
pre-update platform's right bounding-box edge is X1099. The horizontal
model predicts the delayed fall can first touch around X1093.75 before
the carry, inside that edge. `ScrollHandler` can consume the saved carry
on the next update, so measure X and camera separately.

On 15624 use Left+Right+B, then Left+B on 15625–15634. Use neutral until
one of five Right+B onsets, 15667 through 15671 inclusive. Keep Right+B
through 15735 and A released across the edited interval. The center
onset 15669 predicts the shore drop on 15712 and first contact on 15728.
The adjacent onsets test the same fall around both the first eastward
integer step and the following steps. Use the V2 harness with direct
and restored controls and at most 16,407 native updates. Keep the reset,
controller 2 and the other inputs intact.

Measure raw speed, full player and platform position, stored carry,
support and camera on every update. Require grounded slot 4 support,
raw speed 40, saved carry +1, the platform's own integer step +1 and
actual Mario displacement +3.5 on the same update. Replay the earliest
qualifying history from power-on in pinned FCEUX and match full RAM. If
there is no qualifying history, retain the strongest supported result.
Keep unselected movies and bulk traces in `local/experiments/E277/`.

Even granting continuous 3.5-pixel movement after the predicted
contact near X1095 on 15728, Mario would still be near X1158 on the
earlier pipe deadline 15746. The existing pipe mouth requires X1300
before the loop, equivalent to X276 afterward. E027's earlier-load
audit addresses the timing of this platform on the racing line.
