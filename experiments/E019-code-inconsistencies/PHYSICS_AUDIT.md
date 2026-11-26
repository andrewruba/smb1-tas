# E019 — Additional input and collision source audit

This is a read-only audit of the pinned, byte-identical disassembly described in
`docs/GAME_CODE.md`. It adds **no emulator trials or verified effects**. Proposed
tests need their own finite, committed setup before execution. No game memory or
ROM edits are needed. Novelty relative to the wider SMB research community is
unestablished.

The final section preserves the pre-test vine geometry hypothesis. The
[vine arm](vine/README.md) subsequently confirmed the right-roof approach and
both invalid-facing placement effects in original-start FCEUX. The fireball,
coin and duplicate-object leads below remain source findings without a replayed
controller setup.

Source line numbers below refer to
`external/smb1-disassembly/src/prg.asm` at revision
`1cc3c92cbbe8cda44903657f3da332688e806a89`.

## Fireball direction can read instruction bytes as speed

**Code facts.** Ground movement copies effective Left/Right bits directly to
`PlayerFacingDir` (4735–4740), including value3 for Left+Right. Swimming does the
same (4771–4783). Land airborne steering normally preserves facing. Movement runs
before `ProcFireball_Bubble` (4076–4091). Throwing requires Fire Mario, a fresh B
edge, a free selected fireball slot, Y high byte1, no crouching, and player state
other than climbing3 (5142–5172).

`FireballObjCore` loads facing, decrements the 8-bit Y register, and indexes a
two-byte speed table without checking the index (5195–5220). The assembled bytes
in `local/reference/smb1-disassembly/smb1.lst` give:

| Facing | Y after DEY | Read address | Byte | Signed speed, pixels/frame |
| --- | ---: | --- | --- | ---: |
| Right1 | 0 | `$B687` | `$40` | +4 |
| Left2 | 1 | `$B688` | `$C0` | -4 |
| Both3 | 2 | `$B689` | `$86`, following STX opcode | -7.625 |
| Zero0 | 255 | `$B786` | `$A9`, ResGTCtrl LDA opcode | -5.4375 |

Facing0 wraps Y to255; it does not read the byte before the table. Climbing can
produce facing0 by XORing Left+Right3 with3 (4846–4848), but throwing while still
climbing is explicitly forbidden. That state must survive detachment. Fireball
vertical speed is initialized separately to4 (5221–5222); this mechanism does
not increase Mario's speed or directly alter his jump physics.

**Controller-reachability hypothesis.** Acquire a flower normally, then press
grounded Left+Right+B after releasing B. This should install facing3 and throw
in the same frame. The speed calculation is exact; that complete gameplay setup
has not been replayed here. The existing R000 route is small Mario, so it cannot
test this by a late input perturbation alone.

**Useful bounded follow-up.** After a verified flower acquisition, compare the
same full starting state with Right+B, Left+B, and Left+Right+B, then neutral for
24 frames. Record facing before the table read, Y/index, the loaded speed byte,
fireball position/subpixels, and actual disappearance or collision. Extend only
after reproduction: repeated B edges, different release/ground/air states, both
fireball slots, and a physically reachable facing0 detachment. Do not describe
an arbitrary table index as reachable merely because code would accept it.

## A coin collection exits background collision early

**Code facts.** A head coin branches to `AwardTouchedCoin` before foot and side
checks (11153–11156). A left-foot coin does the same before reading the right
foot (11185–11188); a right-foot coin takes this path when the left sample is
empty (11192–11201). `AwardTouchedCoin` jumps to `HandleCoinMetatile`, which
erases the coin and jumps to `GiveOneCoin` (11339–11342). It does not return to
the remaining collision checks for that frame. A side coin similarly exits
before any later side test (11280–11281).

The result is **omission of the remaining checks for the collection frame**,
not removal of all collisions or a persistent collision-disable flag. Head
collision can already have happened before a foot coin, and enemy collisions
are processed separately afterward. The default falling/swimming state is
installed near the start of `PlayerBGCollision` (11105–11118), so skipping a
later landing can also preserve falling state for that frame.

**Hypothesis.** A coin aligned with a wall/floor corner might permit one extra
frame of penetration or change the next jump/landing state. No useful geometry
or baseline frame has been established by this audit. Do not count this as a
reproduced clip or assume every coin permits passage through a wall.

**Useful bounded follow-up.** Identify a concrete coin/solid adjacency from the
loaded block buffer, then vary approach phase and height around that coin.
Use read-only instruction hooks to show coin handling ran while the predicted
later collision routine did not, and compare the next several frames. Preserve
whole savestates: removing a coin also changes score, graphics updates, and
later scene state. A pre-collected route is not automatically an otherwise
identical control.

## An exploding fireball still checks later enemy slots that frame

**Code facts.** `FireballEnemyCollision` checks fireball activity/explosion only
once, at entry, and only on even `FrameCounter` values (10226–10240). Its loop
visits slots4 down to0. On a hit it sets the fireball's explosion bit and calls
the hit handler (10271–10277), then continues to the next slot without rechecking
that bit (10278–10283). Eligible overlapping targets can therefore all be
processed by the same collision call. Slot5 is not examined by this loop.

Bowser's duplicate flag resolves to the original Bowser slot, and both halves
can call the same `DEC BowserHitPoints` (10292–10313). Normal initialization gives
5 HP (7519–7520). The rear is positioned16 pixels horizontally and8 vertically
from the front (9390–9405); both use bounding box control10 (9429–9432), whose
offsets are `(0,2,16,21)` (12037). An 8-pixel fireball can geometrically overlap
both halves near their join. Both halves must be in slots0–4 and pass the
offscreen/state filters for a double hit. Defeat can change state and affect the
remainder of the loop, so a damage count needs runtime observation.

**Hypothesis.** A carefully placed shot can hit two nearby enemies or take two
HP from Bowser in one collision call. This audit establishes the loop behavior,
not an original-start input movie demonstrating that overlap. Combining it with
the unusual fireball speed could make an interesting boundary test, but faster
shots also skip farther between the every-other-frame collision checks and may
make overlap harder rather than easier.

**Useful bounded follow-up.** Reuse a controller-created Fire Mario setup, vary
shot phase/height around a reachable enemy pair, and log each hit-handler call,
slot, bounding box and HP before/after. Count shots and calls separately. A
two-target result should not be reported as arbitrary piercing: the next frame's
explosion check prevents ordinary continued travel.

## Related loader lead, not a verified memory effect

`DuplicateEnemyObj` scans `Enemy_Flag,Y` until it finds zero, with no explicit
six-slot limit (7527–7550). Long firebars and Bowser invoke it (7371,7506). The
ordinary enemy parser reserves slot5 (6868–6877), which normally supplies spare
capacity, so missing a bound alone is not proof that the scan overruns in play.
A surviving special object in slot5 while the other five become occupied is a
specific prerequisite to investigate.

If the scan reached index6, its coordinate writes would alias fireball0 fields:
page `$74`, X `$8D`, Y high `$BC`, Y `$D5` (`src/ram.asm`:274–305). The flag write
would use otherwise unnamed byte `$15`. This is conditional address arithmetic,
not a claim of controller-reachable corruption. No such state was manufactured
or tested during this audit.

## Vine foothold geometry diagnosis

The existing local `vine-attach-001/trace.csv` is observation evidence from the
separate vine arm, not new trials here. `attach-L-l40-h40` starts near X1058.5,
Y112 and reaches Y77 at7319, then stops rising. Its horizontal position is still
1055 at that point. Small Mario's head probe is X+8,Y+18, feet are X+3/X+12,Y+32,
and side probes use Y+24 (`BlockBufferAdderData` and X/Y tables,12295–12308).
Thus the head samples the existing roof at Y95; this is consistent with the
observed interruption. The route has not reached the vine's upper side yet.

The page4 level objects place the vine base at X1024,Y80, adjacent roof bricks
at X1040–1071,Y80, and hidden footholds at X1024,Y112, X1040,Y128 and X1056,Y144
(`src/levels/objects.asm`:442–443). The two higher footholds remain hidden in the
quoted trace. Simply extending A after the ceiling collision cannot restore
upward motion.

**Untested alternative from the existing lowest foothold:** move toward its
right edge, jump right beyond the roof edge1072, then reverse in the air to
approach/land on the roof from above. The block supports small Mario while a
foot still samples X1056–1071, up to integer X1068 with the left foot. A launch
near X1064–1068 offers much less roof to clear than a leftward launch near1058.
Exact acceleration, landing and reversal bounds still need trials. Alternatively
reveal the two higher hidden blocks from below before rebuilding the staircase;
walking off the current foothold does not grant a fresh midair jump.
