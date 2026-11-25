# E016 — Synchronize Mario and a useful Bill without fireworks

A new input-only setup completes the Bullet Bill glitch at **335 with no
fireworks**, and skips the castle walk. Pinned FCEUX confirms that 8-3 starts at
**13,185**: **147 frames earlier than E015's alternate route, but 63 frames later
than R000**. This fixes the fireworks ending. It still deliberately waits for
the Bill and does not achieve the requested rendezvous at Mario's fastest pace.

| Route | Lower right flight | Bill stomp | Pole entry | Clock / fireworks | 8-3 ready | Frames later than R000 |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| R000 | 12,225 | 12,471 | 12,475 | 338 / none | 13,122 | 0 |
| E015 alternate | 12,275 | 12,521 | 12,525 | 336 / six | 13,332 | 210 |
| E016 synchronized | 12,290 | 12,537 | 12,541 | 335 / none | 13,185 | 63 |
| E016 direct control | — | — | 12,374 | 342 / none | 13,185 | 63 |
| E016 half-pixel lead | 12,225 | 12,473 | 12,477 | 338 / none | 13,122 | 0 |

The direct control reaches the flagpole 101 frames earlier than R000 but pays
the ordinary flag and castle-walk costs. That explains why removing the wait
without preserving the Bill glitch does not improve the next-level start.

The synchronized route changes Goomba slot occupancy to shift the actual shot,
repairs the wall approach, then times a fresh jump to meet the Bill in the 335
window. It includes 26 neutral frames after the tall column and explicit
braking/repositioning; it is not a faster natural rendezvous. The retained movie
is section-valid; its inherited later 8-3 inputs die at 13,285. No record promoted.

## Evidence and reusable findings

- [Synchronized ending](synchronized-ending/README.md): actual shot at 12,290,
  collision at 12,537, full Bill skip at 12,541, and quantified waiting.
- [Direct pace control](pace-control/README.md): a fresh jump from the first
  column replaces much of the old stair alignment, revealing the faster approach.
- [Earlier cannon history](upstream/README.md): new input-driven slot/timer states
  reach the final approach within 0.125 pixels of R000. A transient lower shot
  frees slot 1 but resets its cooldown too early; preserving Goomba 1 avoids that
  reset and yields a lower-shot tie, with the paratroopa in slot 3.
- [Earlier contact control](pole-window/README.md): a two-frame-earlier stomp
  reaches the pole one frame earlier but loses the castle-walk skip. Scoring
  direct ending-engine entry alone would incorrectly label it successful.
- [Projectile phase continuation](phase-lead/README.md): targeted repair of the
  half-pixel-leading Bill from E013 now completes the entire game in 17,868
  frames, a FCEUX-verified tie. The projectile lead survives the repaired stairs;
  the ending and frame rule absorb it in the tested continuations.
- [Independent FCEUX evidence](verification/README.md) and
  [source-backed timing constraints](TARGETS.md).

The source explains a major constraint: a normal rightward lower Bill cannot
start until Mario is far enough beyond the cannon, and then travels 1.5 pixels
per frame versus Mario's 2.5. An earlier free slot or zero cooldown must coincide
with a valid rightward shot; either one alone is insufficient. This bounds the
ordinary cannon mechanism, not every possible input-driven glitch.

The completed episode contains **10,140 explicit entries**, **9,849
distinct exported movies**, and **33 harness runs**. Entries include configured
controls and repeated horizons; automatic restoration and read-only observation
replays are excluded. There were no adaptive search expansions. All finite
configs reproduce and no-op/restored-baseline checks pass.

| Research arm | Explicit entries | Result |
| --- | ---: | --- |
| Direct pace control | 1,425 | Earlier ordinary pole; next level 63 frames later |
| Synchronized ending | 2,192 | Valid no-fireworks Bill skip; next level 63 later |
| Earlier history | 4,713 | Changed slots/timers; no earlier accepted lower shot |
| Contact window | 844 | Earlier stomp loses the castle-walk skip |
| Half-pixel lead | 966 | Repaired and independently verified full-run tie |

The shared harness, ROM, emulator and promoted records remain unchanged.
Compact outcomes are in [results.csv](results.csv); the final exact trial count,
source revisions, hashes and controls are in [run-summary.json](run-summary.json).
Full trial dumps stay in ignored `local/experiments/E016/`. Each arm's generator
reconstructs its finite config; retained FM2 movies replay from original start.

## Plan before execution

The user asks for an input-driven setup that makes the Bill arrive with Mario
and retains the Bill flagpole glitch on a timer digit without fireworks. Parent
R000; the verified E015 full-run tie and retained slot/cannon states are optional
starting points. Only controller inputs change. Shared harness, timing tools,
ROM, emulator and promoted records remain unchanged; unrestricted directions
remain permitted. Read-only experiment-specific observations are allowed.

R000's useful lower rightward Bill starts12225, Bill-assisted ending starts12475
with clock338/no fireworks, correct8-3 readiness is13122, and calibrated full
finish is17868. E015's alternate slot-0 route has lower right flight12275,
ending12525 at336/six fireworks, and8-3 readiness13332. Those are measured
references, not proof that either route is locally optimal.

### Coupled questions

1. Establish a fast Mario approach control without deliberate Bill alignment.
   Removing the old wait may break later jumps; repair those before measuring
   the earliest reached pole and actual next-section readiness. This estimates
   what Bill arrival time would match a faster Mario route and provides a fair
   ordinary-ending control rather than reusing a route that already waited.
2. Change cannon sampling/slot occupancy earlier than the repeated E015 final
   approach grids. In particular, inherited cooldowns and transient occupied
   slots may change the useful shot without delaying Mario. Inspect source and
   actual traces before choosing each finite input family. Do not repeat the
   known piranha-delay cancellation without changing its downstream cause.
3. Change the Bill shot and Mario's following route together to land within a
   no-fireworks timer window. A deliberately shifted shot can be a diagnostic
   improvement over E015's late six-firework route without being a new record.
   Retain newly useful slot/cooldown histories and repair their continuation.

### Metrics and bounds

Primary improvement objective: correct8-3 readiness before13122, preserving the
Bill-assisted castle-walk skip and avoiding fireworks. Separately report any
complete no-fireworks synchronized setup that improves the E015 diagnostic,
without confusing it with a gain over R000. Earlier spawn alone is insufficient:
observe accepted direction, projectile Y/fraction, Mario contact, direct ending
state, skipped castle walk, gameplay timer digit, fireworks and readiness.
Quantify waiting against the measured approach control, rather than assuming
all slow movement or walljumps are removable idle time.

Bound this episode to20,000 explicit controller entries, including configured
controls and repeated horizons. No new adaptive beam engine is planned. Each
arm must write its concrete parameters, seeds, branch, horizon and finite count
before running its batch. Use short diagnostic horizons to retain setup states,
then extend the best few through the full8-3 readiness predicate. Require no-op
and restored-baseline controls, exact hashes, and independent original-start
FCEUX verification for decisive results. Full original-start calibrated timing
is required before promoting a record. Bound conclusions to the actual inputs.

Initial ownership: `pace-control/`, `upstream/`, and `synchronized-ending/` are
separate research arms; root owns integration, independent verification and the
final catalog. Full dumps remain in ignored `local/experiments/E016/`. Commit
meaningful milestones and final outcomes, regenerate progress, and publish the
completed work to main under the established workflow.


## What remains unsolved

The requested faster rendezvous is not yet achieved. Fireworks can now be
avoided, and a fractional projectile lead can survive a complete run. The
remaining coupled objective is an earlier useful lower shot (or another valid
mechanism), matching Mario's bounce height, castle-walk skip and an earlier
8-3 frame-rule boundary. Keep the retained near-full-speed slot-3 histories and
the completed half-pixel route as starting points; do not treat a free slot,
an earlier flag contact, or direct engine5 alone as a successful time save.
The bounds here do not prove that a faster setup is impossible.
