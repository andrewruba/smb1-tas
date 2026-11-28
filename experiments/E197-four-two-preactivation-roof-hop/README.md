# E197 · Begin the 4-2 warp-roof jump before the scroll lock

R000 finishes in 17,868 displayed frames. E122's correct World 8 pipe
entry on 7711 starts playable 8-1 on 7933. A correct latch by 7710
can test the earlier 7912 boundary. The actual playable split and
calibrated original-start displayed axe determine any saving.

## Starting state and hypothesis

Use the pinned E122 [World 8 replay](../E122-four-two-facing-clip-exit/candidates/world-eight-7711.fm2)
after 7584, X852.0625/Y32 at running speed 40 on the flat roof, with
warp control zero and camera 740. It reaches camera 770 and warp
control 6 on 7596 at X882.0625. The verified `ScrollLockObject_Warp`
selects the warp while the camera parses its column. A jump could
keep the same horizontal approach while the activation occurs.

E131 and E145 model run-offs that start the fall with zero vertical
speed. E162 changes the retained fraction of that fall. E078 and
E094 launch after activation on their older E017 movie. The archived
E122 roof-jump scout first launches on 7597. An earlier leap can
approach the east roof edge already descending quickly, with a
different horizontal turn and A release than those trials.

## Bounded arithmetic comparison and controller replay

Use the exact 7584 E122 state and inherited Right+B until takeoff.
Launch on 7586–7596, holding A for 7–25 updates. Compare Right+B
with one Left+B on the preceding grounded update. Start sustained
Left+B on 7612–7629, keeping any specified A hold. Preserve all
original commands and controller 2. These are 7,524 arithmetic
histories, with at most 571,824 modeled updates through 7660.

Reuse E131's verified horizontal arithmetic, terrain, and pipe
position bound. Use the ordinary running jump's initial vertical
speed, ascent force, falling force, and screen-height investigation
from the verified `InitJS`, `JumpSwimSub`, and `ImposeGravity` code.
End a modeled path that meets the roof again or requires an inward
or side correction. Below the edge, record the first westward
Y56–63 clearance and the first Y128 pipe support. Compare the
support against an optimistic two-unit left acceleration per
update and X812.9375 on 7710. This fixed comparison examines a
clean descending leap.

Replay up to eight distinct support leaders and eight distinct
westward clearance leaders through 7660, at most 8,952 native
updates with the direct and restoration controls. Verify actual
warp control, camera lock, height, X, and velocity from the original
NES input history. Independently pin the best new useful landing.
An eligible pose earns a newly defined latch and full timing test.
Keep raw arithmetic and emulator output under ignored
`local/experiments/E197/`.

```sh
python3 experiments/E197-four-two-preactivation-roof-hop/scout.py check
python3 experiments/E197-four-two-preactivation-roof-hop/scout.py screen
python3 experiments/E197-four-two-preactivation-roof-hop/scout.py replay
```
