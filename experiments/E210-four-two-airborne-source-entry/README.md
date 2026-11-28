# E210 · Relax the landing on the final 4-2 pipe approach

R000 finishes in 17,868 displayed frames. E122 enters the correct
source pipe on 7161, enters the World 8 pipe on 7711, and reaches
playable 8-1 on 7933. An earlier source latch during a real replay
can test the 7710 World 8 pipe cutoff and 7912 playable boundary.
The calibrated displayed axe and ending determine full-run timing.

## Starting state and hypothesis

E200 and E204 place the best relaxed clip recovery at X563.25 on
6843 with the required camera separation. Even at running speed
from there, the ordinary route can reach no farther than X1335.75
on frame 7152. The usual grounded approach requires X1336.625
to brake and use Down by 7160. That requirement assumed ordinary
grounded movement in the final approach, excluding a deliberately
retimed flight and landing.

`PlayerCtrlRoutine` accepts effective Down with horizontal
buttons when the update begins airborne. On the ground the
same combination clears the effective directions. `X_Physics`
and the movement routine also choose different friction and caps
in air and on the ground. A different landing time should only
earn native trials if allowing those differences can reach the
mouth with no rightward integer movement on the latch update.

The verified `VerticalPipeEntry` repeatedly calls scrolling
with the saved horizontal integer displacement. The known 47/0
approach enters with zero saved displacement. Allow leftward
integer movement as well as zero in the relaxation. At the
required camera limit, a persistent positive displacement would
take the camera into the later destination during the descent.
The ordinary mouth requires integer X1348–1356 on the latch.

## Bounded arithmetic comparison

Replay no new emulator inputs in the first stage. Read the
archived pinned E122 source entry through 7161 and verify the
horizontal recurrence and output position from 7152 onward.
The comparison starts immediately after update 7152 at raw
and cached speed 40, moving right with running speed set.
Grant all 256 remainder bytes, all four facing values, and
running timers 0–10. These permissions are wider than the
observed late approach. Allow ground/air dispatch and the
pre-physics grounded input filter independently on each update.
Grant the final settling foot contact and sufficient camera
separation. Limit the comparison to 500,000 movement states
per layer and 30 million evaluated transitions.

For each identical movement state keep the greatest forward
displacement. Check each possible effective-Down update
through 7160. The smallest starting X capable of reaching
the mouth in this relaxation is the score. Candidate paths
first earn a separate, fixed native test that must supply the
actual landing and preserve the correct destination through
the descent. New terrain displacement and approaches that
change how the camera is held are outside this comparison.

```sh
python3 experiments/E210-four-two-airborne-source-entry/entry.py check
python3 experiments/E210-four-two-airborne-source-entry/entry.py screen
```

## Result

The movement calculation matched all nine updates in the pinned
E122 control, including the correct 47/0 latch with zero saved
scroll on 7161. The comparison evaluated 10,519,272 distinct
state transitions and stayed below its layer and transition limits.

| Earliest allowed latch frame | Minimum X on 7152 |
| ---: | ---: |
| 7158 | 1341.625 |
| 7159 | 1339.125 |
| 7160 | 1336.625 |

The 7160 threshold equals the earlier ordinary grounded
requirement. Even granting the landing, effective airborne
Down with steering, and arbitrary ground/air transitions, the
E200/E204 projection of X1335.75 is still **7/8 pixel short**.
Earlier frames through 7157 have no qualifying braking state
under the specified starts. These are movement limits for the
ordinary approach with nonpositive saved scroll. A change to
the earlier position or camera setup, or a terrain interaction
that changes horizontal displacement, needs its own measurement.
No new controller movies or emulator replays were required.

```sh
python3 experiments/E210-four-two-airborne-source-entry/entry.py screen \
  | diff -u experiments/E210-four-two-airborne-source-entry/evidence.json -
```
