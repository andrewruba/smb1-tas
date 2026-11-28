# E159 · Hop from inside the last 8-2 stair

R000 starts playable 8-3 on 13122 and finishes in 17,868
displayed frames. The usual no-fireworks ending needs the
six-interval timer by 12828 for the earlier 13101 split.
An earlier finish requires original-start validation in
pinned FCEUX 2.8.0. The ordinary lower Bullet Bill would
need to begin rightward flight by 12208, before the ordinary
Mario approach can reach its rightward firing threshold.
This experiment tests a distinct foothold in the last stair.

The pinned E150 inward-foot movie grounds on 12360 at
X3286.3125/Y80, raw speed zero, cache one and collision
mask 254. The left input on a fresh jump can retain a small
negative speed, so the west-side contact does not move
Mario farther west. A one-update A hold predicts the
first descending Y56 sample on 12370. At this depth the
solid foot sample reaches the stair, and `DoFootCheck`
uses the moving direction for the correction. Several eastward
corrections can reach beyond X3288, the head-probe depth.
A short right pulse above the side probe followed by left
braking may also reach X3294 at Y56–79. That would place
the left side probe inside the stair. The measured correction,
retained foothold and later section timing are separate outcomes.

## Fixed hop screen

Use the exact original-start E150 movie through 12360.
Start on 12361 with Left+A and hold A for 1–10 updates,
using neutral horizontal input for the rest of the jump
except for the optional pulses below. For every A duration,
try no pulse or start Right on 12367–12372 for 1, 2, 3,
5 or 8 updates. Follow that pulse with 0, 2 or 4 updates
of Left, then go neutral. Preserve A where it overlaps a
direction and preserve the original commands and controller 2.

The 910 variants and an automatic comparison with restoration
run to 12400, with a ceiling of 48,840 native updates.
Observe the invalid foot responses, positions at X3288 and
X3294, and the actual Y64 and Y48 footholds. Keep exhaustive
data in ignored `local/experiments/E159/`. A useful contact
earns a separate bounded continuation before any split claim.

```sh
python3 experiments/E159-eight-two-inner-stair-hop/hop.py --check
python3 experiments/E159-eight-two-inner-stair-hop/hop.py
```
