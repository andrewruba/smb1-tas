# E062 actor prerequisite: the retained low Koopa is before the island

The existing E015 replay supplies a right-demoted Koopa that falls below the
floor beside the first gap. It does not supply a low actor in the final gap,
or a demonstrated way for Mario to follow a kicked shell across the intervening
island. No new controller history, emulator run, low stop, kick, entry or timing
gain is produced by this audit. The proposed route remains untested; its payoff
prerequisite is not sufficient to justify a new input grid.

## Retained replay and selected states

The movie is
[`slot0-completed.fm2`](../../E015-bill-route-rebuild/double-stomp/candidates/slot0-completed.fm2),
SHA256 `9c742106b2cc283b8870dfc6af09e759819b25697f7a2ca4f8e20cbc7fd3590c`.
The existing original-start FCEUX replay is
`local/experiments/E015/fceux-slot0-completed-001/`; E015's
[`slot0-completion-validation.json`](../../E015-bill-route-rebuild/milestones/slot0-completion-validation.json)
records its trace hash and the identical-byte rename from the provisional
`slot0-completed-ordinary.fm2`. The old movie reaches8-3 readiness13332, slower
than R000's13122. Its successful old ending is not an execution of this new
underfloor proposal.

All frames below retain the existing after-frame CSV labels. Enemy X is the
post-update coordinate, including its recorded fraction. This older selected-byte
trace does not contain enemy Y-high, vertical forces, stored collision boxes or
collision bits; it cannot establish a new deep-stop or recontact history.

| Frame | Mario X / Y | Koopa X / Y-low | ID / state / direction |
| --- | --- | --- | --- |
|12292|3209.875 /95|3217 /96|14 /0 /left|
|12293|3212.375 /96|3217.5 /96|0 /0 /right|
|12308|3249.1875 /96|3225 /121|0 /1 /right|
|12330|3270.1875 /144|3232 /192|0 /1 /right|
|12331|3269.9375 /148|3231.5 /195|0 /1 /left|
|12332|3269.625 /152|3231 /198|0 /1 /left|
|12334|3268.625 /160|3230 /205|0 /1 /left|
|12338|3265.5 /176|3228 /218|0 /1 /left|
|12340|3263.3125 /184|3227 /224|0 /1 /left|

The retained Y194–224 window12331–12340 has maximum enemy X3231.5. The enemy
is still falling in state1, not a stopped shell. Mario remains too far right
and high for the desired late bounce. A changed suffix after the right demotion
could attempt contact, but no such suffix has been created here.

R000's retained E025 terrain columns place an empty16px column at3232, an
isolated solid column3248–3263 with top128, an empty32px gap3264–3295, and
the final solid stair3296–3327 with top80. The island and final stair include
solid rows through192 and floor rows208/224. The existing low actor is before
the island. A bounce there is not already a final-stair entry.

## What a deep stop and kick would change

`ChkForDemoteKoopa` (prg.asm10665–10680) clears enemy vertical speed/force
and sets direction away from Mario. `HandleStompedShellE` (10683–10700) instead
sets state4 and Mario's bounce speed; it does not add the enemy falling bit.
`SubtEnemyYPos` (11912–11917), called by `EnemyToBGCollisionDet` (11636), skips
enemy background collision at Y194–255. `MoveNormalEnemy` (8335–8383) gives a
state0x84 kicked shell horizontal movement without gravity when bit6 is clear.
E059 separately verifies this low-shell mechanism at its earlier cannon.
It does not establish the necessary final-paratroopa contacts here.

For nearby objects, `EnemyFacePlayer` and `PlayerEnemyDiff`
(10710–10720;11893–11900) make a right kick require
**floor(MarioX) ≤ floor(shellX)**. Granting a hypothetical stop as far right
as integerX3232 therefore still requires Mario at or left of integerX3232.
The island head probe only overlaps atMarioX3240; kicking this same stationary
actor after entering the island would send it left. There is no observed
stationary low shell farther right in the audited suffix.

## Optimistic chase budget, before the island collision cost

Grant a new right kick at equal integerX3232 and uninterrupted Mario speed2.5
against shell speed3px/update. These are optimistic assumptions, not an observed
setup. Let K be the kick update and t an even offset, preserving the enemy-contact
test parity. `RunNormalEnemies` (8100–8114) builds the enemy box and performs
player contact before moving that enemy. At K+t the collision-time shell X is
S+3t, while its stored post-update X is S+3(t+1). Mario advances2.5t.

Small Mario's box is X+3..X+13, and the Koopa's is X+2..X+14
(`BoundBoxCtrlData`,12026–12038). Inclusive horizontal contact therefore needs
**floor(shellX) − floor(MarioX) ≤11**. At even offsets all granted displacements
are integral, so a right kick allows overlap through t22 only if the two initial
integer coordinates were equal. At t24 even this best case fails. Subpixel
near-equality does not allow an extra even contact update.

| Offset from K | Shell collision X | Shell stored X | Mario X | Coordinate gap |
| --- | ---: | ---: | ---: | ---: |
|20|3292|3295|3282|10|
|22|3298|3301|3287|11|
|24|3304|3307|3292|12|

Reaching the far wall3296 takes22 updates at this contact parity and consumes
the entire optimistic integer overlap allowance. Vertical overlap and clearing
the enemy's contact bit are additional requirements: `PlayerEnemyCollision`
clears bit0 only after a non-overlap test (10468–10496), and
`HandlePECollisions` suppresses another event while it remains set (10502–10511).
A kick itself supplies no Mario bounce. This table does not grant either a
vertical return or a fresh contact.

The ordinary collision-eligible low approach meets the island first. Its right
side threshold isMarioX3235, right-foot threshold3236, and head threshold3240
(`BlockBuffer_X_Adder`,12298–12308). At the low kick/contact heights the side
sample encounters the island's solid lower rows. `ImpedePlayerMove`
(11547–11589) ejects a right-moving Mario1px and clears horizontal speed. That
ejection and subsequent acceleration exceed the remaining chase margin. A
separate position-changing interaction, bypass of this collision, or renewed
contact would need its own evidence; the bound does not exclude every possible
transport mechanism.

## Missing changed prerequisite

A low actor near or beyond3264, or a demonstrated way to preserve/rebuild
contact after the island, would change this audit. Earlier rightward demotion
could in principle alter where the enemy lands and later falls, but its
controller reachability has not been established. In the existing R000 replay,
frame12243 has birdX3231/Y62 while Mario isX3148.9375/Y176,82.0625px behind.
The ordinary first demotion occurs12273 at enemyX3216/Y99 and sends it left.
Withholding that stomp alone does not create a rightward bird. Delayed allocation
or another actor interaction would be a separate, presently unproved prerequisite.

`evidence.json` pins13 existing files, retains15 selected states and7 terrain
columns, and records the source anchors and scoped chase arithmetic. Reproduce
it without starting an emulator:

```sh
python3 experiments/E062-low-entry-prerequisites/actor/check.py
```

The checker requires the ignored local trace archives. `--write` regenerates
only this audit's derived JSON. It does not replace original-start replay,
full-RAM contact evidence, section timing or calibrated finish verification.
