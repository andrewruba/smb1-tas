# Verified SMB1 game-code reference

The commented game disassembly is available locally in
`external/smb1-disassembly/`. It **reassembles byte for byte to our supplied
Japan/USA PRG0 ROM**: 40,976 bytes, SHA-256
`f61548fdf1670cffefcc4f0b7bdcdd9eaba0c226e3b74f8666071496988248de`.
This verifies the machine code and data; comments still require interpretation.

This is [doppelganger's community disassembly](https://gist.github.com/1wErt3r/4048722),
[reorganized by Xkeeper0 for asm6f](https://github.com/Xkeeper0/smb1), not Nintendo's
original development sources. Game code, graphics, assembler, and generated
binaries remain in ignored external/local directories under their own terms;
our repository tracks provenance and original research notes. Exact revisions,
commands, and verification hashes are in [toolchain.json](../toolchain.json).

## Where to read

| Local reference | Purpose |
| --- | --- |
| `external/smb1-disassembly/src/prg.asm` | Commented gameplay logic |
| `external/smb1-disassembly/src/ram.asm` | RAM symbols and addresses |
| `external/smb1-disassembly/src/levels/` | Level objects, enemies, and route data |
| `local/reference/smb1-disassembly/smb1.lst` | Assembled addresses, bytes, and source |
| `local/reference/smb1-disassembly/smb1.lua` | Generated symbol-to-address assignments |
| `local/reference/smb1-disassembly/smb1.nes.*.nl` | Generated FCEUX symbol files |

The labels below are verified against the byte-identical build. Source links
pin the exact revision rather than following upstream changes.

| Mechanism | Entry address | Source |
| --- | --- | --- |
| Input filtering and update order | `PlayerCtrlRoutine $B0E9` | [prg.asm:4357](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/prg.asm#L4357) |
| Jump and horizontal physics | `PlayerPhysicsSub $B450`, `X_Physics $B51C` | [prg.asm:4886](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/prg.asm#L4886) |
| Foot collision and vertical pipe entry | `DoFootCheck $DCF6`, `HandlePipeEntry $DEE8` | [prg.asm:11180](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/prg.asm#L11180), [11497](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/prg.asm#L11497) |
| Collision ejection and camera suppression | `ImpedePlayerMove $DF4B`, `ScrollHandler $AF93` | [prg.asm:11547](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/prg.asm#L11547), [4165](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/prg.asm#L4165) |
| Destination loading | `ProcessEnemyData $C144`, `ParseRow0e $C231` | [prg.asm:6858](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/prg.asm#L6858), [6996](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/prg.asm#L6996) |
| Cannon spawning | `ProcessCannons $B9BC`, `BulletBillHandler $BA33` | [prg.asm:5665](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/prg.asm#L5665) |
| Calibrated internal finish | `HandleAxeMetatile $DE0E` | [prg.asm:11344](https://github.com/Xkeeper0/smb1/blob/1cc3c92cbbe8cda44903657f3da332688e806a89/src/prg.asm#L11344) |

For the tested update-order, fractional-force and collision interactions, read
[the acceleration reference](ACCELERATION.md). It distinguishes reusable local
mechanisms from verified room and full-run savings.

## What this changes about the next search

These are code observations and experiment directions, not new speedups.
The [E006 movement profile and ranked hypotheses](../experiments/E006-baseline-profile/HYPOTHESES.md)
refine them using baseline evidence, including precise camera thresholds and
longer-range cannon cooldown history. Allocate an experiment before trying a
new direction, and score the downstream outcome.

**Independent Down-only pipe pulses.** `PlayerCtrlRoutine` clears both effective
horizontal and vertical direction bits when Down and a horizontal direction are
held while `Player_State == 0`. Thus adding Down to a movement mask can remove
the very pipe-entry request we intended to send. `HandlePipeEntry` requires
an effective Down bit and right/left foot metatiles `$11` / `$10`, then sets
`ChangeAreaTimer=$30` and engine routine 3. The foot-collision path must reach
that handler too. A useful experiment would independently vary a dedicated
Down-only pulse and the preceding collision alignment instead of coupling it
to the end of an LR sequence or broadly overlaying Down.

Watch `$001D` (player state), `$000B/$000C` (filtered directions), position,
vertical speed, and the two foot tiles at the handler. `$00/$01` are temporary
scratch bytes there, not stable end-of-frame foot-tile fields. E002 did overlay
Down on some movement inputs; this code identifies a possible confound, but
its existing trace does **not** establish when that ground-state branch ran.
Do not rewrite its measured result as proof of this explanation.

E005 has now [tested independent Down-only pulses](../experiments/E005-down-only-pulses/README.md)
with the approach/steering fixed: no earlier water arrival in its bounded grid.
This resolves that narrow proposed search, not all approach/contact states.

**Create a different walljump contact state.** Outside water, a fresh A edge
must find the grounded state to start a jump. The foot-collision path can create
that state when vertical speed is nonnegative and its returned Y low nibble is
below 5. E003 kept the original approach jump and hold length fixed; changing
that earlier jump or contact fraction could produce a different grounded frame.
This is a wider setup hypothesis, not evidence that a faster walljump exists.
Read `CheckForJumping` and `LandPlyr` with the approach trace before searching.

**Grounded running-state setup.** The grounded run path checks that effective
Left/Right bits equal the moving direction; B then refreshes `RunningTimer`
with 10. Facing opposite the movement direction doubles the selected friction
adder. Grounded/jumping state and speed thresholds also change the chosen speed
limits and acceleration. This gives concrete state conditions to target around
the landing transition, rather than moving a fixed RB/L pattern by a few frames.
E004's narrow grid did not test arbitrary sustained B/direction patterns.
Watch `$001D`, `$0033`, `$0045`, `$0700–$0703`, and `$0783` before physics.

**Wrong-warp parser timing.** Side collision can eject Mario by a pixel, zero
horizontal speed, and set `SideCollisionTimer=$10`; the scroll handler suppresses
scroll while that timer is nonzero. Destination row-$0E objects are parsed from
the enemy/object stream and write `AreaPointer`/`EntrancePage`. The parser's
right boundary is derived from screen position, so camera/position separation
and parser progress are the setup variables. An experiment could vary an earlier
collision to alter destination-load timing, then follow through the pipe.
Watch camera, `$0785`, `$0739` (enemy data offset), and `$0750/$0751` together.
The resulting destination and playable arrival are the objective, not X alone.

Vertical pipe entry still calls `ScrollHandler` (`prg.asm:4495`), and enemy/event
processing can continue during the animation. The destination globals are read
when `InitializeArea`/`GetAreaDataAddrs` loads the new area; ordinary vertical
entry does not copy them into a private destination at the Down press. Therefore
trace destination changes through the full pipe animation. A promising question
for **4-2's rightward entry** is whether parser timing can change during entry;
we have not shown that this is useful or saves time. New enemy/event parsing is
also gated when `AreaParserTaskNum & 7 == 7` (`prg.asm:6734`).

For a separate 8-2 direction, cannon processing visits the first three enemy
slots and only attempts a new spawn when a slot is free. Earlier enemy occupancy
is therefore a concrete setup variable for the Bullet Bill flagpole trick.
Changing the final bounce inputs alone does not explore that setup.

[E013's firing experiments](../experiments/E013-bill-direction/README.md) confirm
that direction comes from Mario's position when the Bill initializes, with a
proximity rejection zone. A reused enemy slot also retains its horizontal
fraction, producing a measured half-pixel projectile lead. An upper shot fired22
frames earlier, but none of the changed continuations reached8-3 earlier. The
remaining narrow lead is freeing slot1 for its lower-cannon selection at12223
while preserving the required Mario position and zero cannon cooldown.

## Restore and verify

From the repository root on a Mac with Clang, using absent clone destinations:

```sh
git clone https://github.com/Xkeeper0/smb1.git external/smb1-disassembly
git -C external/smb1-disassembly checkout --detach 1cc3c92cbbe8cda44903657f3da332688e806a89
git clone https://github.com/freem/asm6f.git external/asm6f
git -C external/asm6f checkout --detach fd03633e7bf2612d7485280b291f9089197ae74b
clang -O2 -o external/asm6f/asm6f external/asm6f/asm6f.c
mkdir -p local/reference/smb1-disassembly
(cd external/smb1-disassembly && ../asm6f/asm6f -n -f -L smb1.asm ../../local/reference/smb1-disassembly/smb1.nes ../../local/reference/smb1-disassembly/smb1.lst)
cmp 'roms/Super Mario Bros. (Japan, USA).nes' local/reference/smb1-disassembly/smb1.nes
shasum -a 256 local/reference/smb1-disassembly/smb1.nes
```

The direct assembler invocation avoids the upstream build script's mismatched
test filename. Generated ROMs are local verification artifacts; keep using the
original supplied ROM for experiments. No shared harness or timing tool was changed.
