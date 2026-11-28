# E212 · Track camera progress through the whole 8-4 water-pipe turn

R000 latches the water pipe on 16549 and reaches playable
water on 16719. Look for the actual 2/0 pipe entry by 16548
and the comparable water control state by 16718. Confirm an
earlier displayed axe than 17,868, along with the ending,
from power-on in pinned FCEUX before promoting a run.

## Starting observation and hypothesis

Branch from the original R000 input after 16459, before
the outbound pipe jump. Pinned E025 playback gives
X3348.25/Y128 at raw 40, with camera X3236 and destination
101/1. `ScrollHandler` uses the saved positive integer X
change and previous relative position, while `ParseRow0e`
selects water at the appropriate camera and parser phase.
E106 replayed actual gains at the same X3455 boundary and
E133 did so in the air. E198 measured loaded ground as
early as 16505 off the east lip, with direction restricted
before water selection. E173's separate fixed arcs stop at
16532 and score a projected pipe return. E039 jointly varied
all inputs, ranking camera distance and return progress in
separate phases. Its best actual entry ties R000. The
published independent [N12 search](https://raw.githubusercontent.com/mrwatts88/smb1-tas/main/docs/experiments/N12-w84r3-clocked-bound.md)
also identifies the need to keep paths where the camera
advances without a higher maximum Mario X.

Rank the two legs of the turn together by the best possible
leftward position after covering the camera distance that
is still owed. Generate a finite ranking table keyed by
remaining updates, missing camera pixels, signed movement
speed and X subpixel. Grant any raw change from -2 to +2,
the 24-speed cap step and low-speed skid changes where
applicable. Credit every positive integer step even when
the real game would suppress or reduce it. Repeated steps
over the same pixel are eligible. This table is a ranking
heuristic. It omits terrain and object interactions and
never rules out a native state. Remaining heights and the
order of native jump, camera and pipe checks are measured
in the emulator.

## Bounded native comparison

Use the pinned nesl runner with stock game and the exact
R000 prefix. Try all 32 combinations of A, B, Down, Left
and Right on each retained update through 16550. Width 384,
with up to 24 places for each of twelve movement phases,
bounds the run to 1,118,208 expansions. Use same-layer
full RAM equality and exact controller-relevant buckets
only as beam pruning. Give distinct phase slots to actual
camera gains that did not extend the previous furthest X,
including a loaded group. The actual destination, saved
camera, and actual ground or air state drive the phases.

Protect R000 and six exact measured controller prefixes
that share the branch. They include the E198 far-lip drop
pair, grounded and airborne recrosses, the short-hop
position leader, and E120's near-timed return. Verify each
restoration from the fixed start and R000's actual 16549 /
16719 control. The checked phase ranking uses the actual
real-camera gap to 3345 until 2/0 appears. Read the game
state for all entry checks, including the two foot tiles
through the actual pipe latch, instead of treating the
heuristic X alignment as an entry.

Continue up to 32 actual 2/0 entries through 16730,
prioritizing the earliest frame and retaining distinct
entry positions and motion. Observe world 7, level 3, mode
1, task 3, engine 8, water area 0, and destination 2/0.
Preserve controller 2, commands, and simultaneous inputs.
The ordinary bounded harness is reused for subsequent
qualifying fixed input repair. This initial adaptive pass
needs a worker with full-state branching and a per-layer
rank, neither available in the fixed-input harness.

```sh
python3 experiments/E212-eight-four-camera-return/search.py --check
python3 experiments/E212-eight-four-camera-return/search.py --run
```

Bulk intermediate output stays under `local/experiments/E212/`.

## Verified result

The comparison finishes every layer with 1,090,560 native
controller expansions. The seven repeated controls match all
271 updates each. There are 394 generated entry branches
with destination 2/0, counting equivalent controller branches.
The 21 distinct selected continuations start water on either
16719 (four) or 16720 (seventeen). The first real latch is
still 16549. No generated branch marked with additional
camera movement below its previous peak reaches a latch in
the defined window.

On 16522 the best-ranked recross is grounded at
X3453.25/Y128 with raw speed -7, camera 3345 and peak integer
X3455. This position, speed and acceleration force reproduce
the corresponding E106 observations. On the earlier 16548
deadline, the best-ranked overall native position ties the
stock X3407.375/Y80. The fixed beam is an input comparison
with pruning, and different approach histories may offer
different poses.

The [alternate entry](candidates/alternate-entry-tie.fm2)
latches at X3404.9375/Y80, 1/16 pixel farther east than the
stock entry on 16549. Original-start pinned FCEUX independently
verifies entry on 16549, playable water on 16719, displayed
axe on 17,868 and full ending on 18,757. The three axe images
match the E001 calibration byte for byte.
[Compact evidence](evidence.json)

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 scripts/measure_timing.py --limit 19000 \
  --movie experiments/E212-eight-four-camera-return/candidates/alternate-entry-tie.fm2 \
  --out local/experiments/E212/fceux-entry-new
python3 experiments/E212-eight-four-camera-return/catalog.py \
  | diff -u experiments/E212-eight-four-camera-return/evidence.json -
```
