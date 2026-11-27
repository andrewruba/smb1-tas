# Final 8-4 room: dormant state and Bowser initialization

**No new concrete controller condition found; stop without a pilot.** This independent freshness check reads E053–E056, `docs/NEXT_RESEARCH.md`, verified source and retained R000 evidence. It adds no controller histories, emulator runs, gameplay state changes or external retrieval. It does not reopen E055 shell/pipe, hidden-block, ordinary startup or any blocked arm.

The final room already advances **2.5pixels per update for all241 transitions from17626 through17867**. An easier Hammer Bro/Bowser passage without a new displacement has no remaining horizontal delay to remove. The ordinary axe predicate is also already saturated vertically: frame17866 is X4802.5625, whereas the foot probe's +12 needs integerX4804 for the axe tile beginning4816. The missing progress is1.4375pixels. E035 already records that threshold; this audit does not turn it into another startup grid.

## 1. Dormant collision aliases do not enable a missing position writer

There are real aliases and retained bytes:

- `HammerThrowingTimer` and `PlatformCollisionFlag` share `$03a2` (`ram.asm:230,434`). The final Hammer Bro is active in slot4 at17589, so its timer accesses `$03a6`. `EraseEnemyObject` does not clear that byte or `Enemy_CollisionBits` (`prg.asm:8208–8218`).
- `Enemy_CollisionBits` can suppress repeat player contact if bit0 survives, but a noncontact player/enemy check clears bit0. Its normal readers gate injury/stomp; they do not write Mario's horizontal position (`10465–10514`). The retained E025 trace does not observe this byte, so no inherited bit value is claimed.
- Platform carry requires dispatch to a platform object and its platform handler (`8164–8205,10077–10111`). The final room's actual active IDs are only5/12/13/21/45: Hammer Bro, Podoboo, plants, flame and Bowser. The source records contain no platform, spring, vine or power-up. Hammer Bro stomp retains ID5 with defeated state32; it does not turn that timer into an active platform-collision reader.

The ordinary room transition cannot preserve earlier platform/cheep state: `InitializeArea` clears memory through `$074b`, including all six enemy flags, collision bytes and frenzy state, then clears the timer array (`2135–2144,2254–2273`). No actual route anchor supplies the different object dispatch needed to consume a dormant timer as player support. Hazard immunity alone would not improve the capped passage.

## 2. Bowser's spare-slot condition is unavailable on this lifecycle

`DuplicateEnemyObj` scans for a zero flag without a six-slot limit (`7505–7538`). A useful new condition would therefore require all six enemy flags already occupied **when Bowser initializes**. The normal parent allocation itself needs an empty ordinary slot. At most four prior ordinary occupants plus the parent fill0–4; the decisive prerequisite is a pre-existing occupant in special slot5.

That prerequisite is absent before the pending Bowser record on the page16 final-room lifecycle:

1. Initialization clears flag5. The parser begins at worldX4096. The earlier Flying-Cheep area command isX3536 and Stop_Frenzy isX3744; `CheckRear/SetBehind` skips those earlier area objects instead of dispatching their frenzy handlers (`2839–2887`). This also excludes the earlier queue-based flying-fish exception recorded in E054. Nothing is carried from water through the memory clear.
2. Final-room area data has two pipes, terrain/end decorations, bridge, axe and scroll control. It has no item/vine/spring/pole/star creator or moving-platform child. The relevant enemy stream is destination4336, Hammer Bro4368, Podoboo4464, flame command4688, Bowser4720, retainer5008. The corrected explicit-page latch is included in the decoder.
3. The flame command is the only local frenzy source. **While Bowser's ordinary row remains pending, slot5 returns at the normal enemy-data restriction before reaching `CheckFrenzyBuffer`** (`6862–6877`, before `6976`). Ordinary slots may create flames, but this does not populate5 before Bowser. Consuming the Bowser record and reaching the stream end would be a different state, not a way to initialize that same pending Bowser afterward.
4. Consequently a normally loaded Bowser can use slot5 for its rear even if all0–4 are full; it does not need to scan beyond5. No earlier long-firebar duplicate, platform child or flying Cheep survives the clear or is created by these final-room records.

The actual load is much sparser. At17756/camera4415, flags are `[1,0,1,0,0,0]` (flame0, Podoboo2). At17757/camera4418 Bowser uses front1 and rear3, leaving4/5 empty. **There is a real transient stale ID:** rear3 is flag129/ID21 on17757, then flag129/ID45 on17758. `DuplicateEnemyObj` copies flag/position but leaves the ID untouched. This does not dispatch a flame: `EnemiesAndLoopsCore` sees the high flag bit, checks the parent and returns without the ordinary ID dispatcher (`6728–6750`); `BowserGfxHandler` explicitly assigns45 before processing the rear on its next update (`9398–9434`). It supplies no extra player update, platform motion or axe recognition.

## Axe/time boundary and scope

The axe is collision metatile `$c5` at worldcolumn301, loaded17773; the final-room terrain set contains no coin/climb/hidden-block tile to provide a new early-exit contact. `PlayerBGCollision` sets its own size-dependent probe index and reads the feet from current player coordinates before checking `$c5` (`11135–11211,12295–12362`). Enemy bounding boxes and stale enemy IDs do not change that calculation. `HandleAxeMetatile` then writes victory mode2 (`11344–11357`). Changing later Bowser defeat/bridge counters would occur after the calibrated endpoint and cannot move that endpoint earlier.

This is a bounded closure of these dormant-alias and duplicate-initialization ideas on the retained final-room lifecycle. It is not a global proof for altered initialization, a newly demonstrated object source or another player-position writer. None of those new prerequisites was found, so **zero new source conditions are proposed for gameplay**.

`audit.py` checks13 source/evidence pins, decodes the room records, verifies the actual spare slot/stale-ID transition in279 observations from final-room control17589 through17867, checks all241 capped position transitions and writes `facts.json`. The earlier visit18 marker includes one departing-water observation17468; it is deliberately excluded rather than treated as final-room inventory. All source anchors refer to the verified `external/smb1-disassembly/src/prg.asm` unless noted.

```sh
python3 experiments/E057-retention-prerequisites/finalroom/audit.py
```
