# Slot assignment and clearance constraints

Source is the pinned, byte-verified `external/smb1-disassembly/src/prg.asm` at
`1cc3c92cbbe8cda44903657f3da332688e806a89`. Observations below come from E013's
full-start FCEUX baseline/upper traces, not hypothetical RAM edits.

## Actual baseline assignment

`GameEngine` visits enemy slots in ascending order0…5 (`prg.asm:4090–4100`), then
runs cannons later (`4111`). An occupied slot executes its existing enemy; an
empty slot goes through enemy parsing unless `AreaParserTaskNum & 7 == 7`
(`EnemiesAndLoopsCore`,6726–6740). Ordinary enemy data initializes the current
eligible free slot (`ProcessEnemyData`,6858–6975); ordinary enemy objects cannot
use slot5 (`CheckEndofBuffer`,6864–6876). This differs from cannon processing,
which visits only slots2,1,0 in descending order.

In R000, slot1's Goomba is stomped12159 and clears12199. At12208, slot0 still
contains a Goomba, slot1 is free, slot2 contains an older rightward Bill, slot3
is free and slot4 contains a Buzzy Beetle. The first eligible slot is1, so the
new green paratroopa is loaded at X3248 there. Slot0 later clears12211 and the
old Bill in slot2 clears12221. The new paratroopa is still in slot1 at12223.
At that frame it is X3241/Y91, while Mario is X3098.9375/Y156: direct player
contact by that point is unavailable on this measured approach.

## Keeping the earlier occupant alive already redirects the paratroopa

E013's upper-earlier seed holds A12145 for9 frames, avoiding the Goomba1 stomp.
At12208 the Goomba is still in1, slot2 is still occupied, and the paratroopa
loads in **slot3**. The Goomba then disappears by offscreen erasure at12224,
just after the desired12223 sampling opportunity.

| After-frame observation | Baseline | Upper-earlier seed |
| --- | --- | --- |
|12208 slot1|Paratroopa X3248|Goomba X2921|
|12208 paratroopa slot|1|3|
|12223 Mario X|3098.9375|3098.0625|
|12223 camera|2986|2986|
|12223 slot1|Paratroopa X3241|Goomba X2914|
|12223 cannon3 timer|0|2|
|12224 slot1|Paratroopa|Empty|

`OffscreenBoundsCheck` (`10168–10215`) erases when enemy X is strictly left of
its extended boundary, not when equal. For an ordinary Goomba in this path,
the carry into `SBC #$48` is clear after the ID comparisons, so the boundary is
camera−73. At camera2986 the boundary is2913; Goomba X2914 stays. Camera2988
would put it strictly left of boundary2915. Shifting camera and enemy fractions
must be evaluated together; freeing the slot still does not fix timer3=2.

`InitGoomba`→`InitNormalEnemy`→`SetBBox`/`InitVStf` (`7115–7216`) sets speed,
left direction and vertical state but does not reset `Enemy_X_MoveForce`.
An earlier occupant's fraction can affect Goomba movement, like the Bill phase
reuse confirmed in E013. This is one motivation for perturbations before the
Goomba1 load at12098.

## Delayed stomp is quantized

`HandleStompedShellE` loads `EnemyIntervalTimer=16` in normal primary mode
(`10683–10694`). `ChkKillGoomba` erases a stunned Goomba when that timer reaches14
(`8408–8416`). The NMI timer loop only decrements interval timers on a21-frame
cadence (`123–139`). In the baseline region, ticks are12157,12178,12199,12220.
The stomp at12159 therefore clears12199. To instead clear12220 using the same
phase, a stomp must occur after the12178 tick (on frame12178 or later), a delay
of at least19 input frames. This is not a simple one-frame contact retiming and
is likely to require a different approach; no impossibility is claimed.

## Other setup target

Another hypothesis is delaying paratroopa parsing until after slot0 clears,
letting that lower-numbered slot receive it while slot1 remains free. Camera
threshold rounding and area-parser gating must both be measured. Moving Mario
later by the same amount can fail the rightward proximity requirement, so
parser phase or camera/Mario separation matters. Both slot assignment and the
cannon3 cooldown must be checked before treating any changed slot as progress.

## Temporary rejected Bill as a slot occupant

A cannon-variant Bill (ID51/$33) uses `NoRunCode` in the ordinary enemy dispatcher
(`RunEnemyObjectsCore`,8034 onward). Its actual movement/rejection happens only
in the later `ProcessCannons`. Consequently, a Bill allocated in slot1 on12207
would still occupy it during enemy parsing12208, potentially sending the
paratroopa toslot3, before being proximity-erased later in frame12208.

That mechanism can free/reassign the slot, but has a cooldown cost. On the
measured RNG schedule, slot1 selects lower cannon3 at12207. `FireCannon` resets
that cannon's timer to14, including rejected shots. Between12208 and12223 there
are only four selections of cannon3 across all three slots: slot2 at12210,
slots0 and2 at12215, and slot1 at12223. Even if all were free, this cannot drain14
and fire again at12223. This bounds that specific transient-lower-shot setup on
the unchanged RNG schedule; it does not rule out other timing or occupancy paths.
