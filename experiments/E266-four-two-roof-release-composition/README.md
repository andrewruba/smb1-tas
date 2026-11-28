# E266 · Join earlier 4-2 roof departures to the corner contact model

Use E122's pinned World 8 route through the correct source pipe on 7161
and warp-room control on 7236. It enters the World 8 pipe on 7711 and
playable 8-1 starts on 7933. A correct pipe latch on 7710 could catch
the measured earlier interval and start playable 8-1 on 7912. Time any
actual earlier playable split and verify the displayed axe from power-on
before counting a full-run gain.

## Starting state and search bounds

Start at the E122 warp activation on 7596, X882.0625/Y32, raw speed 40,
stored force 72 and camera X770. Reproduce the exact E131 grounded
no-jump releases through 7632, at most 40 million grounded advances,
before applying the validated E145 roof-corner step. E131 rejects all
contacts during its seven fall policies. E145 grants independent
horizontal masks and the real invalid-foot and side responses but uses
only the 912 recorded E132 releases. A different release can change
the force and movement on the short interval where a westward foot
correction is possible.

Compose the two searches over the E131 release states. Merge only
identical movement and collision states on the same frame. Allow all four
E145 horizontal masks until the Y56 side clearance, then the inherited
E145 Left-to-support continuation, through 7662. Stop at roof reland.
Use a documented admissible position filter if needed and record covered
release classes, expansion count, and any interrupted scope. Cap the
first pass at one million retained corner states in any frame and 60
million modeled corner advances. Preserve the verified E122 and E118
clean/contact model comparisons. Prioritize release intervals with
enough remaining time to reach X812.9375 on 7710 under the generous
two-raw-units-per-update return projection. Slow roof relands, fresh
roof jumps, and the extra E132 upstream force lineages are outside this
comparison.

Replay a strongest new clean/contact state in pinned FCEUX if it improves
the archived comparator or qualifies for an earlier pipe. Keep model
output and full traces under ignored `local/experiments/E266/`. A model
landing or projected return alone does not measure a playable gain.
