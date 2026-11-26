# E020 — Other placement triggers and useful smaller displacements

This is a source audit of the byte-identical disassembly at revision
`1cc3c92cbbe8cda44903657f3da332688e806a89`, plus the existing E019 results.
No emulator trials or game-memory writes were performed by this audit. A later
section independently reads the root's existing E020 native end-state evidence
to resolve the floor geometry. Coordinates calculated below are setup hypotheses
until checked by the E020 input experiments. Source references use
`external/smb1-disassembly/src/prg.asm` unless a different file is named.

## A nonzero column changes the result fundamentally

`PutPlayerOnVine` always rewrites the low X byte from the collision-buffer
column and the facing-indexed X table, but it rewrites the page only when the
**entire low byte of the buffer address is zero** (11427–11457).

The two collision buffers begin at `$0500` and `$05d0` (`ram.asm:431–432`).
The page-parity lookup and column addressing are at12321–12347 and3924–3942.
Consequently:

| Collision page parity / column | Buffer pointer | Page rewrite? |
| --- | --- | --- |
| Even page, column0 | `$0500` | Yes |
| Even page, column1–15 | `$0501..$050f` | No |
| Odd page, column0 | `$05d0` | **No** |
| Odd page, column1–15 | `$05d1..$05df` | No |

Four left shifts discard the buffer-base contribution and produce the column's
pixel X. For facing0 the byte read is `$8a`, so the result is
`(column * 16 + 138) modulo256`. Without the page-rewrite branch, the existing
player page is retained. Facing3 reads `$ff`, giving
`(column * 16 - 1) modulo256`; the enormous page28 result in E019 is specific
to its even-page column0 contact, not a universal vine behavior.

For columns1–7, facing0 can therefore produce a forward displacement that stays
on the current page. For columns8–15 it wraps the low byte backward instead.
On a zero-column odd-page vine it would set low X138 without rewriting the page;
none of the five stock vine blocks below has that geometry. These are exact
table/address calculations, not demonstrated routes in every level.

The screen clamp still exists. A smaller displacement can survive by remaining
inside the current viewport; it need not disable that code. The right clamp
writes camera-right minus16, while the left clamp writes camera-left
(4217–4247). Camera position and post-placement collision still need observation.
Facing 0 must also survive the earlier left-edge guard (11433–11439): if the
unsigned low-byte difference `(Player_X_Position - ScreenLeft_X_Pos) & 255`
is below 16, placement forces facing 2 before the table lookup. The confirmed
X71/camera0 contact passes that guard. The other-vine calculations assume it
passes too; column geometry alone is insufficient.

## Shortest existing setup: return to the warp-area entrance vine

E019's verified high-contact movies already enter the normal 4-2 vine warp
area, destination `$2f`. `Entrance_GameTimerSetup` chooses initial player X56
for the vine entry (`PlayerStarting_X_Pos`,2306–2353), calls
`InitBlock_XY_Pos` when the vine override is set (2368–2379), and that routine
aligns `(player X+8)&$f0` to block X64 (6233–6246). `Setup_Vine` copies those
coordinates to the vine object (5573–5593). This is a generated entrance vine,
not another vine-block object in the area stream.

In the observed destination, camera-left is0 and the generated vine is column4.
The ordinary attachment positions would be X57/71. Facing0 predicts **X202**
with page0 retained, which is inside the initial viewport. The already verified
movie reaches control readiness at X75,Y152, facing1; the exact return-to-vine
inputs and resulting contact are the E020 experiment, not established here.

The finite setup suggested to the root agent is: return left to the vine after
control handoff, attach while retaining facing1, release horizontal input to
clear `ClimbSideTimer`, then press LR. Climbing LR changes facing to0 via XOR3
(4806–4852). If attachment is initially facing2, a neutral/Left/neutral sequence
can first switch to the left side as E019 demonstrated. Climb to a suitable
height before the LR pulse rather than relying on a fresh jump while climbing.

The first object at X192 is **a mushroom platform, not a pipe**. In
`levels/objects.asm:320`, `$c7,$12` selects `AreaStyleObject`, row7/Y144,
length3 tiles. `$c6,$42` supplies the coin row above it. Large-object decoding
and dispatch are at2945–3038. Header `$10,$51` selects `AreaStyle=1`, the
mushroom routine (`prg.asm:4023–4046`,3179–3184,3208–3240). For small Mario,
feet sample X+3/X+12 and Y+32 (12295–12308). A placement near X202 with Y at or
above112 is geometrically compatible with landing on top of that platform.
The initial hypothesis that this was a necessary gap crossing was incorrect:
the area has ordinary ground underneath, as detailed next. Placement at Y152
is below the cap but can still land safely on that ground.

The warp pipes occur later in the area stream (`$28/$68/$a8,$7a` after page
progression); this displacement does not directly place Mario at a warp pipe
or prove any earlier playable world8 arrival.

### Floor correction and what the verified relocation actually skips

**Subsequent primary-arm result:** E020's original-start pinned FCEUX replay
confirmed X57→202 on7895, landing atY176 on7914, and X202 persisting through8250.
This is the root agent's independent replay, not a trial performed by this source
audit. It establishes a durable, controllable smaller displacement; the terrain
interpretation below explains what it does and does not bypass.

The same header `$51` gives `TerrainControl=1` (`prg.asm:4023–4026`), whose
terrain bits put the floor at rows11/12, Y208/224 (`TerrainRenderBits`,2642–2645;
renderer2745–2788). Ground area type1 uses `$54` (`TerrainMetatiles`,2639–2640).
The `$4c,$00` hole object atX64 initially removes only one column. During normal
vine entry, `VineEntr` writes `$08` to `Block_Buffer_1+$b4`, explicitly covering
that hole at X64,Y208 (`prg.asm:4328–4332`). That direct buffer write supplies
nonzero foot support; it does not pass through the renderer's scenery filter.

Mushroom caps use `$19/$1a/$1b`, but their drawn stems use `$4f/$50`
(`prg.asm:3208–3240`). `BlockBuffLowBounds` rejects palette1 values below `$51`
before storing them in the collision buffer (`prg.asm:2791–2819`). Thus the
stems are visible decoration, not solid columns obstructing the lower route.

Read-only inspection of `local/experiments/E020/height-001/results.csv`, row
`teleport-u000`, confirms the end state at8250: player X202,Y176, camera0,
area type1/destination47. Its full end-RAM byte array contains:

| Column X | Y144 | Y160 | Y176 | Y192 | Y208 | Y224 |
| ---: | --- | --- | --- | --- | --- | --- |
| 64 | `$00` | `$26` | `$26` | `$26` | `$08` | `$26` |
| 192 | `$19` | `$00` | `$00` | `$00` | `$54` | `$54` |
| 208 | `$1a` | `$00` | `$00` | `$00` | `$54` | `$54` |
| 224 | `$1b` | `$00` | `$00` | `$00` | `$54` | `$54` |

The root's trial trace supplies the actual trigger/landing timing; this audit
only checks the preserved terminal bytes. The relocation crosses145 pixels
from the left attachment atX57 to202 and can persist on ordinary ground. It
does **not** demonstrate crossing an otherwise impassable wall or gap. The
ordinary side-switch control ends atX71 on the vine, so the immediate low-X
difference against that control is131 pixels. The reattachment cost must also
be included when comparing against simply continuing from the initial X75.

### A meaningful continuation beyond a real obstacle

The initial mushroom caps lie above the lower route. Small Mario grounded at
Y176 samples headY194 and sideY200, below even the caps atY176–191; the stems
are absent from collision RAM. The first clear floor-blocking object in this
stream is the staircase atX640 (`$8f,$38`,objects.asm:323). It spans nine
columns throughX783. `StaircaseRowData` and its decrementing index place the
first step atY192, then rise toY80 (`prg.asm:3712–3730`). The solid row at
X768–959,Y64 and warp pipes atX800/864/928,Y160 follow it.

A useful bounded continuation should therefore measure arrival beyond the
staircase (for example X>=784 while alive in the same intended area), then the
correct warp-pipe entry and actual8-1 control-ready event. Compare both the
teleport setup and a normal continuation from the same initial arrival state;
do not count the persistent X lead alone as an obstacle or run-time saving.
Keep distinct states that reach the stairs with useful height/speed/force.

R000 already traverses this same area, but it arrives by wrong pipe at7247,
X24,Y176 rather than by vine atX75,Y152. Its inputs7248–7723 are therefore jump
templates, not a directly interchangeable suffix. The E001 baseline trace
records X794.5625/Y32 at7572 (past the stairs) and the eventual pipe entry at7723,
X810.5/Y128, followed by8-1 control readiness7933. Any transplantation needs
its own timing/state repair and actual destination verification.

## Stock vine-block inventory

All34 `L_*` object streams in `levels/objects.asm` were read as paired object
entries after their two-byte headers, ending at `$fd`. Page selection follows
the second byte's high bit and row13's explicit page commands
(2833–2864). A vine block is row0–11 with `(second & $7f)==$05`; the large
object decoder is excluded by that test. The inventory contains five blocks:

| Level / source line | Page | Column | Vine block X,Y | Normal left/right attachment X | Calculated facing0 X, with contact page retained |
| --- | ---: | ---: | --- | --- | ---: |
| 6-2 /155 | 5 | 1 | 1296,80 | 1289 /1303 | 1434 |
| 3-1 /176 | 8 | 3 | 2096,80 | 2089 /2103 | 2234 |
| 2-1 /238 | 5 | 3 | 1328,80 | 1321 /1335 | 1466 |
| 5-2 /354 | 5 | 5 | 1360,80 | 1353 /1367 | 1498 |
| 4-2 /442 | 4 | 0 | 1024,80 | 1017 /1031 | Special page rewrite; E019 observed2954 with camera-right page4 |

The first four are alternative locations for a smaller potentially persistent
displacement. They still require a legitimate route to spawn and attach to the
vine, camera placement that contains the destination, and useful landing
geometry. None has been replayed by this audit. The existing warps baseline
does not visit those four levels, so routing there solely for this effect is
not automatically useful to its category.

## Other callers and why ordinary poles differ

There is one direct entry to `HandleClimbing`: the side-collision jump at11278.
Its thin-contact check requires player X low nibble6–9 (11371–11379).
`FlagpoleCollision` and `VineCollision` are internal branches of that path;
setting climbing state alone does not invoke the placement routine anywhere.

On ordinary flagpole contact, tiles `$24/$25` select `FlagpoleCollision`, which
sets facing1 before placement (11381–11416). The engine5 exception bypasses
that store, but `PlayerEndLevel` forces Right before player movement
(4654–4656); `FlagpoleSlide` likewise overrides normal input with Down or
neutral (4631–4645). A simple LR input at a normal pole therefore does not
provide the malformed-facing setup that works on a freely controlled vine.
This is a constraint on that proposed trigger, not a proof covering every
possible ending-state interaction.

`CheckForClimbMTiles` uses palette-dependent lower thresholds, so its accepted
ranges are `$24..$3f`, `$6d..$7f`, `$8a..$bf`, `$c6..$ff`
(11596–11624). The stock defined metatiles within those ranges are the pole
ball/shaft `$24/$25`, vine `$26`, and residual flag ball `$6d` (graphics tables,
1612–1614 and1660–1662). The residual object handler can render `$6d`
(3537–3542), and it would reach placement without ordinary flag normalization
or the vine's auto-climb gate. However the finite stream audit found **zero**
row15 objects with `(second & $70)==$50`, the residual flag-ball selector.
This does not establish a controller route to that otherwise attractive tile.

## Invisible tiles, repeated skips and the ending condition

The vine object writes `$26` into empty collision-buffer cells as it grows
(5641–5655). Its offscreen deletion clears the object/count/height but does not
explicitly erase every previously written climb tile (5630–5640). An invisible
remaining climb tile is therefore a concrete possible reattachment surface.
It is not a portable ability: the collision buffer's column index cycles over
32 columns (2575–2578), and the area renderer overwrites each loaded column's
13 rows (2787–2813). Page-parity aliasing alone does not preserve a vine at
every later screen.

At the proposed X202 platform, the next collision samples that platform's
column, not the original vine at64. Nothing in the placement code creates a new
vine there. Repeating the skip would require another real climb tile or a route
back to the old one; the stock warp-area stream contains no further vine block.
Such a return is not automatically a net gain.

`PutPlayerOnVine` changes climbing state, horizontal speed/force, position and
sometimes facing/page. It does not set level completion, world/level number,
or an axe event. Reaching a numerically impressive X is insufficient. A useful
ending setup still needs the actual loaded ending object and its collision or
state-machine conditions; the root's separate ending audit covers those paths.
