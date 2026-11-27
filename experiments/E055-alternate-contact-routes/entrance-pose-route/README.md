# 8-4 entrance-pose and destination-latch audit

Read-only source and retained-evidence audit. **Zero new controller histories, emulator runs or external retrievals.** Required workflow/timing/source references, E033's entrance prerequisites, E039's completed turn-back search and the previous powered-transition audit were read first. `facts.json` pins twelve inputs and the two compact CSV outputs. No previously stopped review or parked late4-2 investigation is resumed.

**Result:** no new input pilot is justified by ordinary pipe/piranha overlap or by changing the loaded destination during emergence. The useful missing prerequisite is an actual writer that selects a different entrance mode while retaining water destination2/0, or that supplies castle entrance16 before the water section. Neither follows from the current source handlers or retained states. This is not a global route-optimality claim.

## 1. Destination and emergence pose are separate state

`ParseRow0e` writes only `AreaPointer` and `EntrancePage` after matching WorldNumber (`prg.asm:6997–7013`). It does not change AreaType, player coordinates, entrance mode or the active level data pointers. `GetAreaType` and `GetAreaDataAddrs` select the actual loaded area during initialization (`3955–4056`).

At `InitializeArea`, a nonzero AltEntranceControl copies EntrancePage to ScreenLeft_PageLoc/CurrentPageLoc (`2135–2152`). Later `Entrance_GameTimerSetup` copies that already-selected screen page to Player_PageLoc and writes the starting X/Y, grounded state, facing, collision and swimming state (`2319–2356`). Initialization also clears incoming subpixels, speeds and normal physics state (`2135–2145`, `2254–2273`).

| AltEntranceControl | Starting low X | Starting Y | Ordinary producer |
| --- | ---: | --- | --- |
|0|40|destination header|ordinary level start; warp-zone pipe |
|1|24|destination header|non-castle, non-warp vertical pipe |
|2|56|240|castle vertical pipe, side exit, or vine transition |
|3|40|0|cloud-area downward exit |

The exact tables/selection are at `2304–2355`. Mode2 with JoypadOverride0 subtracts one from Y each entrance update and becomes engine8 once Y<145 (`4286–4314`). It therefore reaches Y144 after96 updates from Y240. Facing is set right again when control begins (`4338–4347`). Changing incoming facing, height, fraction, speed or choice of pipe wall does not select another emergence side.

The water header is `49 0f` (`levels/objects.asm:504–509`): header entry index1 would mean Y32 for modes0/1. Thus a genuinely reachable mode1 water entry would avoid the96-frame upward emergence and create a different starting pose; its actual falling/startup and route payoff would still require measurement. No such entry-mode writer is established from the castle route. This conditional difference is a concrete target, not a claim of a90-frame saving.

## 2. Exact reroute deadline: before the last descent update

Vertical entry unconditionally writes ChangeAreaTimer48 on the Down/contact frame (`11497–11513`). On each subsequent descent, it moves Y, calls ScrollHandler and selects its next entry mode. For the existing castle area with WarpZoneControl0 it chooses mode2 (`4495–4507`). Side exit also chooses2 (`4517–4523`).

The destination can change during the descent, but the final decrement has a precise boundary. On entry+48, `ChgAreaMode` sets major task0 (`4520–4529`), and `GameCoreRoutine` returns before enemy processing because the task is now below3 (`4080–4090`). There is no final-frame `ParseRow0e` opportunity after that mode change. Initialization on the following update latches the destination/page. The ordinary last enemy-parse opportunity is entry+47. This strengthens the earlier E033 description without reopening its already-closed earlier-mouth geometry.

Once the new area's page and data have been loaded, later pointer changes describe a future transition. They do not move an entrance already underway. Retained R000 demonstrates this directly:

| Frame | Engine | Mutable next pointer/page | Actual player page, X, Y |
| --- | ---: | --- | --- |
|16184|3|101/12|page9, X2436.25, Y64 |
|16232|3, task0|101/12|page9, X2436.25, Y112 |
|16258|7|101/1|page12, X3128, Y240 |
|16259|7|229/7|page12, X3128, Y239 |
|16354|8|101/12|page12, X3128, Y144 |

Similarly, the final entrance is already on page16 while the next destination fields cycle through1/7 during emergence. Reading a changed EntrancePage at that point as a new current spawn would be incorrect. The saved35-row table preserves these observations and the task0/init boundaries.

## 3. Why simultaneous piranha/pipe contact does not select a new pose

The player routine performs background collision before GameEngine processes enemies (`4409–4416`, `4080–4100`). Landing on the two pipe-top tiles with Down selects engine3 immediately (`11223–11233`, `11497–11513`). `PlayerEnemyCollision` then rejects every engine except8 before handling piranha or power-up contact (`10468–10504`). An ordinary piranha cannot replace that just-selected pipe transition on the same frame. It also cannot interrupt engine7 emergence before it becomes engine8.

On the exact update that PlayerRdy sets engine8, later ordinary enemy collision can in principle run again. That is after the96 emergence updates have already occurred, so it cannot shorten them. Piranha contact injures/kills; it is not a stomp/position writer (`10508–10524`). This does not rely on a particular plant movement phase or on assuming that the plant is always hidden.

The post-landing side checks do not provide a side-pipe mode swap either: `ChkGERtn` allows engine8 only, rejecting a newly selected engine3 (`11316–11325`). A climbable side contact is a separate code path, but the relevant8-4 area streams contain no vine producer or flagpole at these pipe mouths. Hammers/firebars are special transition hazards; the previous powered-transition audit already records their different guard and the missing useful nearby overlap/recovery. They are not an ordinary piranha exception.

## 4. Missing alternative-mode writers

- **Mode1:** vertical entry determines it from the current AreaType, not the newly selected AreaPointer. A last-moment castle→water destination change leaves current AreaType3 until after mode2 is selected. The next initialization happens too late to affect that selection.
- **Mode0:** a nonzero WarpZoneControl makes vertical entry choose0, but HandlePipeEntry also consumes the warp table. The previous selector audit found no ordinary castle producer: the selector is cleared on area initialization, the three area-record writers exist only in the1-2/4-2 warp areas, and8-4 has no ID52 warp object. No controlled mode0/water2 combination is supplied.
- **Mode3:** CloudExit requires CloudTypeOverride. That field comes from the area header; both `L_CastleArea6` (`5b 06`) and `L_WaterArea3` (`49 0f`) have no cloud override (`4034–4047`, `4437–4472`). Falling below a normal castle/water area follows death handling instead.
- **Vine emergence under mode2:** JoypadOverride survives the low-memory clear, but the gameplay producer is Vine_AutoClimb's fixed Up override, and PlayerRdy clears it. The audited8-4 streams provide no vine setup; holding Up on the controller does not write this override (`4476–4491`, `4338–4347`). An unspecified earlier retained override is not an original-start prerequisite.

Large-platform collision is not protected by the ordinary engine8 enemy guard, so this audit does not assert that all possible engine7 coordinate changes are forbidden. The actual water entrance contains no platform; the current castle emergence locations likewise do not supply a nearby carrying platform. Area initialization clears old enemy objects. A real exceptional position writer during emergence would need its own demonstrated geometry and remains outside this scoped conclusion.

## 5. Route-record and later-mouth alternatives

The decoded matching-world records in `route-records.csv` show that the castle stream offers return pages1,7,12 and water pointer2/page0. **It has no castle page16 destination.** The final-room entrance16 comes from the water stream's `2e 65 f0` at commandX1056 (`levels/enemies.asm:244–249`), requiring camera≥753 under the ordinary loader boundary. Changing which castle pipe is used does not generate that missing page16 value. This is a statement about these normal destination streams, not a proof against physically bypassing the castle loop system through some different mechanism.

There is another ordinary usable pipe farther right in the third room: X3648–3679, topY128, versus the current X3392–3423/topY112. The earlier nearby pipes3120 and3264 are decorative12/13 tops, as is the water entrance pipe48. The far pipe can use water2/0 once selected, but it is not an earlier route from the measured setup. From R000's16449 X3323.25, granting instantaneous raw40 and ignoring all vertical constraints still needs `ceil((3652−3323.25)/2.5)=132` updates to its earliest foot alignment, or entry≥16581. The current return entry is16549. This32-frame lower deficit applies to that measured branch with ordinary horizontal movement, not to an unmeasured displacement writer.

E039 already checked64 selected, distinct full entry states with X3396.0625–3404.9375, eleven leftward speeds and all three facing values. Recomputing its retained selection table confirms **all64 take170 frames from entry to correct water control**. This is old native evidence, not a new test or a proof that the finite beam exhausted every controller state. It is consistent with the source's pose reset and fixed mode2 schedule.

## Decision and reopening gate

No further normal timing/Down/plant-overlap family is proposed. A useful new pilot first needs an original-start, controller-reachable writer that either (a) produces water2/0 with AltEntranceControl other than2 at initialization, (b) moves the mode2 player to the ready height earlier during emergence, or (c) supplies castle entrance16 without traversing the water destination record. A two-history overlap/no-overlap comparison could then measure the exact writer, correct room/control and full added setup cost. At present these are precise missing prerequisites, not reachable candidate schedules.
