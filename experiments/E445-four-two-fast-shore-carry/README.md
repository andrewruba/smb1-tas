# E445 · Carry the 4-2 fast shore lead past the near pipe

R000 is the full-run reference. Use E441's pinned
[fast shore](../E441-four-two-west-lift-contact/candidates/lift-fast-shore.fm2).
At frame 7044 Mario is grounded at X1072.75/Y176, raw 40, camera
X941 and destination 47/0. The route keeps the 15/16-pixel lead
from leaving the second strip. The inherited A press on 7045
starts too early for the near pipe. Mario hits its west side at
X1139.25 on 7071 and reaches only X1185.5625 on 7152. E128's
pinned plant-free comparison reaches X1339.6875/Y128 at raw 40
and gap 131 on 7152. Full capped carry from E441 would reach
X1342.75 on that date. The approaches have different plant
allocation, so check the measured result separately.

Use the verified dry `CheckForJumping`, `JumpSwimSub`, ordered
feet and side probes, `ImpedePlayerMove` and `ScrollHandler`.
The jump date and release affect contact height while ordinary
Right+B at cap keeps the 2.5-pixel step. A faster position at
equal date may change plant clearance or land nearer the earlier
source-pipe requirement. The actual 47/0 destination and camera
through descent determine whether an earlier latch works.

## Bounded playback

1. Verify the original-start E441 replay and restored native RAM
   from 7044 through the planned observations. Replace the inherited
   A timing after 7044 with one Right+B+A jump on 7057–7064,
   held for 18, 21, 23, 25, 27 or 29 updates, stopping at the
   7090 checkpoint if the hold runs later. Hold Right+B elsewhere
   through 7090. Score X and camera at the near pipe, raw 40 and
   the current surface on 7090. Count up to 48 variations and
   10,000 native advances.
2. Choose up to four distinct live states at cap on 7090, prioritizing
   X and camera, and then differing landing/fall states. Continue
   with a fresh running A on 7097–7104 held for 16, 18, 20 or 22
   updates. Use Right+B elsewhere, with either Right+B or Left+B
   on the update before launch. No Down in this screen. Allow up
   to 256 histories and 38,000 native advances through 7163. Score
   X in sixteenths at 7152, observed usable pipe-top support, and
   camera and plant state at the would-be earlier latch. Preserve
   the original FM2 commands, controller 2 and the original start.
3. Independently pin one useful lead or best distinct near-pipe
   carry from the original start in FCEUX. If a measured correct
   source pose admits effective Down by 7160, try the actual
   latch on up to four dates within that horizon. Follow the
   correct destination through the descent and World 8 pipe,
   then verify playable 8-1 and the calibrated displayed axe.
   Keep bulk comparisons under ignored `local/experiments/E445/`.
