# Warp selector and shared bonus-room follow-up

Read-only source/evidence audit; **zero new controller histories and zero emulator runs**. The accompanying `facts.json` pins fourteen source/evidence inputs, inventories the relevant ROM records, and hashes nineteen selected historical states. No parked late 4-2 roof work or external retrieval was performed.

## Result and scope

No finite new input pilot is justified by the ordinary 1-2 selector lifecycle. A world-8 warp requires a missing writer/state prerequisite: selector low bits 2, or entry into the ground warp area with a nonzero world number. Ordinary input timing, object-slot pressure and delaying the existing selector object do not themselves provide either prerequisite. This is a scoped source conclusion, not a proof against every abnormal state writer or all alternate routes.

## Exact selector writers

`WarpZoneControl` is RAM `$06d6` (`ram.asm:189`). `HandlePipeEntry` indexes the warp table by `(control & 3) * 4`, plus 0/1/2 according to Mario's low X (`prg.asm:11515–11534`). The three defined groups are:

| Low bits | Left | Middle | Right |
| --- | --- | --- | --- |
| 0 | world4 | world3 | world2 |
| 1 | table value `$24`, world index35 | world5 | table value `$24`, world index35 |
| 2 | world8 | world7 | world6 |

Control0 itself skips warp processing. Low bits3 would read beyond these three groups; this audit does not grant that value or speculate about its results. Table bytes are at `prg.asm:1104–1107`.

The two direct ordinary selector writers are:

1. `ScrollLockObject_Warp`, `3118–3137`: stores4 when WorldNumber=0; otherwise stores5 in underground/water/castle and6 in ground AreaType1. It also toggles ScrollLock. An offline scan of every object stream finds this record only in `L_UndergroundArea1`, `L_UndergroundArea2` and `L_GroundArea16` (the4-2 ground warp area).
2. `WarpZoneObject`, `5357–5365`: requires ScrollLock and `(Ylow & Yhigh)==0`, clears ScrollLock, increments the selector, then erases its own enemy object. The 1-2 enemy stream has exactly one ID `$34`, bytes `27 b4`, offset42, worldX2848 (`enemies.asm:205–211`). Its initializer is `NoInitCode` (`7046–7104`), so spawning leaves Enemy_Flag set and advances the data offset (`6968–6975`, `7024–7029`). A full slot buffer can delay its loading; it does not multiply this record. The ordinary frenzy spawners do not request ID `$34`.

The area record is also consumed once: `StrAObj` advances AreaDataOffset before dispatch (`3012–3021`), and this handler does not install an object length for repeated execution. The only explicit enemy-data rewind is castle loopback (`6762–6789`); its world matching table contains world indices3,6,7, never0 (`6753–6757`, `6792–6805`). Normal moving left does not rewind the stream. Area initialization clears `$06d6` and the loader state (`2135–2145`, `2254–2273`), so reentry cannot accumulate increments across visits.

For a fresh world-1 visit, before its first warp selection, even granting arbitrary ordering of the single increment and the one area write produces only0/1/4/5. Thus no low-bits2 selector is supplied.

## Immediate WorldNumber change does not supply a second selection

A warp changes WorldNumber and AreaPointer on the initial Down frame (`11529–11540`), before the48-frame descent. That race deserves separate checking. AreaType, however, changes through `GetAreaType` (`3955–3961`) when the next area is initialized; changing AreaPointer alone does not convert the current underground area into ground.

If a pipe is entered before the final area writer, nonzero selector1 has already consumed the one increment. A delayed final writer can then store5 after WorldNumber changes, but there is no remaining increment to turn5 into6. If the area writer ran first, it has already been consumed; the remaining single increment can at most change4 to5. Engine3 cannot revisit `HandlePipeEntry`: vertical descent only moves Y/calls ScrollHandler, and background collision rejects engines0–3 (`4495–4527`, `11100–11109`). This excludes a second ordinary selection during the same descent. It does not assume that all these generous orderings are physically reachable.

The ground warp area is pointer `$2f` (bit7 ignored by area addressing). Scanning all row-$0E destination records finds only one entry into it: 4-2's `1e 2f 60` at commandX528, world-index3, entrance0 (`enemies.asm:214–220`). `ParseRow0e` requires that world match (`6997–7013`). No world-1 destination record supplies this area. Title continue/world select and two-player transposition consume already-earned world state; they do not synthesize world8 from the known fresh R000 start (`401–433`, `617–645`, `2479–2526`). This audit does not claim a global route-time lower bound for visiting other normal worlds.

## Historical controls, not new trials

| Movie/frame | Camera | Selector | World index | Engine | Next pointer |
| --- | ---: | ---: | ---: | ---: | ---: |
| R0003544 |2498|0|0|8|37|
| R0003545 |2498|1|0|8|37|
| R0003719 |2815|1|0|8|37|
| R0003720 |2816|4|0|8|37|
| R0003766 |2816|4|3|3|34|
| E011 Minus World3767 |2814|1|35|3|1|

R000 reaches4-1 control3981; the retained known Minus World history reaches underwater world-index35 control4014. E012 independently FCEUX-verified that destination. These controls establish the measured0→1→4 route and the known table-blank effect, not all timing permutations. E017's repaired1-2 selector route already ties3981. Repeating those clip/return grids would not address the missing selector writer.

## Distinct shared-room route prerequisite

The common underground bonus stream contains a world-1 return to pointer `$a5` at commandX272, entrance10, followed later by a world-1 return to pointer `$40` at commandX784, entrance7 (`enemies.asm:223–227`). The latter is the1-2 underground area despite bit7 differing from the ordinary `$c0` pointer. If reachable from1-1's bonus visit before exiting, that would be a distinct room bypass; it is not a selector-number trick.

The normal loader boundary is `floor((camera+303)/16)*16` (`6879–6944`), so the later record requires camera≥481. R000's first bonus room instead has camera0/ScrollLock1 at655,708,733,766,925 and926; pointer165/entrance10 and EnemyDataOffset11 remain selected. The room's ordinary ScrollLock record is loaded during initialization, and ScrollHandler rejects scrolling while locked (`4165–4172`). This bonus stream contains no ID `$34` to clear the lock, no flagpole to invoke PlayerEndLevel's unlock, and no already-reachable later lock toggle. Side-pipe entry does not override ScrollLock. A hypothetical collision displacement alone would therefore not load the later destination.

The minimum useful reopening condition is concrete: demonstrate a controller-reachable ScrollLock clear or different camera/loader writer in this first bonus room, preserving a usable exit and WorldNumber0. No such state is supplied by the existing E011/E012/E017/E033 evidence or the ordinary handlers inspected here. No extra input family was defined.
