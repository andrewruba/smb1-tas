# E019 — Loading and shared-state source audit

This is a read-only source audit of the local byte-identical disassembly at
`1cc3c92cbbe8cda44903657f3da332688e806a89`. It adds no emulator trials, memory
writes, movies, timing results or novelty claims. Findings below distinguish
machine-code behavior from controller-reachability and continuation hypotheses.
The experiment's existing vine and underwater evidence is separate.

**Follow-up:** the [vine arm](vine/README.md) subsequently reproduced both
invalid-facing rewrites, the next-frame left-edge clamp, and automatic climbing
away from the vine in pinned FCEUX. The conditional wording in section1 records
the source prediction before that reproduction. The other loading leads remain
untested.

All source line references are relative to the repository and this pinned source:
`external/smb1-disassembly/src/prg.asm`, abbreviated `prg.asm` below. RAM symbols
are in `external/smb1-disassembly/src/ram.asm`. Source comments are not runtime
evidence. Exact accepted endpoints still require original-start FCEUX replay.

## 1. Vine page displacement meets a surprising screen clamp

**Code facts.** `PutPlayerOnVine` indexes two-entry position tables with
`PlayerFacingDir` using the expression `table-1,Y`. Facing 3 therefore reads
the following byte: X adder `$ff`, page adder `$18` (24). The page rewrite occurs
only when the low block-buffer address byte `$06` is zero. It writes
`ScreenRight_PageLoc + 24`, not `old Player_PageLoc + 24`.

Anchors: tables at `prg.asm:11362–11369`; attachment/rewrite at
`prg.asm:11427–11457`. The existing vine arm documents the concrete 4-2
column-zero setup and subsequent attachment evidence.

The collision lookup uses only the low bit of the horizontal page after the
X-probe carry. Its two-page collision buffer therefore aliases positions
separated by 512 pixels. A pure 24-page displacement preserves this page parity,
but the actual vine result also changes the low X byte and uses the right-screen
page as its base. It is incorrect to infer identical complete collision probes
solely from the even page adder. Anchors: `prg.asm:12321–12347`,
`GetBlockBufferAddr` at `prg.asm:3924–3942`.

**Important limit.** Player control calls `ScrollHandler` *before*
`PlayerBGCollision` (`prg.asm:4411–4417`). A collision-time vine rewrite can
therefore survive the end of that frame, but normally reaches the screen clamp
on the next player-control call.

For a player far to the right, with a negative signed high byte in
`screen-right - player`, `GetXOffscreenBits` selects table index 15 and returns
`$ff` (`prg.asm:14242–14277`). `ScrollHandler` tests bit 7 first, interpreting
this as the left-edge clamp, and writes the **left screen edge** into player
X/page (`prg.asm:4217–4235`). Thus the source predicts a possible huge transient
world-coordinate change followed by a snap to the camera's left edge, rather
than sustained traversal thousands of pixels ahead. This is a conditional
code prediction, not an observed vine result.

Camera movement itself adds saved player/platform displacement; it does not
jump to Mario's absolute world X (`prg.asm:4165–4213`). A large player-page
change alone does not load the corresponding faraway level screen.

**Bounded follow-up after real attachment exists.** Retain facing 1/2 controls
and facing 3/0 cases. Observe two frames before attachment through at least
eight player-control calls afterward, with read-only snapshots at
`PutPlayerOnVine`, `GetXOffscreenBits`, `KeepOnscr` and `PlayerBGCollision`.
Record player X/page/fraction, camera edges, facing/state, returned offscreen
bits, `$06/$07` collision-buffer pointer, `CurrentPageLoc`, `AreaPointer`,
`EntrancePage`, engine state and the actual destination. A second arm can
test top-of-vine contact because `VineCollision` changes the engine to
auto-climb when Y is below `$20` (`prg.asm:11417–11426`). Whether a transition
or another collision changes the predicted clamp remains untested.

## 2. Castle loading can replace the pole flag when enemy slots are full

**Code facts.** `FindEmptyEnemySlot` searches slots 0 through 4. If all five
are occupied it returns X=5 with carry set (`prg.asm:3472–3482`). The vertical
pipe loader explicitly checks this failure and omits the Piranha Plant
(`prg.asm:3433–3434`). The castle star-flag loader does **not** check it:
it immediately writes the star flag's position, active flag and ID through X
(`prg.asm:3317–3331`). Its failure path therefore uses slot 5.

Slot 5 is also where the flagpole object puts its flag unconditionally
(`prg.asm:3544–3566`). If the castle loader sees all normal slots occupied,
it can overwrite that pole flag with the castle star flag. This is bounded
reuse of an existing game-object slot, not an arbitrary destination write.

The game contains an explicit consequence: `FlagpoleSlide` increments engine
4 to engine 5 and returns whenever slot 5 no longer has the pole-flag ID
(`prg.asm:4631–4647`). `FlagpoleRoutine` also stops its flag descent/score work
if that ID is absent (`prg.asm:5465–5471`). A valid castle overwrite persisting
through pole contact should therefore bypass the normal slide/score phase.
The state machine makes this a stronger concrete lead than a generic claim
that sprite crowding might affect loading.

**What is untested.** No input movie has established five simultaneously
occupied normal slots at the precise castle-rendering call. No faster ending,
score effect, correct next-level start, or full-run improvement is claimed.
This mechanism's prior discovery status is unknown.

8-2 is a plausible inspection target because cannons can occupy slots 0–2
and the earlier experiments already changed ordinary-enemy allocation into
slot 3. However the remaining enemy positions, slot 4, despawn boundaries,
camera progress and castle-load time are substantial constraints. Earlier
slot occupancy does not demonstrate occupancy when the castle loads.

**Suggested finite diagnostic.** Before generating new inputs, read-only
replay R000 plus a few existing E014/E016 slot-history movies. Hook the castle
`FindEmptyEnemySlot` return and log all six flags/IDs/positions, returned X
and carry, renderer page/column, camera, player state and slot-5 ID changes.
If the loader never approaches saturation in those histories, record that
bound before designing a longer approach. Only after a concrete nearby state
exists should a finite controller family attempt to preserve/add the missing
enemy. Evaluate through the next level, including timer, fireworks and castle
walk; missing flag graphics alone is not a gain.

## 3. Other allocation and retention differences

The jumpspring loader also ignores failure from `FindEmptyEnemySlot`
(`prg.asm:3734–3748`), so five occupied normal slots permit it to overwrite
slot 5. `SetupPowerUp` always writes slot 5 (`prg.asm:6051–6084`), and a vine
block explicitly calls `Setup_Vine` with X=5 (`prg.asm:6294–6297`). These
loaders do not share a universal refusal/eviction policy. A power-up or
jumpspring replacing a live vine/flag is therefore a concrete state-interaction
hypothesis, but this audit has not established the necessary nearby level
geometry or player route.

`EraseEnemyObject` clears flag, ID, state, score/timers, chain count and sprite
attributes, but leaves positions, speeds, fractions and other slot fields
(`prg.asm:8208–8219`). This supplies a static explanation for the already
verified E013 fractional Bullet Bill inheritance; it is not a new observation.
Audit a proposed receiving enemy's initializer before claiming any retained
field is usable. For example cannon setup overwrites its copied coordinates
and several movement fields, so old coordinates alone do not imply a displaced
projectile.

Vine setup increments `VineFlagOffset` without a local range check and drawing
uses it as a loop bound (`prg.asm:5573–5593`, `5602–5630`). However ordinary
frenzy fallback requests the second segment only when this value equals 1
(`prg.asm:6977–6983`), and a bumped vine block becomes used. The absence of a
local bounds check does not establish a controller route to a third segment.
Repeated vine-block activation or another real initializer path would need
to be demonstrated before any overflow-style gameplay claim.

## 4. Screen loading and destinations remain separate state

`InitializeArea` clears through `$074b`, then clears timers `$0780..$07a1`
(`prg.asm:2135–2144`). `InitializeMemory` clears lower RAM pages while preserving
the upper stack region `$0160..$01ff` (`prg.asm:2254–2275`). Destination globals
`AreaPointer=$0750` and `EntrancePage=$0751` lie above this first clearing bound;
the area initializer uses the saved entrance page and then
`GetAreaDataAddrs` resolves the area pointer. This is why ordinary room loading
does not carry arbitrary movement state, while pending destination selection
survives into loading. See `ram.asm` for the authoritative symbol names.

Enemy-row `$0e` destination commands are accepted even behind the current
right edge (`prg.asm:6915–6933`), bypass the normal sixth-slot restriction
(`prg.asm:6865–6877`), and replace destination globals when their encoded world
matches (`prg.asm:6996–7016`). The enemy parser's extended right boundary is
camera-right +48, aligned to a 16-pixel column (`prg.asm:6879–6887`). Ordinary
active enemies and renderer task phase can delay parsing, but a single busy
normal slot is not a durable destination lock.

These are the mechanisms already used by the project's camera wrong-warps.
An unexpected player-page value should be traced separately from renderer page,
enemy-stream offset and destination globals; none alone proves a new area was
loaded. The verified finite area streams have explicit `$fd`/`$ff` terminators
(`prg.asm:2908–2910`, `6858–6863`), so simply moving farther right does not by
itself establish unbounded reading beyond the level data.

## Current priority

The vine attachment and next-frame left-edge snap are now verified in the linked
arm. Next, inspect castle allocation in already
retained movies to determine whether the pole-flag replacement has a realistic
controller setup. These findings do not change R000's 17,868-frame
benchmark.
