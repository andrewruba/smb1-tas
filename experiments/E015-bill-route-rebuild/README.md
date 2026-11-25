# E015 — Rebuild the earlier Bullet Bill route

The new enemy-slot arrangement now performs the complete Bullet Bill flagpole
glitch. Its lower Bill fires right 50 frames later than R000, and six fireworks
make the next-level start 210 frames later. No earlier usable Bill or faster
record was found in these bounds.

A separate useful result survives the entire game: landing two frames earlier
and repairing the later fractional-speed mismatch produces an independently
verified **17,868-frame full-run tie**. That movie is a usable alternative
starting point for future setup searches.

The completed episode contains **43,296 explicit input entries** and **974,640
adaptive state expansions**, counted separately in `run-summary.json`. Explicit
entries include configured controls and repeated horizons. Beams use pruning
and heuristic RAM deduplication; these numbers do not establish exhaustive
coverage or optimality. Shared harness, emulators and records are unchanged.

This experiment repeatedly retained an intermediate result and repaired its
next failure: ledge recovery, paratroopa contact, tiny landings, four walljumps,
a fresh ground restart, Bill-bounce alignment, and ending-timer effects.
Selected outcomes and comparable deltas are in [results.csv](results.csv).

## What was repaired and what it enables

| Arm | Concrete progress | Remaining obstacle / next test |
| --- | --- | --- |
| [Earlier approach](speed/README.md) | Land at12099 instead of12101, retaining full speed; fresh12100 jump becomes possible. Rebuilt low-floor routes preserve approach speed with different cannon histories. | Earliest useful lower right shot still12225. Earlier lower shot12188 goes left. |
| [Stalled cannon recovery](recovery/README.md) | Fresh ledge jump restores movement: X3054 at12223, +11.0625 pixels over the stalled seed. Paratroopa can occupy slot0. | Still43 pixels short of rightward acceptance; allocation12232 is rejected12233. |
| [Double stomp / slot-0 route](double-stomp/README.md) | Both Goombas can be stomped and their stair-wall failures repaired. Composing the earlier landing yields paratroopa0 at12229 and accepted lower right Bill12275 in slot1. | Full Bill flagpole glitch completes; FCEUX8-3 ready13332 (+210), including six fireworks. Fireworks-free ascending variants finish later with ordinary flag/castle handling. |
| [Shell route](shell/README.md) | Create actual rightward shells in slots2 and3. | Shell falls into the cannon gap before either Goomba; no slot-clearing shell hit observed. |
| [Later Koopa demotion](left-koopa/README.md) | Change first Koopa direction and subsequent cannon history. | Tested paired jumps stall or fall before the final paratroopa; no rightward lower shot. |
| [Fast-route continuation](fast-continuation/README.md) | One extra Right input corrects the acceleration fraction and restores the tiny landing. FCEUX confirms8-3 ready13122 and full finish17868. | Verified complete alternate setup; timing ties R000. |
| [Earlier cooldown manipulation](cooldown/README.md) | Controller input delays the piranha removal and preserves one timer tick through12097. | The same camera deficit delays Goomba loading; the extra free-slot sample cancels the tick at12098. |
| [Startup beam](startup/README.md) / [pipe beam](speed-beam/README.md) | Explore coupled movement states; temporary pipe-approach lead reaches7.375 pixels. | Pipe contact consumes that lead; retained horizon positions tie R000. Heuristic bounds do not prove optimality. |

## Evidence and scoring

- [Early landing](milestones/EARLY_LANDING.md) has original-start pinned FCEUX
  verification. [The repaired complete route](milestones/FAST_REPAIRED.md) also
  has independent next-level and full-run timing. The [completed slot-0 route](milestones/SLOT0_COMPLETION.md)
  has independent Bill-glitch, next-level and six-firework evidence. The route event/checkpoint CSVs and `route-validation.json` in
  `milestones/` independently confirm the slot-0 and cannon-history states.
- Subdirectories preserve exact generators, selected FM2s, compact evidence,
  per-batch hashes and controls. Full trial movies, traces, screenshots and
  savestates stay under ignored `local/experiments/E015/`.
- `catalog.py` rebuilds the aggregate `run-summary.json` from completed local
  harness runs. Configured no-ops and repeated horizons count as explicit
  entries; automatic controls and observer replays do not. Distinct movie hashes
  are counted separately. Beam expansions use a separate accounting column.
- R000 lower cannon allocation is12224; accepted rightward flight begins12225.
  Useful progress means an earlier accepted shot with a viable continuation.
  Comparable8-3 readiness must beat13122. Actual promotion also requires the
  calibrated original-start full-run finish; the record graph remains unchanged
  until then.

## Source constraints to carry into the next search

`ProcessCannons` checks slots2,1,0. Occupied slots skip both allocation and the
cooldown decrement. A free slot samples a cannon from its RNG byte; a positive
cooldown decrements, while zero allocates and resets it to14. A rejected shot
still pays that reset. An after-frame zero may only have become zero during that
frame: it is not evidence the cannon could already fire on that selection.

The final lower cannon is at X3056. Rightward acceptance needs Mario's integer
X at least3097 at the decision, as well as the offscreen checks. Changing a slot
without meeting the position gate does not produce a useful Bill. The parser
also acts before the cannon loop, so an enemy can occupy a newly freed slot
before that frame's cannon selection.

Mario's brief grounded opportunities matter as much as X. A fresh A only jumps
when the ground state permits it. In the stalled recovery, jumping at low speed
selects the slower airborne cap; merely refreshing the running timer does not
restore the run cap. Likewise, a fractional lead can miss a tiny landing and
invalidate the next scheduled jump. Preserve these intermediate states and
repair their continuation before ranking them by final time.

The cooldown audit also demonstrates a downstream cancellation: a small brake
keeps the piranha alive one frame longer and preserves one cannon tick, but the
same camera deficit delays the next Goomba spawn. Its now-free slot consumes
the saved tick later. Future searches need to change both events together.
The low-floor reobservation found additional double-stomp states with different
cannon histories, but no first-Goomba stomp earlier than12147; those compositions
remain hypotheses rather than verified improvements.

A rising Bill stomp is allowed by the enemy-ID branch and was produced by legal
controller input. Avoiding fireworks through that longer bounce did not retain
the castle-walk skip in the tested inputs. The last632-entry micro-entry family
also failed to improve the best completed alternate route. This is a bounded
negative result, not proof that every delayed pole-base clip is impossible.

## Original plan before execution

User requested sustained pursuit of the E013/E014 lower-cannon lead. Optimize
coupled setup and continuation rather than reject a useful state because a
baseline jump later fails. Parent R000. Shared harness remains unchanged;
experiment-local search/observation is allowed. Controller-input-only movies,
unrestricted masks, original ROM and pinned emulators; no RAM/ROM edits.

Start with the earlier8-2 speed loss around11959–11978 (about9 pixels below
constant full speed) and repair subsequent jumps to preserve a faster approach.
Separately rebuild the stalled/camera-separated state at the final cannon,
including fresh jumps and wall-contact steering. Inspect alternate enemy-slot
assignments and cooldown trajectories. Retain intermediate movies/savestates
with distinct camera, movement, enemy and timer states, including slower local
states that can enable an earlier useful shot. Input grids must be defined
before each batch; adapted batches may follow measured failures.

Bound this research episode to at most100,000 explicit grid entries or1,000,000
adaptive state expansions, accounting for each separately. Use short staged
horizons and extend meaningful frontier states rather than blindly replaying
unchanged suffixes. No-op/restoration controls and original-start replay are
required. Initial diagnostic: accepted rightward lower Bill before12225;
final goal: correct8-3 readiness before13122 and verified full-run improvement.
Upper-shot/left-shot/slot-only effects remain diagnostics. Slot1 at12223 is a
lead, not a requirement if another valid setup yields the earlier useful shot.

Use independent pinned FCEUX playback for retained outcomes. Catalog concrete
breakthroughs and failure boundaries without claiming a universal impossibility.
Do not promote a record without calibrated full completion and actual saving.
