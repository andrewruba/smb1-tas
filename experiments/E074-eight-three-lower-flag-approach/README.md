# E074 · Approach the 8-3 flag below the final floating step

## Hypothesis and objective

Parent R000 reaches playable 8-4 on 15223. On the ordinary
ending path the previous boundary requires the six-interval
timer by 14929, ten updates earlier than the observed 14939.
The next section and the calibrated displayed finish are the
scores. A faster flag contact is an intermediate result.

The ordinary flag grab at 14489 preserves clock 244. The E028
base clip skips the slide, but triggers three fireworks on
clock 243 and starts 8-4 on 15265. The public comparison also
identifies high 242 with the familiar base clip as a tie of
the 244 route. A same-frame short slide at clock 244 could
pay for the earlier boundary if the actual castle walk
preserves the improvement.
[Existing route comparison](https://www.speedrun.com/smb1/forums/det45)

Instead of jumping from the penultimate Y80 support to the
top Y48 platform, run under the final floating step at X3264–
3295. The underside is Y96, and small Mario's head samples
Y+18. Walking off the previous support keeps the head beneath
that corner while gravity begins taking Mario toward the
floor starting at X3328. This should permit a new approach
from normal grounded Y176 well before the flag. The direct
ascending contact is a different use of the flag geometry.
An upward foot sample can bypass the base landing branch,
and a same-frame shaft grab at Y162–167 should allow the
engine-5 transition without waiting for the flag to descend.
The target poses and their timing remain to be measured.

The source routines are `BlockBufferCollision`,
`PlayerBGCollision`, `HandleClimbing`, `FlagpoleRoutine`,
`RunGameTimer` and `RunStarFlagObj`. At relevant height the right
side checks X+13/Y+24. Shaft contact is horizontally at integer
Mario X3414–3417. A sample at Y168 or lower on screen can
instead touch the base. The exact NMI/logic order matters:
the game runs the background/player and flag handling before
`RunGameTimer`, which skips engines below 8. Therefore a
qualifying grab on 14490 could preserve clock 244. This is a
source prediction. E028's existing trace stays in normal
control on that update and rolls to 243.

## Fixed search and verification

Branch from the full original-start R000 movie after 14414 at
X3227.9375/Y80, grounded, speed 40, coming onto the lower
support. Replace the previous climb with Right+B through
14498, except for the following alternatives near the flag:

- One uninterrupted run as the lowered-path comparison.
- A fresh jump on 14483–14489 for 1, 2, 4 or 8 updates.
- For each jump, the uninterrupted steering control or one
  Left+B or Left+Right+B interval beginning 14484–14487 and
  lasting one or two updates. Keep A across that interval
  where the selected A hold overlaps it.

There are 477 changed histories and two controls, at most
438,808 native updates and 14,340 context snapshots. Play the
original later rows through 15300. Record lower-floor support,
first flag grab, an immediate engine-5 grab with clock244,
castle timer setup and first correct playable 8-4. Verify every
candidate for an earlier section in pinned FCEUX from the
original start. A revised route must still complete the full
game with an earlier calibrated display before any promotion.

```sh
python3 experiments/E074-eight-three-lower-flag-approach/lower.py
python3 scripts/try_inputs_v3.py --config local/experiments/E074/generated/lower-route.json \
  --out local/experiments/E074/lower-route-001
```

The [definition](definition.json) pins the original movie, prior
observations, source, generated input set and toolchain.
Large traces and unselected movies remain in ignored local output.
