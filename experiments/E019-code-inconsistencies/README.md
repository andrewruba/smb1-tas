# E019 — Source inconsistencies and their gameplay limits

**Completed bounded investigation: reproduced input-driven vine placement bugs,
automatic climbing away from the vine, and pause-separated RNG state.**
Pinned FCEUX replays confirm the decisive states. No full-run improvement or
new-discovery claim; R000 remains17,868 frames.

## What was found and how far it goes

- **Vine placement reads beyond its two intended direction entries.** Grounded
  Left+Right gives facing3; a climbing side-switch can give facing0. With the
  real 4-2 vine, these produce world X7423 or2954 instead of ordinary1017/1031.
  Both values last one frame before the offscreen handler snaps Mario to the
  camera's left edge, X951. This is a verified transient coordinate rewrite,
  not sustained travel or a faraway screen load.
- **High contact preserves automatic climbing after that snap.** At Y31 the
  game keeps forcing Up away from the physical vine and still loads the normal
  warp destination. At Y32 the selected control falls instead. The facing0
  high-contact movie and ordinary Up control both reach playable warp area at
  frame7933. The displaced position adds no transition gain in that comparison.
  [Vine results, source path, movies and bounds](vine/README.md).
- **Pause advances RNG while the observed gameplay fields freeze.** Earlier
  runs are now audited and catalogued:52 paused frames hold105 logged gameplay
  fields fixed, and the32767-frame example returns all seven RNG bytes to their
  pre-pause state. Its full-cycle endpoint is FCEUX-observed; the complete period
  is also checked with the source recurrence. The long replay logs only its
  final window. The selected cannon shot is50 real frames later, despite two
  fewer active gameplay frames. [Pause evidence and limits](pause/README.md).
- **The underwater pipe failure is recoverable.** Four Right frames restore
  the early route's pipe contact and reach the final room at17608,19 frames
  after R000. One Right corrects facing but stops short. This resolves the
  earlier ambiguous failure; it does not establish a permanent stuck state.
  [Underwater repair](underwater/README.md).

## Source model and untested follow-ups

The source audit follows controller capture/pause in NMI, effective directional
filtering, movement before scrolling and collision, then object processing.
State observed after a frame can contain values written at different stages.
Area initialization clears most movement state while preserving the destination
globals used to load the next area. Collision uses a two-page buffer selected
by page parity; camera rendering and destination parsing are separate. Enemy
initializers have inconsistent slot-exhaustion policies and retain different
fields from a reused slot. These details explain why a large coordinate value,
a direction correction, and an earlier local event have different outcomes.

[Physics/input audit](PHYSICS_AUDIT.md) documents three remaining leads:
Fire Mario's invalid facing can index an instruction byte as fireball speed;
coin collection exits remaining background collision checks early; a fireball
can continue checking additional enemies after starting its explosion.
[Loading audit](LOADING_AUDIT.md) documents castle-star allocation overwriting
the pole flag when normal enemy slots are full, and conditional duplicate-object
slot overlap. These are precise code paths and hypotheses, **not reproduced
controller setups or proven time saves**. The Fire Mario setup and exact crowded
castle geometry need independent bounded experiments before any stronger claim.

## Scope, verification and artifacts

| Arm | Explicit entries | Distinct movies within arm | Bound |
| --- | ---: | ---: | ---: |
| Vine setup and boundary tests | 1360 | 1333 | 2048 |
| Pause/RNG | 263 | 262 | 512 |
| Underwater recovery | 12 | 11 | 512 |
| **Total entries** | **1635** | Not summed across arms | **4096 overall** |

The first487 vine entries, all pause trials and the12 underwater entries were
already present when the investigation resumed. This continuation adds873
explicit vine entries, audits existing evidence, and completes independent
verification. Counts include explicit noops; automatic baseline/restoration
checks and read-only replays are separate. Full state restoration checks pass.
No repeated horizon or selected-movie replay is relabelled as a new input trial.

[FCEUX verification](verification/evidence/summary.json) catalogues nine new
original-start replays: six vine manifestations/controls and three underwater
checks. Two previous pause replays are catalogued in that arm. Selected FM2s,
compact checkpoints, instruction snapshots, hashes and exact configurations are
retained; bulk trials, videos and full traces remain ignored under local/.
Shared harness, ROM, emulator and timing tools are unchanged. All interventions
are controller inputs; memory access by observers is read-only. No security
scanner, external target, or emulator/process-memory modification was used.

## Original plan before trials

Parent: R000, pinned original-start FM2 and verified byte-identical disassembly.
User asks to investigate unintended behavior first, then push reproducible effects
to their limits. No game RAM/ROM writes; only unrestricted controller inputs.
Shared harness, emulators and timing tools remain unchanged.

1. **Vine direction and position tables.** Ground/water input can install facing3;
   climbing lateral input can install facing0. `PutPlayerOnVine` indexes two-entry
   tables with facing minus one. Facing3 reads X adder255 and page adder24;
   the page path requires block-buffer low byte zero. Source level data puts the
   4-2 vine at X1024 (even page4, column0), a concrete target. Establish a real
   vine-spawn/attachment route, compare facing1/2/3/0, then vary contact/camera and
   direction holds. Cap2048 entries. Score exact attachment/position/page/camera,
   downstream parser and area behavior; a teleport alone is not a time gain.
2. **Pause/game-clock separation.** NMI advances the seven RNG bytes even while
   pause skips gameplay, FrameCounter and interval timers. Start's debounce
   requires a real waiting cost. Initial pilot: pause before row12210 for45,46,64
   frames, then replay the original controller suffix shifted by that delay.
   Include no-op control. If confirmed, enumerate pause lengths45..172 at
   rows12080 and12190 (256 variants plus controls), measuring game-relative and
   absolute accepted cannon shots. Cap512 including any later boundary tests.
3. **Persistent underwater direction state.** Inspect E012's retained LR-stuck
   route and collision/input order. Only run a new finite repair/extension family
   after identifying a specific untested mechanism; cap512.

Overall ceiling4096 explicit emulator entries; unused capacity is not a quota.
1024 entries remain reserved for a documented, source-backed continuation of a
reproduced effect. Define each exact generator before its trial family. Keep
all configured controls/repeated horizons in counts; automatic controls and
read-only re-observations separate. Use full savestate restoration, not selected
RAM tuples as an equivalence claim. Exhaustive state/video/logs stay ignored.

For any promising effect, replay selected inputs from original start in pinned
FCEUX with read-only instruction hooks. Track correct next-room/next-level start
and finish if continuation supports a time claim. No record promotion without
full original-start finish verification. Novelty is unestablished; known game
glitches can still be useful mechanisms.
