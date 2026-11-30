# E369 · Check first jumps from the early 4-2 tall pipe against the live plant

E311 reaches the correct source pipe on 7161, the World 8 pipe on
7711 and playable 8-1 on 7933. Use the existing ordinary source
approach screen of X1336.625, raw speed 40 and 132 integer camera
pixels on 7152. A useful controller path then needs actual correct
47/0 source entry by 7160, World 8 entry by 7710 and playable 8-1
by 7912. Score any full run at the calibrated displayed axe in
pinned original-start FCEUX.

## Current state and collision hypothesis

Use E327's pinned original-start [early body foothold](../E327-four-two-earlier-tall-pipe-body/candidates/early-body.fm2)
and [under-plant release](../E327-four-two-earlier-tall-pipe-body/candidates/under-plant.fm2).
Their frame-7100 motion is identical at X1247.375/Y80, camera
X1130, raw speed 0, force 20 and side timer 16. E367 completed
the no-A east run-off comparison and exhausted its joint pace and
camera condition by 7116. Its unrestricted jump comparison stopped
at the 7110 layer limit while granting plant clearance.

The slot-1 Piranha begins at X1256/Y72. Its small-Mario opponent's
collision box is formed during player control before the terrain
checks can push him sideways or snap him to a support. The plant
forms its box before its own movement. The pinned under-plant
samples keep a box at Y86–92 through 7112 even though the stored
plant Y first moves on 7112. Small Mario touching that box while
airborne can lose the route before the movement model's frontier
fills. Compare the actual parity and box order before screening a
new path.

## Bounded comparison

1. Verify the original-start receipts and the exact E367 movement
   controls. Confirm both incoming coordinates for the player box,
   including terrain corrections, against the actual box bytes
   in the saved traces. For the plant, inspect `RunNormalEnemies`,
   `MovePiranhaPlant`, `PlayerEnemyCollision`, `BoundingBoxCore`
   and `SprObjectCollisionCore` in pinned PRG0. Validate the pre-move
   position, its inclusive bounding edges and camera conversion,
   offscreen mask and even internal frame parity. Check archived
   east-side E327 release trials against the same contact predicate,
   including their first frame of death. Check the root timers
   and the entire compared plant window through 7132.
   Use an exclusion only on a validated frame and pose with an
   unambiguous stock, on-screen small-Mario contact. If box order,
   plant phase or the player's offscreen state is uncertain, leave
   that path live in the model. Ignore plant collisions after the
   checked window and allow any other enemy interaction to require
   an independent replay.
2. Rebuild the grounded Y80 no-A prefixes before the first run-off
   with all E367 effective masks, using its joint position and
   camera bounds. Reproduce the completed prefix counts. From every
   distinct prefix, branch on each first fresh A on 7101–7116.
   Keep exact simultaneous directions and all effective B choices.
   Explore all independent airborne direction and A choices during
   the first three updates of the jump. Count actual dead, uncertain
   and surviving modeled states by launch date, separating exact
   plant rejection from terrain and ordinary pace rejections.
   Use at most 12 million modeled moves and 450,000 states per date
   layer for this first comparison. Report any unprocessed date
   or truncated layer.
3. For first-jump survivors, extend the retained exact states with
   E367's ordinary dry movement and joint bound through 7152.
   Evaluate dates separately so a wide layer in one date does not
   discard later first jumps. Allow up to 24 million additional
   moves and 450,000 states per date layer. Preserve exact motion,
   camera, held A and state-dependent contact in merges. Use the
   checked plant gate through 7132. Count and report terrain outside
   the loaded ordinary model, unsupported mutable contacts and
   any truncated cohort explicitly. A surviving early jump is a
   modeled prefix until actual controller replay.
4. Compare up to four distinct useful modeled paths with the exact
   native controller inputs and one direct/restored E327 control.
   Cap the native comparison at 12,000 advances through 7152.
   If there is a qualifying 7152 state, allow up to 12 fixed
   ordinary source-entry continuations through playable 8-1, using
   the E311 source approach and Down dates 7158–7160. Use at most
   22,000 additional native advances. Pin one useful changed movie
   or qualifying split from the original start in FCEUX. An earlier
   comparable playable split earns one complete original-start
   calibrated axe replay. Preserve both ports and all original
   commands except the defined controller 1 mask changes. Keep
   bulk output under ignored `local/experiments/E369/`.

## Result

The collision predicate matches **32 original-start FCEUX box
pairs** and **176 archived native updates** from E327's 48 east-side
jump trials. It predicts the first fatal contact in all 48, on
the same frame as playback. The player box uses X and Y before
the terrain checks. The plant box uses its previous Y, including
on 7112 when its recorded position descends one pixel after the
box is set. It checks player contact on odd movie updates, when
the internal frame counter is even. The plant's first descending
move is independent of Mario's proximity because its previous
vertical direction is upward.

The grounded preparation reproduces E367's **3,804,000** checks
and every retained layer. The 16 first-jump cohorts complete
**5,436,864** movement checks. All reach an empty layer within
three updates of launch. Neither a state nor a move cap
interrupts the comparison. There are no unclassified box cases
or unsupported terrain contacts in those updates.

| First fresh A | Outcome within three updates |
| --- | --- |
| 7101–7108 | Every path still in the approach screen hits the plant on the first eligible overlap update. |
| 7109–7114 | The plant, forward pace and camera conditions together exhaust these cohorts. |
| 7115–7116 | Forward pace removes every remaining path before there is a useful plant comparison. |

The plant predicate rejects 1,199,040 modeled moves across the
complete comparison. No survivor earns continuation, and no new
controller history is replayed. This covers the exact E327
small-Mario foothold with ordinary dry movement and the checked
Y80 preparation. A different position or plant phase at the
foothold would need its own comparison.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
mkdir -p local/experiments/E369
python3 -B experiments/E369-four-two-first-tall-pipe-jump/plant.py search \
  > local/experiments/E369/search.json
python3 -B experiments/E369-four-two-first-tall-pipe-jump/plant.py report \
  | diff -u experiments/E369-four-two-first-tall-pipe-jump/evidence.json -
```
