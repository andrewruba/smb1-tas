# Missing pole flag: controller-reachable slot pressure

Read-only source and retained-evidence audit. **No emulator runs or input histories are added.** `facts.json` pins16 inputs. The CSVs retain five actual star loads, ten4-1 Spiny lifetimes, thirteen full-RAM timer samples and six states from the original-start FCEUX-verified E016 slot3 route.

## Mechanism and allocation order

`CastleObject` calls `FindEmptyEnemySlot` and writes the star unconditionally (`prg.asm:3310–3327`). The allocator scans only slots0–4 and returnsX5 when they are all occupied (3472–3484). Therefore five occupied normal slots can make the star replace pole-flag ID48 in special slot5 with star ID49. `FlagpoleSlide` then takes `NoFPObj`, advancing engine4 to5 without the ordinary slide update (4628–4647). This audit addresses how to reach that slot state; the independent ending-payoff review owns the conditional savings and timer deadlines.

Normal enemy-data loading excludes slot5 except the explicit special record path (6862–6877). Cannon processing uses only0–2 (5665–5722). Ordinary enemy duplication and hammer/misc objects do not create extra normal slots. A late overwrite after the flag is grabbed has a stronger requirement: `FlagpoleCollision` calls `KillEnemies` for cannon Bill ID51 before the later castle parse (11396–11404;3142–3152). Thus Bills can supply pre-grab pressure but cannot supply the same late-overwrite state.

## Actual baseline star loads

| Level | Star creation | Camera | Star slot | Other normal occupants |
| --- | ---: | ---: | ---: | --- |
|1-1|1229|2913|0|none|
|4-1|5362|3338|2|Spiny0X3268, Lakitu1X3329|
|8-1|10285|5761|0|none|
|8-2|12415|3201|3|Bill0X3342, demoted Koopa1X3148, Bill2X3304|
|8-3|14461|3233|0|none|

These are after-frame observations, not assertions that every hypothetical prior allocation has the same slot order. The complete rows are in `star-occupancy.csv`. Existing baseline ending occupancy is nowhere close to the five-slot prerequisite except8-2's three objects;4-1 supplies a repeatable source of additional objects.

## 8-2: retained slot3 setup is real, fifth occupant is missing

E016's `upstream-slot3-lower-tie.fm2` is already original-start FCEUX verified through12300. It puts the final paratroopa into slot3 on12208, keeping slots0–2 available for cannons. Its lower Bill flies12225, upper12243. This is useful input-reachable slot diversity, not a completed star-pressure setup.

The remaining slot4 Buzzy begins at encodedX3024 (`E_GroundArea19`, enemies.asm175–182). It is still X3030/Y184 on12270 in the retained route, then clears12271 atcamera3105. In R000 it clears12270. At the necessary star-camera3200, an ordinary Buzzy needs integerX>=3127 to survive the carry-sensitive left offscreen bound (10168–10212).

Kicking that grounded Buzzy does not supply the missing travel: loaded column3056 has cannon tiles64atY160/192 and65atY176, with continuous floor208 on both sides. The enemy's forward(X+16,Y+20) sample sees the solid row192 cannon before moving (11845–11892); the nonsolid exceptions do not include64/65 (11971–11982). A shell reverses horizontally rather than jumping. This closes the simple kick-and-follow continuation, not hypothetical new vertical displacement. The two late Goombas at2944/2976 face the same cannon after falling to the floor. The only ordinary enemy record beyond this barrier is the final paratroopa at3248; the stream then ends. Earlier jumping Koopas would require separately demonstrated transport across hundreds of pixels. No cheap second noncannon occupant was identified.

Even three Bills plus the paratroopa are only four slots. The ordinary pre-grab8-2 proposal therefore lacks one occupant; the late-overwrite proposal loses its Bills at the grab and is still farther from the prerequisite.

## 4-1: Spiny cadence and the actual shared timer

The final live non-Lakitu record is the plant atX2616; it cannot remain near star-camera3328+ under ordinary offscreen cleanup. Five normal slots would therefore require Lakitu plus four Spinies, unless a new ordinary object source is demonstrated.

`LakituAndSpinyHandler` sets FrenzyEnemyTimer128 and creates a Spiny at Lakitu's X, initially with zero horizontal speed and upward velocity−3 (7260–7359). On landing, a normal Spiny receives raw8 horizontal speed, with direction determined by the player/parity (11785–11810). Existing late births are:

| Birth | Birth X | Last recorded frame / X | Clear |
| --- | ---: | --- | ---: |
|4910|2382|5018 /2408|5019|
|5009|2632|5108 /2633|5109|
|5137|2949|5235 /2950|5236|
|5265|3268|5363 /3269|5364|

**128 frames is not an unconditional global spawn-spacing bound.** FrenzyEnemyTimer=$078f aliases EnemyFrameTimer+5 (`ram.asm:70–71`), and `EraseEnemyObject` clears that indexed timer (8208–8218). Full RAM shows slot5 power-up46 andtimer31 at5007, erasedslot5/timer0 at5008, then a new Spiny/timer128 at5009. Thus the5009 birth is only99 frames after4910. This is an observed controller-reachable special-slot interaction; the supplied table records the exact bytes.

The last actual power-up block isX2368/Y144, tile$c1. The laterX3520/Y144 tile$58 dispatches CoinBlock, not a power-up (`BrickQBlockMetatiles`6304–6309; BumpBlock6249–6291). No later item reset was identified. `FlagpoleObject` sets position/ID/flag5 but does not clear its timer (3544–3567).

R000 sets Lakitu's state1 at5309/camera3206, clearing the frenzy buffer. `AreaFrenzy` queues Stop_Frenzy (3156–3174); `ChkEnemyFrenzy` consumes the queue before the normal slot5 restriction (6844–6853), and `EndFrenzy` marks Lakitu stopped (7874–7890). Merely occupying0–4 does not necessarily block this queue while special slot5 is still empty. Pole-flag creation is later,5324.

For precise offscreen accounting, Spiny18 and Lakitu17 take the camera−72 bound, whereas Buzzy2 takes camera−73. Baseline camera3338 therefore requires SpinyX>=3266. Even granting the earliest ordinary star parser camera3328 givesX>=3256.

The two earlier *measured* Spiny starts cannot just be retained by turning them right: grant instant raw8 movement for every update through the independent middle-wrap deadline5517. Birth5009/X2632 reaches at most2886; birth5137/X2949 reaches at most3139. These bounds concern those saved birth states only; they do not fix Lakitu's X under a different earlier controller history. The last measured birth5265/X3268 is useful, but three further ordinary128-frame births would be5393/5521/5649. This does not fit the pre-overwrite no-wrap contact deadline5434 or middle-wrap deadline5517. Arbitrary Lakitu overshoot, another timer reset, altered parser timing and earlier source changes are outside this limited arithmetic.

## Small delayed diagnostic under review

A proof-of-mechanism fixture could deliberately stop before EndFrenzy, wait for four Spinies, then advance to the castle star. The candidate starting state is R0005285: X3258.0625/Y176, grounded/raw40/force156, camera3146, RB held; Spiny0 is still an egg atX3268 and Lakitu1 isX3321/Y40. Neutral braking should stop before camera3200, but its exact resulting state is not replayed here.

A fixed wait alone is not a justified pilot: Mario may be hit when the egg falls, and the earliest Spiny can reach the stairs, reverse and leave the star's required left boundary before the fourth birth. An independent source review is checking whether a short fixed avoidance/retention macro can make at most eight diagnostic histories credible. No masks are approved by this note, and any delayed success would be explicitly separate from a timing candidate.

## Scope

No five-slot original-start ending has been demonstrated. The new facts are the reachable E016 slot3 allocation, the cannon barrier to its simple Buzzy continuation, and the observed special-slot timer reset that accelerates a Lakitu spawn. A practical pilot needs all five occupants alive at the actual castle allocation, then the predicted NoFPObj transition; a timing claim additionally needs the comparable next-section boundary.

## Better diagnostic setup: attributed donor staircase state

The existing unchanged Mars608/HappyLee donor from TASVideos10180S (published6972M) has a verified upper-stair state before EndFrenzy: **7469 X3416.5/Y64/ground, camera3177, raw24, FrenzyTimer27**. Lakitu1 isX3480/Y40/state0; Spinies0/3 areX3298/Y184 and3160/Y184. Through7473 Mario is still grounded atX3422.5/Y64/camera3183, timer23. `donor-stair-states.csv` retains the actual states; no donor download or replay was added here. The source movie and its original attribution manifest are pinned.

This is more credible for a delayed inventory fixture than a floor-level wait: it places Mario above the floor Spinies and keeps the camera below the stopping command. It still is not a stable corral. The independent source check finds that Spiny/Spiny collisions reverse both directions rather than adding vertical support (10813–10898); eggs can turn walking Spinies but remain at their own X. Spinies left of the stairs encounter the left face, while those born beyond3472 fall on the right floor. Both are one-sided reflectors. Actual new-egg X, landing height, enemy turns and slot survival during the eventual camera advance must be observed.

Root proposes first transplanting only donor P1 rows5137–8642 after valid R000 prefix3981, preserving R000 headers/reset/P2. That is a **new controller history**, not a state splice. The mapped donor7469 checkpoint would be6314. A first unchanged-transplant calibration must establish the real checkpoint before any neutral384/512/640 wait histories are defined or run. No such history is created by this audit.

The existing entry RAM makes the calibration plausible without assuming success. R0003981 and donor5136 agree on engine8, grounded X40/Y176, speed/fraction/force/cache/running state0, small status, area194/entry6, interval1 and clock400/timer24. Full RAM differs in35 bytes, including FrameCounter165 versus153 and all seven RNG bytes. Below$0100, only FrameCounter differs. Same parity does not remove the modulo8 difference used by Spiny landing direction; enemy behavior can diverge. `entry-ram-differences.csv` preserves all differences. Original donor power-on semantics are not imported by a P1-only transplant after the existing R000 prefix.
