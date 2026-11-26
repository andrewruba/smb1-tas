# E021 — Why the tested vines do not yet improve R000

R000 remains the 17,868-frame NTSC warps benchmark. Its route is
1-1 → 1-2 → 4-1 → 4-2 → 8-1 → 8-2 → 8-3 → 8-4. The four E021 main-level
vines are outside that route. A local displacement in their warpless research
parent is not an R000 saving; a valid transfer must include the entire detour
and finish sooner under the calibrated endpoint convention.

This is a read-only audit of the byte-identical disassembly identified in
[GAME_CODE.md](../../docs/GAME_CODE.md), plus existing R000/E020 observations.
It neither runs new controller trials nor proves global impossibility.

## Standard vine destinations stay in the same world and level

Enemy-stream row-$0e commands select an area and entrance page. `ParseRow0e`
first compares the command's upper three bits with the current `WorldNumber`,
then writes only `AreaPointer` and `EntrancePage`; it does not change the world
or level (`external/smb1-disassembly/src/prg.asm:6996–7015`). The matching
cloud-return commands give this graph:

| Main level | Vine destination | Cloud return | Enemy-data source lines |
| --- | --- | --- | --- |
| 2-1, area `$28` | Day cloud `$2b`, page 0 | Same 2-1, area `$28`, page 10 | `levels/enemies.asm:112,129` |
| 3-1, area `$24` | Night cloud `$34`, page 0 | Same 3-1, area `$24`, page 10 | `levels/enemies.asm:84,193` |
| 5-2, area `$31` | Day cloud `$2b`, page 0 | Same 5-2, area `$31`, page 8 | `levels/enemies.asm:170,129` |
| 6-2, area `$23` | Stored pointer `$b4`, page 0; effective night cloud `$34` | Same 6-2, area `$23`, page 10 | `levels/enemies.asm:75,193` |

Paths above are relative to `external/smb1-disassembly/src/`. `$b4` and `$34`
select the same data because `GetAreaDataAddrs` uses bits 5–6 for area type
and bits 0–4 for the data offset (`prg.asm:3974–4003`). The unchanged research
trace actually records destination 180 (`$b4`) at the 6-2 vine, frame 42747.

`Vine_AutoClimb` sets the alternate entry mode and changes area; falling out
of a cloud calls `CloudExit`, clears the vine override and selects alternate
entry mode 3. Neither routine increments the world/level
(`prg.asm:4467–4491`). These clouds can skip part of their own main level,
but the standard commands do not lead to world 8 or directly finish a level.
Actual level progression still uses its ending sequence; `PlayerEndLevel`
waits for `StarFlagTaskControl == 5` before advancing (`prg.asm:4677–4693`).

## Ordinary warp choices add substantial route work

`WarpZoneNumbers` contains 4/3/2, 5, and 8/7/6 (`prg.asm:1104–1107`).
The activated pipe path explicitly updates `WorldNumber` and resets the area
and level (`prg.asm:11515–11541`), unlike the cloud path above. The object
dispatch identifies row-$0d subtype `$45` as `ScrollLockObject_Warp`
(`prg.asm:3064–3070`). Reading all paired stock object streams finds that
command only in the 1-2 underground area, 4-2 underground area, and 4-2 ground
warp area (`levels/objects.asm:432,453,324`).

Using only those standard transitions:

| Target | Ordinary diversion from R000 | Added levels before rejoining its route |
| --- | --- | ---: |
| 2-1 | Select world 2 in 1-2 instead of world 4 | Worlds 2 and 3: eight levels before 4-1 |
| 3-1 | Select world 3 in 1-2 instead of world 4 | World 3: four levels before 4-1 |
| 5-2 | Take 4-2's underground world-5 warp instead of world 8 | Worlds 5–7: twelve levels before 8-1 |
| 6-2 | Select world 6 in 4-2's ground warp instead of world 8 | Worlds 6 and 7: eight levels before 8-1 |

World/area ordering is in `levels/levels.asm:3–25`; castle completion advances
one world in `prg.asm:621–635`. This is a graph of ordinary transitions, not a
numerical lower bound on every possible glitched route. The tested local vine
placements do not themselves provide a compensating new world transition.

## R000's wrong warp does not spawn E020's entrance vine

E020 used a real vine climb to enter area `$2f`, then returned to the generated
entrance vine at X64. That vine is created by a specific entry path:

1. `Vine_AutoClimb` sets `JoypadOverride = $08` and alternate entry mode 2
   (`prg.asm:4476–4491`).
2. `Entrance_GameTimerSetup` calls `Setup_Vine` only when that override is
   nonzero (`prg.asm:2368–2379`). Mode 2 uses initial X56, so the generated
   block/vine aligns to X64 (`prg.asm:2306–2353,6233–6246`).
3. With `WarpZoneControl == 0`, underground `VerticalPipeEntry` instead chooses
   alternate entry mode 1 and does not set the vine override
   (`prg.asm:4495–4507`). A raw Up
   input during that forced pipe animation is not a call to `Vine_AutoClimb`.

The calibrated R000 trace records pipe entry at 7172, loading at 7220, and
normal area-$2f control at 7247 with X24/Y176. It has no engine-1 auto-climb
sample during frames 6300–7250. The X24 start agrees with alternate entry
mode 1. The warp-area object stream itself has no vine block
(`levels/objects.asm:318–325`). Therefore the existing E020 attachment setup
cannot simply be appended to R000's faster wrong-warp arrival: the required
entrance vine is absent on that ordinary path.

R000 observations come from the pinned FCEUX E001 trace
`local/experiments/E001/calibration-001/baseline-a/trace.csv`, SHA256
`246a944d4053bf040c174ee5ddcfb4c272f45ea528cc734aa757b742b1097201`.
That trace does not log the override byte itself; the spawn conclusion combines
the observed entry route with the source conditions, rather than claiming a
direct RAM observation of every entry field.

## What is established, and what remains open

[E020's independent replay](../E020-teleport-control/verification/evidence/continuation-summary.json)
measured its real-vine setup arriving in the warp area at 7885 and playable
8-1 at 8605. That is 42 frames faster than its matched normal continuation,
but 672 frames later than R000's 8-1 arrival at 7933. E021's other locations
use legitimate original-start prefixes from a separate warpless movie; their
local outcomes do not remove the route differences above.

No tested application here establishes a full run faster than R000. This does
not rule out a future combination that changes entry state, reaches a different
destination through controller inputs, or improves another route. Such a claim
would need an actual original-start candidate, correct destination evidence,
and a pinned FCEUX finish before 17,868; source plausibility or a local X jump
alone is insufficient.
