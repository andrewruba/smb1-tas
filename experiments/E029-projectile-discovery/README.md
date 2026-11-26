# E029 — Facing-dependent projectiles and multi-target collisions

Controller-only discovery using existing legitimate Fire Mario research prefixes.
R000 remains the 17,868-frame warps benchmark. These prefixes descend from the
HappyLee/Mars608 warpless movie 3728M, credited in E021; they are research setups,
not competitive R000 routes or a new power-up acquisition claim.

**Result:** two unusual leftward projectile speeds are confirmed from original
start in pinned FCEUX, including the exact table-index instructions and subsequent
motion. Bowser follow-ups did not produce two damage points from one projectile.
No faster Mario/camera motion or R000 timing improvement is claimed. Status is
`no_gain`; the reusable mechanics and complete selected movies are retained.

## Source facts and hypotheses

The verified source loads fireball speed from a two-entry table indexed by
facing minus one (`prg.asm:5195–5222`). Facing 3 reads opcode byte $86
(signed -122, or -7.625 pixels/frame); facing 0 wraps to index 255 and reads
$a9 (signed -87, or -5.4375 pixels/frame). Ordinary speeds are +4/-4.
Throwing needs Fire Mario, a fresh B edge, a free selected slot, no crouch,
Y-high 1, and a non-climbing state. Ground directions can update facing before
throwing; airborne steering generally cannot. A jump can change that ordering.

E021's original-start verified 5-2 movie has Fire Mario and facing 0 after
placement at 35635; he falls from 35636 and lands at 35672. This supplies a real
controller-created state without modifying RAM. We test whether the predicted
projectiles actually spawn, travel, collide, and persist, including ordinary
direction and crouch controls. Unusual projectile speed is not Mario speed.

The fireball/enemy collision loop checks explosion only on entry, then visits
slots 4 through 0 even after a hit (`10226–10283`). Bowser's duplicate can resolve
to the same HP byte (`10292–10313`). Actual multiple damage/targets require a
reachable overlap; source alone does not establish one.

## Initial exact families and bounds

Overall initial ceiling 128 explicit entries, then at most 256 separately
defined follow-ups for observed mechanisms. No beam search. New families need
exact pretrial definitions and commits. Preserve both controller streams,
original reset, and simultaneous directions; full savestate restoration only.

`generate.py` pins each parent and writes three configs:

- **Ground firing:** E021 `five-two/candidates/gap-landing.fm2`, branch 35672,
  horizon 35710. One unchanged control; six variants release all buttons on
  35673, then B, RB, LB, LRB, LRB+A, or Down+B on 35674, neutral afterward.
  Seven entries. The branch is grounded X1537.25/Y176, speed24, facing0,
  size0/status2. Compare accepted shots, selected index, actual movement and
  disappearance. Down+B is the crouching control; LRB+A tests update order.
- **Air firing:** same parent, branch 35635, horizon 35675. One unchanged
  control; four variants release all buttons on 35636, then B, RB, LRB, or
  B+A on 35637, neutral afterward. Five entries. The prefix begins attached
  facing0; normal collision releases it on the next frame. This is tested,
  not assumed to force successful throwing. Include inherited shots in analysis.
- **Bowser reconnaissance:** unchanged published warpless parent used by E021,
  branch 66900 through 67130, one configured noop. This is one observation
  entry, zero changed movies. Read both fireball slots, enemy flags/positions,
  HP and ending state before defining any additional input family.

The two firing families total 12 explicit entries, ten changed policies and
two inherited controls. The separate Bowser observation has one unchanged entry.
Automatic direct/restored controls are additional. Each movie is replayed from
its original start before the complete branch state is saved.

## Tools, scoring and verification

The shared harness supplies config validation, mask parsing and exact FM2 export.
The local runner records full after-frame CPU RAM because fireball state,
coordinates, HP and per-slot collision observations are absent from its normal
watch list. This diagnostic RAM is not itself an emulator savestate. Native
controls compare complete recorded RAM sequences after full-state restoration.
ROM/native hashes are pinned in the runner and each manifest.

Score actual unusual behavior first, then surviving displacement or enemy/HP
changes and setup-to-payoff cost. Keep slower useful states. Any promising
mechanism receives original-start pinned FCEUX replay and instruction hooks.
No timing claim is made from the external research movie, and no R000 record
promotion is possible without a repaired original-start competitive full run.

All bulk traces and movies stay in ignored `local/experiments/E029/`. The initial
definitions above were committed before execution; the completed results follow.

## Completed firing results

Grounded at35672, release buttons for one frame, then use these inputs on35674:

| Input | Facing at spawn | Actual projectile X step | Result |
| --- | ---: | ---: | --- |
| B |0|−5.4375px/frame|Table index255 reads `$a9`; explodes35688, clears35695|
| Right+B |1|+4px/frame|Normal index0 reads `$40`; clears35690|
| Left+B |2|−4px/frame|Normal index1 reads `$c0`; explodes35693, clears35700|
| Left+Right+B |3|−7.625px/frame|Index2 reads `$86`; explodes35684, clears35691|
| Left+Right+B+A |0|−5.4375px/frame|Jump ordering retains old facing for the shot|
| Down+B |0|No shot|Crouching prevents the throw|

The first, second and fourth rows each have39 consecutive after-frame full-RAM
matches between native and FCEUX. Read-only hooks confirm the index and stored
speed. While active, measured fractional X steps are exactly the table values
above:13,15 and9 consecutive steps respectively, not just inferred from a speed
byte. The leftward shots enter ordinary explosion states near the terrain at
X1460–1462. There is no enemy-hit hook in these ground trials. Faster projectiles
do not transfer speed to Mario, and the different movement masks make endpoint
Mario comparisons unsuitable as evidence of a projectile-induced gain.

The air family also spawns facing0 shots with all four tested fresh-B masks.
Importantly, the inherited movie already throws such a shot at35636. Our variants
delay that birth to35637; they do not establish a previously impossible shot.
The air results and the grounded jump/crouch/ordinary-left controls are native
evidence, not additional independently replayed cases.

## Bowser geometry and bounded negative result

The unchanged observation located Bowser's two collision objects and a normal
one-HP hit. [BOWSER.md](BOWSER.md) defines68 single-pulse entries. Clearing B after
the throw also removes the running input: by67006 the representative is at
X4524.625 with speed24 instead of baselineX4529.75/speed40. That changes Bowser
loading and the meeting geometry. Those misses alone do not isolate the hit loop.

[BOWSER_HOLD.md](BOWSER_HOLD.md) therefore defines42 separate entries which keep
B held after the fresh shot. Only`hold-66977` hits, once at67044, HP5→4. It has
one shot instead of the inherited three shots during this branch. Original-start
FCEUX confirms all182 frames66949–67130, with exactly one enemy-hit call and one
HP decrement. The projectile hits Bowser's left object before reaching the seam.

Nearby shots66974/66976/66978 reach the seam horizontally while vertically below
both objects. [BOWSER_HEIGHT.md](BOWSER_HEIGHT.md) defines57 jump-height/shot-phase
continuations. Only height28/shot66977 and repeated height32/shot66977 hit, both
once at67044. There is no two-HP event in the tested families. This is a bounded
negative, not proof that the source-permitted same-loop double hit is impossible.
Reopen for a concrete projectile/box overlap or a competitive Fire Mario route,
not another unfocused timing expansion.

## Counts, provenance and retained movies

180 explicit entries =123 initial +57 conditional. This includes controls,
repeated histories, and the one unchanged Bowser observation. There are168 unique
full movies, plus12 automatic direct/restored control executions across six
families. Four original-start FCEUX replays match all2048 CPU RAM bytes on299
captured frames. No native restored state is substituted for the independent
original-start replay.

- [Facing0 left shot](candidates/facing0-left.fm2)
- [Facing3 left shot](candidates/facing3-left.fm2)
- [Ordinary right control](candidates/ordinary-right.fm2)
- [Isolated Bowser hit](candidates/bowser-single-hit.fm2)

The [compact catalog](evidence/catalog.json) contains one entry per configured
trial, exact movie hashes, births/steps/state changes, HP events, source artifacts,
run commit/manifests and decisive FCEUX hooks. [results.csv](results.csv) keeps
timing-saving fields blank because no comparable route gain was measured.
All selected files are complete original-start movies with unvalidated inherited
continuations after their stated diagnostic horizon. Fire Mario acquisition and
its route cost have not been solved for R000.

```sh
python3 experiments/E029-projectile-discovery/catalog.py --write
python3 experiments/E029-projectile-discovery/catalog.py
```
