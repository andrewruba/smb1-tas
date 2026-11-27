# E100 — Use the running jump from the upper 1-2 seam

R000 enters the World 4 pipe on 3766 and starts playable 4-1 on 3981.
The measured E011 loading phase puts the conditional earlier pipe gate
at 3758. Verify the actual next section and calibrated displayed axe
from power-on for any time-saving candidate.

E099 reaches its upper support at Y48 on 3572. Its fresh A on 3573
has cached horizontal speed 1 and bumps the ceiling on 3578. It later
reaches Y32, drops into the warp room and loads the correct mapping on
3718, but misses the earlier World 4 pipe alignment. If the first Y48
support preserves cached running speed, `ProcJumping` can choose a higher
vertical profile for the next A. The game may clear actual X speed
during `ImpedePlayerMove` while retaining that cached byte.

Branch after 3540 of E075's upper-lift run-off at X2600.4375/Y128
and raw speed 40. The archived E075 long jump from 3545 is near Y49
at first wall contact. A three-update airborne brake may let the right
foot sample the wall before the side probe stops the jump. Observe the
new support and cache before defining its fresh-jump continuation.

Hold Right+B through 3580, with A from 3542–3550 for 23–29 updates.
Try the unbraked schedule and each three- or four-update Left+B brake
beginning 3562–3566, preserving any scheduled A. This gives 693 histories
and the ordinary baseline and restore controls. Use the pinned PRG0 ROM,
controller inputs only, and read-only gameplay observations. Preserve the
power-on prefix, movie commands, and controller 2.

```sh
python3 experiments/E100-one-two-running-roof-hop/support.py
```

Raw observations are under ignored `local/experiments/E100/`.

## Results

Pending. [Selected measurements](results.csv).
