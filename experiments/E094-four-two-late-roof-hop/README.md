# E094 — Short-hop from the last part of the 4-2 warp-room roof

The E017 retimed movie enters the World 8 pipe on 7714 and starts
playable 8-1 on 7933. Entry by 7710 may reach the previous boundary
on 7912. The actual playable split and displayed finish are the
timing measures.

E078 tested short roof jumps on 7604–7617. Its earliest leftward
clearance occurred on 7642 at X958.4375/Y57 with raw speed −1.
It landed on the right-hand pipe on 7660, too far east to reach
the required pipe in time. The E017 retimed comparison first clears
below the side probe at X957.5625/Y56 with raw speed −7 on 7644.
On the last part of the roof, moving left before reaching Y56
can still strike the side at integer X957. A later short jump may
reach that corner either with more negative speed or with prior
downward motion. Use the known E078 inputs for comparison and test
the late jumps separately.

## Fixed late takeoffs

Replay the exact original-start E017 `coast-nine-frame-retimed.fm2`
through 7616. Mario is at X927.0625/Y32 at raw speed 40, and the
World 8 warp is active. Use Right+B on the roof and launch on each
of 7618–7628, holding A for one, two, or three updates. Independently
use Right+B, Left+B, or Left+Right on the update before takeoff.
Start Left+B on the takeoff update or after 1–16 updates, preserving
A during the chosen hold. Before that brake, use A alone or neutral
according to the hold. Keep Left+B through 7670. Preserve the
second controller and original movie commands.

The verified `PlayerBGCollision` side test samples X+2 and Y+24
on the west side. `JumpSwimSub` selects falling gravity after
releasing A and `ImposeFriction` uses the facing from before the
launch. Record the first descending pose below the roof with
leftward speed, the first right-pipe landing, and any lower support.
Track both X and the signed raw speed on every update around the
corner. For ordinary motion, a potential continuation must satisfy
`X - 2.5 * (7710 - frame) <= 812.9375` at its next useful support.
Even a state that passes this optimistic bound still needs the real
World 8 latch and playable 8-1. A candidate that crosses the frame
rule will receive a full original-start pinned FCEUX verification.

The 1,683 changed histories are split into three 561-entry batches,
each with a direct parent and restoration control. The combined
ceiling is 114,054 emulator updates. Full observations and unselected
movies are local-only under `local/experiments/E094/`.

```sh
python3 experiments/E094-four-two-late-roof-hop/late_hop.py --check
for prep in run left both; do
  python3 experiments/E094-four-two-late-roof-hop/late_hop.py "$prep"
done
```
