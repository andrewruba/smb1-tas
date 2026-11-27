# Normal 4-2 six-slot prerequisite

This is source and retained-state research only: **zero new histories, zero emulator runs**. It concerns the ordinary first-pipe/vine/wrong-warp corridor, not the parked late bonus-roof arm. `audit.py` reproduces the compact event tables from pinned E025/E017 evidence; it neither generates inputs nor runs gameplay.

## Intended payoff and actual missing state

The desired mechanism is a complete six-slot stall of `ProcessEnemyData`, preserving destination `$2f` after camera1217 would otherwise admit the `$42` record at worldX1520. Row-$0E bypasses the ordinary sixth-slot restriction, so five ordinary slots alone are insufficient (`prg.asm:6726–6748`, `6862–6877`, `6997–7013`; prior E033). A power-up in slot5 plus five occupied ordinary slots could instead prevent every enemy slot from dispatching the parser. That is a source-supported conditional destination lock, not a demonstrated input-reachable route.

The retained fast E042 normal route has a useful position lead but insufficient camera separation. This audit does not assume that an occupancy setup's cost fits that lead or that its altered enemies permit the old suffix.

## Observed R000 spawn order

All frame numbers below are original-start R000 observations, not predictions for a changed route.

| Event | Frame | Camera | Consequence |
| --- | ---: | ---: | --- |
| Three Goombas allocated |6856|435|slots0–2, initially nearX690/713/737, Y120 |
| Downward lift allocated |6932|625|slot3, X940/Y80 |
| Goombas erase |6966/6974/6982|710/730/750|all three gone before first plant |
| PlantX1160 allocated |7003|802|slot0 |
| Vine block activated |7039|892|ordinary child slot1 plus parent slot5 |
| PlantX1256 allocated |7041|897|slot2 |
| KoopaX1232 allocated |7054|929|slot4; all five ordinary slots now occupied |
| Lift erases |7088|1014|slot3 free |
| Both vine objects erase |7092|1024|slot1 and slot5 free |
| BuzzyX1328 allocated |7094|1029|slot1 |
| PlantX1432 allocated |7109|1067|slot3; five ordinary slots full again |
| PlantX1160 erases |7153|1177|slot0 free |
| BuzzyX1408 record skipped |7154|1179|EnemyDataOffset13→15, no replacement enemy |

At7140 the five ordinary objects are plants1160/1256/1432, Buzzy1305 and Koopa1189; slot5 is empty. At the later wrong-warp entry there are only four ordinary objects. The nearby star brickX1296/Y144 can provide slot5, but does not solve the missing fifth ordinary object by itself.

## Why the extra Buzzy is lost

The second Buzzy record is atX1408 (`enemies.asm:214–220`, bytes `8b 02`, offset13). The ordinary enemy loader first admits it when `floor((camera+303)/16)*16 >= 1408`, hence camera≥1105. If screen-right has already passed1408, the loader skips an ordinary record rather than spawning it (`prg.asm:6879–6944`). Its ordinary spawn window therefore requires camera≤1153 as well. The baseline first plant does not release its slot until camera1177, too late. A candidate must supply an empty ordinary slot while that record is still in the1105–1153 window and ultimately retain five ordinary objects after the old plant would disappear.

Replacing the first plant is a coherent conditional fix. `VerticalPipe` calls `FindEmptyEnemySlot` only on the pipe's first column, and carry set skips the plant; the second column has no retry (`3417–3451`, `3472–3482`). Suppressing that plant would let the extra Buzzy later use a slot that would otherwise be lost. This does not establish that the suppression can be obtained affordably.

Before that first pipe, the ordinary data provide only the three Goombas plus the lift: four slots. A mushroom/1-up uses slot5 and is not counted by `FindEmptyEnemySlot`. The first vine atX1024/Y80 supplies the next ordinary child. To bump that block before the observed first-plant allocation at camera802, Mario's head probe requires integer playerX≥1016, thus separation≥214. The observed R000/E017 corridor separation is about133. Moreover, the unchanged Goombas move left and are already erased by camera750; simply waiting does not retain them at camera802. Turning, carrying or otherwise preserving them would be an additional unmeasured prerequisite. The group loader cannot be made to duplicate the group by partially filling slots: it advances EnemyDataOffset even when it runs out of free slots (`7770–7833`).

## Distinct conditional mechanism: an orphan vine child

This source lead is worth preserving separately from the failed simple occupancy premise:

- `Setup_Vine` registers its ordinary child and parent through VineFlagOffset/VineObjOffset (`5573–5592`).
- `VineObjectHandler` immediately returns for ordinary slots; only slot5 runs growth, graphics/offscreen checks and the loop that erases both registered slots (`5602–5651`). The generic enemy dispatcher does not add an offscreen erase after that return (`8037–8084`).
- `SetupPowerUp` writes ID46/state/flag/coordinates directly into slot5 and does not clear VineFlagOffset or erase the ordinary vine child (`6050–6088`).

Therefore, **if a power-up overwrites a live slot5 vine after its ordinary child exists but before its kill loop runs, the inert ordinary child can survive the parent's normal offscreen cleanup**. This is a source prediction, not a newly measured glitch or successful six-slot setup. Later area initialization clears it, and another writer could still replace the occupied slot.

The nearest earlier power-up is the question blockX880/Y144, observed metatile`c1`; the vine isX1024/Y80 (`objects.asm:440–445`, E025 columns). The retained E017 approach reachesX1018.9375/Y76/camera886 at7027 and zeroes Y speed on the vine head contact. It still has rawX40. Hitting block880 afterward requires playerX872–887 for the head+8 probe, so there is almost no camera margin to reverse. Ordinary braking would continue advancing the camera; a slower or earlier vine approach and a return underneath the single-row platform are additional prerequisites. No retained movie here demonstrates them. The later star1296 cannot be assumed to overwrite the parent before the camera passes the vine; it needs a much larger separation or a different lifetime mechanism.

Even a preserved child does **not** automatically add one to the final count. It can occupy the slot needed by Buzzy1328, delaying/skipping that enemy. The lift already disappears before the third plant loads. Keeping the child while allowing the third plant to occupy the free lift slot may still leave only four ordinary objects after plant1160 disappears. A useful pilot must measure the full allocation order, not just demonstrate an orphan object.

## Decision

No new controller family is proposed from these facts alone. The smallest meaningful future gate would establish **five actual ordinary flags plus a live slot5 power-up, with pointer`2f` surviving camera1217 until the intended pipe entry**, and compare the complete setup/next-room cost against the retained faster route. An isolated suppressed plant or orphan vine is only a prerequisite witness. A concrete cheap input prefix for either is still missing; this is not a global impossibility result for slot-pressure routes.
