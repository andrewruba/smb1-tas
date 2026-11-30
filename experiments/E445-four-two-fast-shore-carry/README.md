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

## Results

The near-pipe batch replayed 47 distinct jump histories in 9,298
emulator updates. The 256 far-pipe continuations covered four of
30 distinct live raw-40 states on 7090 in 37,746 updates. Both
restored controls matched every sampled E441 FCEUX RAM byte. Of the
256 continuations, 160 still had live 47/0 gameplay on 7152. None
simultaneously met the pace and 132-pixel camera requirements.

The selected [source approach](candidates/fast-shore-source-approach.fm2)
uses fresh A on 7061 for 29 updates and on 7100 for 18 updates,
with Right+B throughout between the jumps. It keeps the full
2.5-pixel step on all 108 updates from the shore to frame 7152.
Mario passes the earlier side stop at X1140.25/Y129 on 7071,
lands on the source top at X1332.75/Y128 on 7148, then reaches
**X1342.75/Y128 at raw 40 on 7152**. That is **3 1/16 pixels**
ahead of the pinned E128 approach at the same checkpoint, with
the same 131 integer camera pixels. The X1352 plant remains
active and the movie enters the death routine at X1345.25 on
7153. No Down replay or transition measurement qualified.

Pinned FCEUX from power-on matches all 120 native samples. Its
first startup wrote no samples and timed out. The same tape in
a fresh runtime directory completed and provides the saved trace.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
python3 -B experiments/E445-four-two-fast-shore-carry/shore.py \
  | diff -u experiments/E445-four-two-fast-shore-carry/evidence.json -
```
