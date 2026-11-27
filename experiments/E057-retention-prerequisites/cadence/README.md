# Affordable 4-1 cadence writers: source and retained-state audit

**Zero new input histories or emulator frames.** This is a bounded audit of
ordinary R0004-1 item/object writers, not optimization of the delayed donor.
`facts.json` records source/evidence hashes and the measured timer changes.
The verified source is `external/smb1-disassembly/src/prg.asm`.

## Result

No new late, input-reachable cadence reset is established. The special-slot
alias is real, but the ordinary item sources cannot cheaply be carried into
the ending terrain. A future proposal must supply a **different reachable
slot5 erase/reset**, or demonstrate an affordable combination of much larger
Mario/camera separation and changed Lakitu position. The present audit does
not allocate a pilot or claim that every controller history is excluded.

## Actual timer history and additional checks

FrenzyEnemyTimer `$078f` is EnemyFrameTimer+5 (`ram.asm`70–71). Complete saved
R000 RAM through the4-1 ending confirms the following premature timer clears:

| Frame | Before → after | Special slot | Following birth |
| --- | --- | --- | --- |
|4653|87→0|1-up, ID46/type3, erased atX1493/camera1566|4654|
|5008|31→0|mushroom, ID46/type0, erased atX2380/camera2453|5009|

There is no third premature decrease through5450. Ordinary nonzero countdown
updates subtract one. The observed reset-to128 at4611 is **not a birth**: Mario
isY33, all ordinary slots except Lakitu are empty, and no egg is enabled.
`LakituAndSpinyHandler`7260–7266 reloads the timer before `CreateSpiny`7300–7306
rejects playerY<44. Thus a reload, a spawn attempt and an actual birth must be
counted separately. Avoiding that earlier rejection could add an earlier egg;
it is not a demonstrated late retained occupant, and the subsequent4653/5008
resets remain independent phase changes.

The late mushroom is revealed4931 atX2368, becomes mobile4996, and moves right
at raw16 (one pixel/update). It reachesX2380 as offscreen cleanup erases it5008.
This is an offscreen lifetime effect, not a power-up collection in R000.

## Writer inventory and scope

| Writer / source lines | Value | Can it supply a new ordinary4-1 late reset? |
| --- | --- | --- |
|NMI `DecTimers`121–139|−1, stops at0|No. Pause/master timer suppress updates, not multiply them.|
|`InitializeArea`2135–2144|0|New area initialization also resets the retained object setup; not a pack-preserving reset.|
|`LakituAndSpinyHandler`7260–7266|128|Only when timer is already0; slot5 itself is explicitly excluded. Multiple empty slots do not produce simultaneous births.|
|`InitFlyingCheepCheep`7414–7422|16/96/32/72|Requires that different frenzy object source; not present in4-1's loaded object/enemy route.|
|`InitBowserFlame`7557–7576|flame cadence|Requires Bowser/flame source absent here.|
|`InitFireworks`7640–7644|32|Ending/fireworks source, after the preflag slot-pressure prerequisite. It requires timer0.|
|`BulletBillCheepCheep`7693–7740|32|Different frenzy source, absent from4-1; also first requires timer0.|
|`EraseEnemyObject`8208–8218|0 indexed byX|This is the concrete alias writer when **X=5**. Ordinary slots0–4 clear their own timers.|
|`SetupBB`5755|10 indexed|Cannon processing uses slots0–2; it does not write the alias.|
|`InitBowser`7518, Bowser-facing9295|32 indexed|Requires Bowser in that slot, absent here.|
|`HJump`8311 / hammer throwing9351|jump/throw cadence indexed|Requires Hammer Bro in that slot, absent here.|
|`RiseFallPiranhaPlant`9769|64 indexed|Ordinary plant allocation is restricted to slots0–4; no ordinary4-1 slot5 plant path established.|

`ProcessEnemyData`6864–6876 rejects ordinary sixth-slot allocations except
special ID46; the frenzy queue is a separate path, so this is not described as
an unconditional ban on all slot5 objects. In4-1 the observed/decoded queue
event is EndFrenzy, whose code7874–7890 clears its flag and frenzy buffer and
marks Lakitu stopped. It does **not** call EraseEnemyObject or clear `$078f`.

`FlagpoleObject`3544–3567 writes ID/position/flag5 but not its frame timer.
`FlagpoleRoutine`5466–5517 changes slide/ending state and draws the flag; it
does not erase5. `KillEnemies`3143–3154 and `KillAllEnemies`9251–9260 start at
slot4, so neither supplies a special-slot clear. The latter also removes the
ordinary pack. Castle-star creation could use5 only after the five-slot
prerequisite is achieved; using it as the missing earlier reset is circular.

`SetupPowerUp`6049–6082 writes the special object without clearing its frame
timer. Collection or offscreen erase can clear it later. Re-hitting the same
item block does not recreate the item: its replacement becomes used block$c4
(`PlayerHeadCollision`6151–6202 and replacement6449–6474). The temporary$23 is
also solid. Neither the reveal nor repeated bumps supply an arbitrary repeated
reset. A vine's eventual erase could clear5 in another setup, but no vine item
exists in the captured4-1 route; this does not reopen any parked vine work.

## Quantitative late-item prerequisite

The E025 loaded-column inventory contains exactly these item tiles in4-1:
X400/Y144$c1 mushroom, X1472/Y80$60 hidden1-up, X2368/Y144$c1 mushroom.
There is no loaded star/vine item. The later X3520/Y144$58 dispatches CoinBlock,
so it cannot create a new special-slot power-up. These are loaded-map facts,
not a claim about another area or hypothetical altered parser history.

For the ordinary latest mushroom, grant more than the actual route supplies:

- Start from actual control3981 X40. Ignore startup acceleration and every
  obstruction; grant capped2.5px/update to minimum head alignmentX2360.
  Reveal cannot precede3981+ceil((2360−40)/2.5)=**4909** under that envelope.
- Grant instant emergence and uninterrupted rightward movement at1px/update,
  with any initial subpixel. At the generous previously derived middle-wrap
  contact deadline5517, its integerX is at most2368+(5517−4909)=**2976**.
- Power-up offscreen cleanup requires integerX≥camera−72. Therefore it cannot
  remain alive beyond **camera3048** by5517. Retaining it to camera3200 would
  require itemX≥3128 and at least4909+(3128−2368)=**5669**, already152 frames
  beyond5517, even before actual emergence delay, reversals or item hazards.

Source: mushroom emergence/motion6095–6127, ordinary movement6487 onward,
power-up offscreen call6137 and cleanup10168–10218. The initial source block
and item preserve a fractional coordinate, which is granted here; the integer
bound does not discard a possible carry. Earlier item locations are weaker
under the same speed envelope. A powered flower is stationary and does not
improve this carrying bound.

This rules out simply delaying the known item erase until the ordinary ending
camera. It does **not** rule out a reset at a much earlier camera while Mario
and Lakitu somehow occupy useful late positions. That alternative must pay for
its extra separation/position setup and retain four Spinies through actual star
allocation. No such affordable state is in the audited traces. A new item
position writer, different frenzy source or different area initialization is
outside this ordinary bound and would need its own concrete reachable setup.

The next useful evidence would therefore be a timed special-slot reset with
actual late Lakitu/Spiny positions and an affordable original-start path—not
another wait-length or128-frame cadence grid.

## Offline reproduction

Run the adjacent `audit.py` from any working directory. It discovers the
repository through `AGENTS.md` and `toolchain.json`, verifies all10 frozen input
hashes, then requires a byte-for-byte match with `facts.json`. Its optional
`--write` regenerates only that adjacent JSON, after the same pin checks.
The preserved shape is1470 consecutive RAM samples,17 selected states,
13 timer deviations (two premature clears),12 symbolic timer-store sites,
three item tiles and the five-field conditional item bound. Source contexts
and reachability qualifications remain this note's analysis; matching a store
instruction alone is not proof it can execute in special slot5 on4-1.
