# Testing priorities after E045–E047

Review date: 2026-11-26. This review separates implemented tooling from the next
proposed additions. It used existing source and evidence and added no gameplay
histories. R000 remains the 17,868-frame benchmark.

## E051 breakpoint: make failure context the next small upgrade

E051 supplies a concrete reason to bring the event-context proposal below
forward. Its one donor-input transplant completed the bounded runner correctly
but reached death engine 11 at frame 4292. The declared trace windows covered
the entry and intended late staircase, so the first-failure time is known while
the preceding collision states are absent. The first ten observed movement
states matched the donor; that was insufficient to certify the later setup.
Repeating a whole replay merely to recover this context spends time without
adding a new controller history.

For a separately versioned runner, make the next increment a bounded RAM window
around the first failure signal and named milestones: for example eight frames
before and eight after, clipped to the declared episode horizon. Include the
trigger frame even if execution ends there; deduplicate overlapping snapshots
while preserving every event reference. Predeclare the maximum snapshot count
and report actual counts. Keep the original V2 runner and its pins unchanged.

The evidence should retain exact input masks, complete movie provenance, room,
engine, internal counter, RNG, object slots and full RAM. Label the trigger as
an observed failure signal; it does not identify the responsible enemy or
collision instruction by itself. Do not treat matching projected entry fields
as a guarantee that a transplanted controller sequence transfers.

Acceptance fixture: replay the unchanged E051 failed movie and recover frames
4284–4300, including the engine transition at 4292, with exact exported inputs
and restoration checks. Overlapping events, an event at the final frame and a
missed event need coverage. This feature remains proposed, not implemented.
For the current mechanism diagnostic, the canonical FCEUX donor prefix is the
established starting history; the failed transplant is preserved separately.

Two further E051 observations sharpen how to spend the next search budget:

- **Evaluate a shared input prefix before its later variants.** The three
  neutral waits first differ after frame 7853, but their original attempts all
  die at 7697. The two jump variants likewise share the input prefix containing
  death at 7689. Define a living, usable checkpoint before expanding the release
  choices; V2's named continuation checkpoints already support this workflow.
  A skipped child must be recorded as unexecuted, with the exact unmet gate.
  This uses identical full input history and a stated experiment requirement;
  it does not merge different histories based on RAM equality or rule out
  experiments that deliberately use death.
- **Keep original-attempt and post-death milestones distinct.** The transplant
  reached a five-slot milestone after restarting near the first pipe, whereas
  the needed state was near castle creation. Report the event's location and
  whether a failure/area reset occurred earlier. For E051 the decisive objective
  is five occupied slots at the star allocation, followed by a measured ending;
  a five-slot count anywhere in the level is only a diagnostic.

The next implementation order is bounded failure/event context, explicit
attempt-context labels, then shared-prefix checkpoint scheduling where the
existing continuation interface cannot express it. New timing searches still
require source-supported mechanics and full continuation scoring. None of these
proposed additions is represented as an implemented feature.

## Already implemented and verified

The separate [V2 runner](HARNESS_V2.md) provides named first-match milestones,
independent reference scores, predeclared child continuations from complete live
savestates, exact original-start movie exports, bounded execution and independent
child-prefix replay controls. It preserves opposite directions, controller 2,
commands and unaffected movie rows. Original v1 tooling remains unchanged.

[E045](../experiments/E045-harness-milestones/README.md) verified 36 historical
episodes, 34 distinct movies, 32 controls and 40,629 updates, with 306 historical
RAM pairs and 3,400 watched values matching. Its failed hold-5 parent retains the
useful landing at 16086; five recovery children correctly score as ties to R000's
16354 room reference. The broad ground milestone's 47-frame delta is diagnostic,
because it matches different terrain. These capabilities need no replacement.

[E046](../experiments/E046-retimed-paratroopa/RESULTS.md) and
[E047](../experiments/E047-flag-moving-direction/RESULTS.md) supply new regression
fixtures: retained-gravity stomps that fail at the next pipe, and a measured
1.125 px flag-ending gain that remains 0.25 px short of an earlier castle collision.
E047's earlier acceleration coupling changes the base landing and loses 21 section
frames; the useful history carrying moving direction 1 completes a verified
17,868-frame tie.

## Priority 1 — Index existing contact and continuation states

The initial V2-only [offline index](HARNESS_V2.md#offline-observation-index) is
implemented and checked against E045–E047: 1,411 stored observations produce
1,292 distinct episode/frame rows. It preserves source locations and full-movie
provenance, exact movement/room/clock fields and recorded milestone scores.
Hash failures or conflicting RAM for the same episode/frame stop indexing.
The decoded view now includes the internal frame counter and all seven RNG
bytes, so tied entries can be compared without overlooking collision parity.
The checks retrieve the known recovery landing, rising stomps, pipe speed resets
and differing flag states without new gameplay. Automatic contact classification,
terrain comparison and adapters for older E038 archives remain proposed below.

**Expected benefit:** recover useful state diversity already present in retained
data and avoid repeating manual cross-experiment comparisons. Begin with
E044/E045 recovery, E046 and E047. Add E038's available archives afterward,
explicitly marking missing coverage. **Indexing requires no extra gameplay.**

Build an offline reader for existing full-RAM trace, milestone and terminal rows.
Emit a compact table with source/output hashes, complete movie hash, episode,
frame, event identity, room, observed contact location and relevant object/terrain
identity. Decode exact X/fraction, actual/cached speed, horizontal force,
facing/moving direction, vertical forces/fractions/origin, A history, collision
bits/timers, camera and relevant enemy state. Distinguish recorded bytes from
derived comparisons and unknown fields. Recover later contact transitions within
stored trace windows, rather than relying solely on the first broad milestone.

Group by comparable contact context before showing progress/speed/separation
tradeoffs. Preserve each history's provenance and export/reconstruction path.
**Do not prune on RAM equality or a decoded-state signature.** These are analysis
views, not proofs of full-machine equivalence or guaranteed continuation outcomes.

Acceptance fixtures:

- E044/E045: retrieve hold-5's full-speed landing at 16086 despite the missed parent
  target; preserve the five recovery ties without inventing a parent timing gain.
- E046: distinguish both rising stomps at 16069 from E044's other bounce histories;
  retain gravity 40 and the different Y152/Y156 states, then expose the 16099 reset.
- E047: distinguish moving direction 1 from 2 at 1288 even though both enter engine 5;
  keep the early Y160 landing in a separate context. Reproduce the 1.125 px gain and
  the 0.25 px remaining margin at 1413, while both ordinary clip histories tie 2486.

Check deterministic output against existing compact evidence and full-RAM bytes.
No claim of exhaustive coverage: [E038's compact archive](../experiments/E044-upstream-paratroopa/earlier-floor-audit.md)
does not preserve every intermediate frontier or discarded state.

## Priority 2 — Check narrow prerequisites and exact margins before grids

**Expected benefit:** reject invalid couplings before expanding them, and identify
the precise remaining sixteenth-pixel or one-frame requirement. Implement a small
source-pinned offline checker, **not a general physics solver**.

Initial scope: fresh-A eligibility; grounded Down/direction filtering; small-Mario
foot/side sample coordinates and landing thresholds in known loaded terrain;
optimistic displacement bounds with explicitly enumerated position writers.
Use integer/subpixel arithmetic. Each result must identify its starting evidence,
source hash, assumptions, excluded interactions and exact threshold margin.
Return `unknown` when terrain, collision order, enemy phase or input history is
not established. An optimistic bound that passes is not a reachable trajectory.

Acceptance fixtures:

- E047: reproduce the measured contact split at 1281. X3155.9375/Y161 avoids the
  base foot sample, whereas X3156.25 samples it and lands at Y160. Do not add the early
  5/16 px lead to the later 1.125 px gain as though the contact sequence were unchanged.
- E046: reproduce the source-based rejection of the no-hop Piranha overlap on
  16039, clearly labeled an unexecuted prediction; retain the executed clearing
  hops as positive controls. Retained gravity 40 alone must not imply Y128 support:
  the actual next-pipe contacts are Y138/Y135 with raw speed 0.
- E044: reproduce the optimistic earliest-wall bound from 16131, while leaving
  alternative position writers outside its scope. A fresh grounded jump resets
  vertical origin/fraction; those previous-byte differences alone do not improve
  that jump.

Use byte-boundary unit fixtures and comparisons to retained measurements. Follow
[E032's explicit model exclusions](../experiments/E032-water-prefix-bound/README.md)
instead of silently treating unsupported cases as failures. One unexplained
mismatch blocks rejection based on the affected rule. Keep this checker narrow:
the purpose is to avoid large invalid grids, not to delay cheap decisive pilots
while building a second game implementation.

## Priority 3 — Retain bounded context around events and first movement loss

**Expected benefit:** shorten diagnosis and make previous-frame predicates
independently inspectable without full-horizon dumps or instruction hooks.
Propose an optional event-context setting in a later version of the V2 contract:
a small capped RAM ring buffer before an event and a fixed number of samples
after it, within the already declared episode horizon. Overlaps share rows;
snapshot counts/limits are derived before execution.

Keep first-match scoring and the existing engine/death `first_failure` unchanged.
Add only predeclared diagnostic transitions, such as the first speed reset with
collision-bit change in a specified contact window. Such a signal identifies a
continuation problem, not an unrecoverable failure or automatic search expansion.

Acceptance fixtures:

- E046: retain 16098–16100 around the first pipe speed reset. Report 16099 even
  though one history dies at 16267 and the other has no death signal by 16420.
- E047: retain the before/after states for timer task 3→4. The current early-ground
  event at 1849 lacks a retained 1848 row outside its fixed trace windows; the pinned
  worker enforces the predicate, but the output cannot independently recheck that
  predecessor. Existing 1817 events supply an immediately available offline fixture.
- E045: preserve existing export hashes, event scores, controls and frame budgets.
  Context capture must not advance extra frames or change continuation boundaries.

Test context assembly against existing traces first. Any subsequent runtime
regression must be separately declared; this document authorizes no replay.

## Boundaries and success measures

Implement the remaining additions as separate small tooling changes. No larger beam,
new input family, persistence mechanism or native hook change is part of this
plan. Complete live savestates remain the restoration mechanism; RAM signatures
remain diagnostics. A future beam that merges machine states needs separate
canonical-state/conformance work before equality can be asserted.

Measure success by retrieving known useful checkpoints, distinguishing known
contact classes, reproducing exact margins and flagging invalid couplings—not
by the number of generated trials. E046's complete pilot took 1.179 seconds;
reducing repeated analysis and misleading comparisons is likely more valuable
than optimizing its raw runtime. Section readiness and original-start calibrated
FCEUX finish verification remain the scoring and promotion gates.
