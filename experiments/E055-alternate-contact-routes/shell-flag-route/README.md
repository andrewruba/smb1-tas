# Final 8-2 paratroopa as a shell carrier

Source and retained-evidence review only. Zero new controller histories,
emulator runs or game-state writes. The distinct final paratroopa is a real
enemy beyond cannon3056, but an affordable shell route over the last high
stair has not been established. **No fixed two-stomp pilot is recommended
from the present first-hop setup.** This is a bounded prerequisite finding,
not a claim that every possible shell route is impossible.

## Existing coverage and retained opportunity

E015's shell arm already created right-moving shells from the earlier Koopas
near X2700. Its selected shell fell into the cannon gap before the Goombas;
the documented 2,941 entries did not test conversion of the final paratroopa.
E051's slot-pressure review closes a simple grounded kick of the later Buzzy:
cannon3056 blocks it. E049's shell argument concerns the final 8-1 group and
its pipes. The final 8-2 paratroopa beyond3056 is therefore a distinct enemy,
although its allocation, first demotion and ordinary stair continuation have
already been studied extensively in E013–E016.

The final enemy bytes are `db 02 b6 8e ff` (enemies.asm:181–182).
The Buzzy is X3024; the final green jumping paratroopa is X3248, ID14.
Its encoded raw Y is96, then ordinary enemy initialization adds8 to giveY104
(prg.asm:6938–6943,7033–7048). Y128 is the top of its supporting stair,
not its encoded sprite origin. InitJumpGPTroopa starts it moving left at
raw−8, or0.5px/update (7892–7903).

| Retained movie/trace | Spawn | First-hop minimum | First demotion |
| --- | --- | --- | --- |
| R000 / E025 |12208, slot1, X3248/Y104|Y62 at12243–12249|12273, X3216/Y99, ID0 |
| E016 upstream lower tie / independent FCEUX |12208, slot3, X3248/Y104|Y61 at12245–12247|12273, ID0 |
| E016 upstream transient / independent FCEUX |12208, slot3, X3248/Y104|Y61 at12245–12247|12273, ID0 |

In R000 the demoted Koopa walks left, lands atY152 on12298, later reachesY168
and184, and disappears12424. The first demotion does not retain a raised
carrier advancing toward the flag. No final-paratroopa second stomp and
right kick is claimed from these files.

## Why ordinary conversion does not clear the high stair

Retained E025 terrain and E050's independent timeline agree:
stair tops at3184/192,3200/176,3216/160; gap3232; column3248/top128;
gaps3264 and3280; final solid columns3296–3327/top80; floor3328–3455/top208.
The high stair uses solid `$61`, not a bumpable brick. There is no higher
ordinary support before3296 and no nearby bumpable block that supplies an
upward shell launch in this terrain.

Source facts:

- The first stomp demotes ID14 toID0 and calls InitVStf, clearing the enemy's
  vertical speed and vertical force (10665–10680;7211–7215). Mario receives−4.
  The enemy receives no upward impulse.
- A second ordinary stomp sets state4; a subsequent separated contact kicks
  the shell away from Mario at raw±48, or3px/update. Neither action launches
  the shell vertically (10528–10542,10683–10698).
- A shell without support receives falling bit6, gravity61/256 and reduced
  horizontal speed1.5px/update (11823–11840,8335–8385,6554–6563). Its advertised
  ground speed does not persist across the two empty columns.
- A forward side probe at enemy `(X+16,Y+20)` reverses right-moving shells at
  solid terrain (11845–11892). To pass the face of the final topY80 stair,
  enemyY must be at most59. Its foot probe `(X+8,Y+24)` lies behind its forward
  side probe; ordinary movement cannot land on the high top before encountering
  that face.

The ordinary green-paratroopa terrain bounce is−3 with force28/256
(EnemyJump11919–11936; MoveJ_EnemyVertically6599–6609). EnemyLanding resets
velocity/force, but preserves the position fraction. `audit.py` follows the
source's movement-before-gravity order for all256 inherited position fractions
fromY104: minimumY61 in168 cases andY62 in88. Thus even granting a perfect
rightward conversion at the best ordinary apex, Y61 is still two pixels below
the side-clearance requirementY59. Demotion cannot preserve the old upward
velocity, and subsequent shell actions do not add any. The actual two-contact
and separation cost can only make this proposed first-arc conversion harder.

This bound concerns conversion of the ordinary hop from the highest existing
pre-wall support. It does not assume that Mario can actually perform the
granted conversion at that apex. Even a newly demonstrated Y59 conversion
would still need sufficient remaining height to cross the32px gap and the
entire high stair before falling; it would not alone establish the route.

## Scope caveat: initial inherited vertical state

InitEnemyObject clears state, but InitJumpGPTroopa sets only direction,
horizontal speed and bounding box. EraseEnemyObject also does not clear enemy
vertical speed/force (6986–6990,7892–7903,8208–8219). Consequently the ordinary
hop calculation is not a universal bound on every possible initial inherited
velocity. The two already affordable slot3 setups have an observed one-pixel
higher first apex, Y61, which remains short. A genuinely different retained
upward initial state, a different support or another demonstrated upward
displacement could reopen the prerequisite. None is assumed reachable or
cheap merely because the storage survives initialization.

## Finish target and remaining gate

E050 measures113.05 full-speed-frame equivalents lost between12274 and12458,
but this is not a freely spendable wait. The actual Bill ending already skips
the castle walk. A replacement must produce the useful low rising pole grab,
preserve the loaded star and correct ending behavior, and beat next-section
readiness13122 (not merely flag12475). With the same ordinary ending phase,
task4 by12828 catches the prior interval and yields readiness13101.

A shell that remains left of the high stair cannot simply bounce Mario the
rest of the way while still rising. Grant full3px/update before wall contact:
its furthest integerX is3282, and inclusive small-Mario overlap permits
Mario realX<3294. The first useful left-side pole alignment isX3446, more than
152px away, requiring at least61 full-speed updates. Even granting the most
generous ordinary−4 shell bounce and gravity30/256 permits only35 rising
updates, at most87.5px. A fresh later grounded jump is a different setup,
not transport by this earlier shell bounce.

Reopen for a controller-reachable enemy/shell on the far side of3296–3327,
or a demonstrated changed launch that can traverse the high stair and support
a useful low rising pole contact. Keep acquisition, two stomps, kick/separation,
flight and actual next-section cost together. Do not launch a generic steering
grid before that first physical prerequisite has changed.

`facts.json` pins11 source/evidence files and retains the three observed arcs,
state changes, terrain and ordinary-gravity enumeration. Regenerate with
`python3 experiments/E055-alternate-contact-routes/shell-flag-route/audit.py`.
