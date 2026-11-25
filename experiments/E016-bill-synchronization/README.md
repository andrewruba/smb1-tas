# E016 — Synchronize Mario and a useful Bill without fireworks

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

## Verified synchronization milestone

The alternate lower rightward shot now fires at12290. A repaired route stomps
it at12537 and enters the Bill-assisted ending at12541 with clock335: no
fireworks and the castle walk is skipped. Original-start pinned FCEUX confirms
correct8-3 readiness at13185. This is147 frames earlier than E015's six-firework
alternate, but63 later than R000. It includes deliberate waiting and is not a
record improvement or a rendezvous at Mario's fastest measured pace.

The direct approach control reaches an ordinary no-fireworks pole at12374,
101 frames before R000, but also starts8-3 at13185 because it pays the ordinary
ending costs. Earlier flag contact alone does not win this comparison.

See [synchronized route](synchronized-ending/README.md),
[direct pace control](pace-control/README.md),
[independent verification](verification/README.md), and
[timing constraints](TARGETS.md). Earlier-history and half-pixel projectile
phase repairs remain active; their final catalogs will follow.
