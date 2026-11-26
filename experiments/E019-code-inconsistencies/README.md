# E019 — Source inconsistencies and their gameplay limits

## Plan before trials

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
