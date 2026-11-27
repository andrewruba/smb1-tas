# E099 — Change the first 1-2 wall contact

## Hypothesis and objective

E098 confirmed that separation of 124 pixels lets Mario activate the
warp while still standing on the middle pipe. Its grounded reversal
begins on 3723 and needs to begin by roughly 3717 at comparable X and
speed. R000's earlier World 4 pipe gate is 3758, conditional on the
E011 loading phase. Measure actual playable 4-1 against 3981 and replay
any potential finish improvement from power-on.

E075's low upper-lift run-off can sample the side of the exit wall one
frame before the right foot reaches it. The selected late-braked paths
begin at the same X as R000 just before contact but use different jump
heights. In the verified game listing, the right side probe is X+13
and the right foot is X+12. If a descending foot samples the wall at an
invalid height, `DoFootCheck` can pass leftward movement direction to
`ImpedePlayerMove`, producing an inward step. At Y64 a valid foot
instead creates temporary support for a fresh A press. Mario's head
probe is at X+8. Once he is farther inside, a short jump can hit its
ceiling and resume inward corrections. Watch for both effects in replay.
E075 fixed the first Left+Right pulse and the first release, and E087
branched after grounded contact. Here the controller is varied each
update beginning before those contacts and through their follow-up hops.

## Reproduction and search bounds

Use exact original-start movies from E075 for four different Y and
vertical-speed phases and use R000 as the fifth. Branch after row 3569.
The seed movies and hashes are pinned by `search.py`. All five arrive
near X2672.4375 before the final approach. Preserve movie commands and
controller 2. Use the pinned native core on the unmodified PRG0 game
with read-only observations and full emulator state restoration.

The bounded input harness accepts fixed edits. This experiment uses a
small adaptive worker because choosing the next valid A edge or Left+Right
pulse depends on the wall state reached in the preceding frame. On each
update through 3602, try all 16 combinations of horizontal directions
with A and B. Retain at most 160 states by progress, height, direction
and speed. Protect and replay the inherited path. Exact observed RAM
deduplication and bucket limits make this a heuristic search. Its limit
is 84,480 input expansions per seed (422,400 total).

For every state retained on 3602, continue Right+B through 3662. Record
Mario and camera on 3635 and 3662. Rank grounded roof states by camera
progress and position together, and retain representative separation
phases. Record an earlier crossing and state restoration evidence
independently. A competitive approach must earn a separate original-start
pipe and finish continuation. There is no inference of run time from X alone.

```sh
python3 experiments/E099-one-two-wall-contact-search/search.py --seed high-fall
python3 experiments/E099-one-two-wall-contact-search/search.py --seed near-apex
python3 experiments/E099-one-two-wall-contact-search/search.py --seed stock-height
python3 experiments/E099-one-two-wall-contact-search/search.py --seed early-foot
python3 experiments/E099-one-two-wall-contact-search/search.py --seed r000
```

Exhaustive native output is under ignored `local/experiments/E099/`.

### Side-pipe lip scout

E075's upper-lift run-off is on the chamber floor at X2600.4375/Y128
on 3540. The side-pipe top starts at X2656. Mario can reach its western
edge with the right foot at X+12 while most of his body is still west of
the pipe. R000 first stands at Y96 on this pipe on 3559. A shorter jump
from the earlier floor could ground on 3558, allowing a different second
head contact under the low ceiling. The flight calculation selects a
one-update A press on 3547 as a probe. The solid ceiling in the observed
block buffer means a free-flight arc is only a starting estimate.

Try initial A on 3544–3552, with each hold of one to eight updates. Hold
Right+B on all other rows through 3563, and observe the actual first
grounded Y96 contact, camera, and speed. Branch after 3540 of the verified
run-off movie. The 72 histories and two controls are in `lip.py`. A
viable earlier support earns a separate wall approach.

```sh
python3 experiments/E099-one-two-wall-contact-search/lip.py
```

## Results

Pending. [Selected measurements](results.csv).
