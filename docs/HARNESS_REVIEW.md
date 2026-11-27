# Testing priorities after E058

Review date: 2026-11-26. This review separates implemented tooling from the next
proposed additions. The review itself adds no gameplay; the separately defined
E056 fixtures below do. R000 remains the17,868-frame benchmark.

## E056 follow-up: validate the continuation state before branching

E056 applied the shared-prefix lesson manually: one retreat, then one braking
continuation from measured living state, then one early jump from the measured
stop. It avoided scheduling many release variants from the same untested
survival prefix. Each new original-start FCEUX run checked its complete sampled
RAM prefix against the previous completed run (402,443 and508 pairs).

Two distinct diagnostics matter for future harness objectives:

- A movement checkpoint should include grounded state and horizontal speed,
  not just position. Neutral input in air does not brake. The first retreat
  briefly touched a useful stair but coasted to the floor; active braking
  established a real stop. Its narrow source model matched372 existing fields,
  then360 new observed fields. Preserve that limited validation scope rather
  than treating the model as a general replacement for replay.
- An inventory checkpoint should retain slot identity, position, direction and
  creation/retirement events alongside count. The final live five-slot state
  includes an enemy already too far behind for castle loading. A position
  warning is a prerequisite diagnostic, not a universal prune: future contacts
  can turn enemies and must remain testable.

V3 already records the full RAM needed for these checks; no new emulator hook
or shared scheduler was added. The [offline inventory report](INVENTORY_REPORT.md)
is now implemented and checked in [E058](../experiments/E058-harness-inventory-report/RESULTS.md):
six archived runs,10 episodes,5,481 observations and2,508 independently decoded
slot fields. It recovers the replacements7752/7880 and deaths7859/7793, keeps
unknown lifetimes and sparse gaps explicit, and preserves raw destination and
loaded-pointer context. It does not infer room visits, score gains or prune
contact-changing children. Existing pinned FCEUX original-start controls remain
necessary for this donor; native equivalence is not assumed.

E057 supplies a concrete acceptance case now passed by the inventory report. At
R0004611 the shared frenzy timer reloads128, but MarioY33 fails the later spawn
height check and no enemy becomes active. Record timer reload, attempted
initialization and actual active-slot creation separately. An ID written into an
inactive slot is likewise insufficient proof of a birth. Use the existing
4653→4654 and5008→5009 item-reset/birth sequences as positive comparisons.

The report also retains the distinct raw mask/box and slot-retirement events.
Collision eligibility can end before slot erasure. E057 uses the observed
oldslot3 mask transition at7741 to derive the currentold0's conditional8020 mask
and8149 erasure times. Preserve offscreen mask, actual bounding box and internal
counter phase alongside lifespan. Projected times must remain marked as source
calculations until a new controller history observes them. These checks improve
candidate selection; they must not silently count hypothetical future states as
successful milestones or forbid a child that explicitly changes the interaction.

## E054 follow-up: distinguish loaded room from next destination

[E054's separate scoring audit](../experiments/E054-route-prerequisite-audit/route-state/room-predicate-audit.md)
rechecks123 retained histories and128 selected continuation terminals. It finds
no missed earlier arrival, but identifies a concrete requirement for future
route experiments: AreaPointer/EntrancePage describe a prospective pipe
destination and can change while Mario remains in the same room. Final8-4 loads
from101/16, yet those live fields already read229/1 at first normal control17589.

The next focused observer addition should retain three separate facts: the
current selected destination; the last verified InitializeArea arguments and
loaded AreaData/EnemyData pointers; and the first control-ready event for that
initialization. Include a visit serial and entrance page because several8-4
sections share the same castle data. Captured destination alone and loaded
pointers alone are each insufficient as a general room label.

Acceptance fixtures are R000 final-room initialization17468, first control17589,
water's destination change17275 before its exit17415, and second-room destination
change15967 after control15917. Preserve all existing first-hit scores; report
a disagreement with bounded event context instead of silently rescoring it as
a gain. E038/E039 archives have selected terminal evidence, not full per-frame
continuation coverage, and must retain that limitation.

This observer contract is **proposed, not implemented**. Keep the existing
verified V3 harness until a separately defined regression establishes the new
observations. No new instruction-hook behavior or broad search is justified
solely by this audit.

## E051 breakpoint: bounded failure context now implemented

The separate [V3 runner](HARNESS_V3.md) implements the event-context upgrade.
[E052](../experiments/E052-harness-event-context/README.md) verifies it against
unchanged E051/E045 histories:6 episodes,29,864 updates,4 restoration controls,
864 historical RAM observations and exact complete movies.159 context snapshots
retain12 event references; capture adds zero emulator updates. V1/V2 pins remain
unchanged. The initial serializer preflight failed before emulation and is
preserved alongside the corrected definition.

The original E051 donor-input transfer reached death4292 outside its declared
trace windows. V3's before8/after8 window now retains4284–4300. It shows Mario
first overlapping slot2 Spiny on odd counter219, then death on even counter220,
consistent with the verified collision branch. First ten movement-state matches
to a donor still do not certify that a controller sequence transfers.

V3 records exact masks, full RAM, clipped windows, snapshot bounds and actual
counts. Shared rows retain all event references. It checks final-frame/missed
events, archive integrity, predicates, lineage and exact replay schedules. A
failure signal remains an observation, not automatic proof of its cause.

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
- **Keep pre-failure and post-failure milestones distinct.** The transplant
  reached a five-slot milestone after restarting near the first pipe, whereas
  the needed state was near castle creation. Report the event's location and
  whether a failure/area reset occurred earlier. For E051 the decisive objective
  is five occupied slots at the star allocation, followed by a measured ending;
  a five-slot count anywhere in the level is only a diagnostic.

V3 now labels events before, at and after the first observed failure along the
original input/checkpoint lineage. It does not count exact attempts or infer
area resets. More detailed reset labels and shared-prefix scheduling remain
proposals where V2/V3 continuation checkpoints cannot express the required gate.
New timing searches still require source-supported mechanics and full scoring.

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

[E055](../experiments/E055-alternate-contact-routes/RESULTS.md) adds two concrete
acceptance cases for that checker. Its source-table comparison caught a lost
page-selection flag: the final castle destination isX4336, and R00017497 at
camera4096 independently confirms it. Preserve page-control state when decoding
streams and compare against actual parser observations. Its hidden-block check
also distinguishes the returned Mario-coordinate nibble from the probe's
coordinate; mixing them gives the wrong activation heights. A source model
must expose these exact assumptions before it can reject a gameplay family.

For future object-state experiments, use existing V3 previous-frame milestones
and context to capture creation with the preceding occupant. The paratroopa
initializer retains vertical physics, so an ordinary ground-hop model is not
a general initialization bound. E055 separately checks the actual predecessor
writers and retained arcs. This is a diagnostic authoring recommendation;
no new hook or automatic object-lineage implementation is claimed.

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

## Implemented event context; future diagnostic predicates

Bounded rolling RAM context is implemented in V3 as described above. Existing
first-match scoring and episode-local `first_failure` remain unchanged. Authors
can select named milestones with previous-frame conditions; automatic contact
classification or discovery of new diagnostic predicates is not implemented.
A first speed reset can be a diagnostic without declaring the route unrecoverable.

Additional historical fixtures for future focused diagnostics:

Acceptance fixtures:

- E046: retain 16098–16100 around the first pipe speed reset. Report 16099 even
  though one history dies at 16267 and the other has no death signal by 16420.
- E047: retain the before/after states for timer task 3→4. The current early-ground
  event at 1849 lacks a retained 1848 row outside its fixed trace windows; the pinned
  worker enforces the predicate, but the output cannot independently recheck that
  predecessor. Existing 1817 events supply an immediately available offline fixture.
- E045: preserve existing export hashes, event scores, controls and frame budgets.
  Context capture must not advance extra frames or change continuation boundaries.

E052 validates capture against existing traces and fixed new observations. Any
additional runtime regression must still be separately declared.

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
