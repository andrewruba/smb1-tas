# E029 — Facing-dependent projectiles and multi-target collisions

Controller-only discovery using existing legitimate Fire Mario research prefixes.
R000 remains the 17,868-frame warps benchmark. These prefixes descend from the
HappyLee/Mars608 warpless movie 3728M, credited in E021; they are research setups,
not competitive R000 routes or a new power-up acquisition claim.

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

All bulk traces and movies stay in ignored `local/experiments/E029/`. Retain
selected movies, source attribution and compact evidence here. No trials have
run at this definition stage.
