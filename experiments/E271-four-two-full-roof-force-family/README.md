# E271 · Carry the complete measured 4-2 force family to the roof edge

E122 enters the correct World 8 pipe on 7711 and starts playable 8-1
on 7933. A 7710 entry can catch the preceding timing interval if the
loading phase holds. E266 checked every E131 roof release from the
late E122 preparation. Its best relaxed return was X813.75 on the
deadline, 13/16 pixel east of the X812.9375 pipe limit. E132 verified
additional earlier input histories that arrive on the roof at the
same position, with different stored acceleration phases. It tried
only twelve preselected steering schedules from those histories.

## Starting state and search bounds

Read the 76 measured force and running-timer pairs in E132 at 7620.
Verify the exact movie and native trace hashes, the original
position X942.0625/Y32 with raw and cached speed 40, the loaded warp
control and camera X770, the falling gravity and the vertical phase.
Retain one exact controller prefix per distinct horizontal and
vertical state. Use every E131 direction and B combination from
7621 through first roof release, with no new A. Merge exact states
on the same frame. Keep roots that can reach the edge by 7632 at
cap and cap the ground comparison at 40 million modeled steps or
one million retained ground states in one frame.

At first roof release use the checked E145 collision order and E266
return bounds. Allow every independent horizontal combination until
Y56, then sustained Left through the first Y128 right-pipe support,
ending by 7662. Keep roof relands outside the search. The additional
positive-speed braking bound is safe only in cohorts whose relaxed
right-wall reset already misses X812.9375. Confirm the wall-reset
calculation separately for each cohort using the loaded terrain and
exact fall phase. Prioritize 7631, 7630, 7632, 7629, 7628, 7627 and
7626 under a combined 90-million-advance and one-million-live-state
ceiling. Record fully tested and interrupted cohorts. The decision
threshold is a possible X812.9375 by 7710, using the same relaxed
two-unit return as E266. An approaching pose does not by itself
measure an earlier transition.

If a support qualifies, export its exact E132 prefix and branch
inputs for stock original-start replay. Then try the actual left
return and Down to the intended World 8 destination. Score playable
8-1 and verify the calibrated displayed axe if the split advances.
Keep bulk observations in ignored `local/experiments/E271/`.

## Result

The 912 measured rows at 7620 reproduce all 76 phase roots. The
same arithmetic replays 39 adjacent original-start FCEUX updates
from E132's leading route, in addition to the earlier 28 clean and
six contact checks. The grounded comparison completes **19,930,952**
advances and generates **1,795,308** distinct first-release states.

All seven release cohorts, 7626 through 7632, complete their corner
comparison in **39,217,580** modeled advances. The right-wall reset
bound permits the tighter braking cut for 7628 onward. On 7628 the
optimistic right-wall route reaches at best X813, one sixteenth east
of the mouth cutoff. No branch survives to a right-pipe support with
a deadline projection at or west of X812.9375. No new movie earns an
emulator replay or downstream timing attempt. The comparison covers
the 76 measured phases, no fresh roof jump, no relanding, and the
stated below-corner steering.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E271-four-two-full-roof-force-family/phases.py check
python3 -B experiments/E271-four-two-full-roof-force-family/phases.py screen
diff -u experiments/E271-four-two-full-roof-force-family/evidence.json \
  local/experiments/E271/cohorts.json
```
