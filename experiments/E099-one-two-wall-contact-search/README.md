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

All five adaptive runs completed 321,808 controller expansions and 465
control-frame comparisons. The stock-height and R000 prefixes reach
X2688 on 3587. The near-apex prefix reaches it on 3589, and the high-fall
and early-foot prefixes produce no crossing in this search. R000's
prefix supplies the best retained roof approach at X2828/Y64, camera
X2697 and raw speed 40 on 3662. R000 on that frame is X2824.9375 with
camera X2696. The larger forward separation offsets the extra scroll
in the out-and-back distance comparison. The smallest retained
separation is 128, still four pixels above the E098 grounded-warp limit.

The side-pipe scout completed 72 changed histories, with eight at
X2645.4375/Y96 and raw speed 40 on 3558. The movie with a single A on
3547 supplies the next approach. Hold Right+B except for a fresh
Right+B+A jump beginning 3559–3562 with A holds of seven through
twelve updates. Optionally use three Left+B updates starting 3563 or
3564 while keeping any scheduled A. Try no further change, or one
Left+Right update on 3571, 3572 or 3573 and neutral until Right+B
resumes on 3580 or 3584. This gives 504 histories and the usual controls.
Observe grounded Y48 and Y64 separately. The ceiling's head-bump
timing is a hypothesis for the second launch, which can qualify only
with a measured earlier exit and competitive camera progress.

```sh
python3 experiments/E099-one-two-wall-contact-search/lift2.py
```

[Selected measurements](results.csv).

The second-jump grid finds 72 upper supports and no Y64 support or
X2688 crossing. The earliest upper support is on 3572 at
X2676.375/Y48 and raw X speed −1. An E075 archived support at
X2676.1875/Y48 on 3575 has the same raw left speed. Neither fixed
suffix maintains its position at the seam.

Test both supports with the adaptive worker. A fresh A-only jump on
the next update may make the head touch the chamber's low brick ceiling
and cancel upward movement before the right foot samples the shaft wall.
The isolated next-update prediction from the archived support is
X2677.125/Y44 with a one-pixel inward correction. Preserve that A-only
path as a separate observation. Allow all 16 controller actions until
3602 and the same Right+B tail through 3662. The new and archived seed
budgets are 76,800 and 69,120 input expansions respectively.

```sh
python3 experiments/E099-one-two-wall-contact-search/search.py --seed new-upper
python3 experiments/E099-one-two-wall-contact-search/search.py --seed archived-upper
```

The A-only observations reach Y44 still rising and do not produce the
predicted immediate inward correction from either support. The new
earlier Y48 seed does yield a different adaptive continuation. It reaches
X2688.0625/Y32 on 3595, and 156 of the retained 160 paths are grounded
at Y32 on 3662. The fastest is X2806.1875 at raw speed 40 and camera X2676.
The original export chose only Y64 finalists. Repeat this one seed with a
Y32 export of the same observed paths. This is a deterministic repeat
with the same inputs, ranking, and expansion limit during the search.

```sh
python3 experiments/E099-one-two-wall-contact-search/search.py --seed new-upper --attempt 2
```

### Drop from inside the roof

The selected [inside-roof movie](candidates/inside-roof.fm2) is
X2806.1875/Y32, raw speed 40, camera X2676 on 3662. The local block
buffer shows that solid support at sample Y64 ends at X2831. The
ordinary above-roof floor at sample Y32 continues to X2991. This makes
the Y32 route a different departure. A direct fall can leave the
overhead chamber before Mario passes the warp pipes.

After 3662, test direct running off the edge or jumping on 3668–3672
with A holds of one, two, three, five or seven updates. Compare the
Right+B and neutral after-jump tails. Use stock-style Left+Right
braking on 3714, 3716, 3718, 3720 or 3722 followed by Left, with
zero, one or three updates of A at the start of Left. Include the
unbraked reference for each approach. Observe exit height, correct
warp mapping and the first leftward return to Y128 through 3758.
An actual World 4 entry still needs a separate Down continuation.

```sh
python3 experiments/E099-one-two-wall-contact-search/drop.py
```

The drop batch completed 816 changed histories. A [direct run-off](candidates/direct-drop.fm2)
loses Y32 support on 3672 at X2831.1875 and first grounds on the western
edge of the middle pipe at X2901.1875/Y128 on 3700. It loads the correct warp
mapping on 3718 at camera X2816. Mario is still moving right at raw 40
and has left the pipe support by then. Of the 123 activations, five
have a grounded leftward return by 3758. The best is
X2939.4375/Y128 and raw speed −20 on 3745. Even at full running speed
through the remaining 13 updates it stays 46 pixels short at the earlier
pipe-entry deadline. No candidate qualified for a Down-entry continuation.

The inside-roof route and direct drop replay from power-on in pinned
FCEUX 2.8.0. Its tile support extends far enough to cross the wall and
ends early enough to drop into the warp room. On the measured full-speed
line it requires Mario to reach X2946.1875 before the mapping loads. An
earlier setup needs to advance the camera or reduce separation before
this far side of the middle pipe.

In all, the seven distinct adaptive runs executed 441,936 expansions.
The export-only repeat matches its original layer and terminal results.
The three fixed batches add 1,392 changed controller histories. Four
selected original-start FCEUX replays confirm the early lower crossing,
roof approach, interior contact and drop. The [evidence](evidence.json)
includes the selected position and camera rows, all batch hashes and the
ignored traces. Playable 4-1 and the calibrated axe remain unmeasured for
these diagnostic movies.

```sh
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 experiments/E017-acceleration-physics/physics/trace.py --movie experiments/E099-one-two-wall-contact-search/candidates/early-crossing.fm2 --out local/experiments/E099/fceux-crossing-001 --start 3569 --end 3605
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 experiments/E017-acceleration-physics/physics/trace.py --movie experiments/E099-one-two-wall-contact-search/candidates/roof-approach.fm2 --out local/experiments/E099/fceux-roof-001 --start 3569 --end 3662
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 experiments/E017-acceleration-physics/physics/trace.py --movie experiments/E099-one-two-wall-contact-search/candidates/inside-roof.fm2 --out local/experiments/E099/fceux-inside-001 --start 3556 --end 3662
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 experiments/E099-one-two-wall-contact-search/verify_drop.py
```
