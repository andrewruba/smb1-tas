# Missing pole flag: conditional ending payoff

Source-only review, with no new emulator runs or controller histories. The
mechanism is **conditionally viable** and is outside E050's ordinary flag-object
bound. Its unresolved prerequisite is a controller-reachable overwrite of slot5,
combined with the required approach. The inventory agent owns that occupancy
question; the [height review](../nofp-height-review/README.md) owns the pre-wrap
shaft proof. `facts.json` pins this review's source and retained evidence.

## Allocation and handoff

CastleObject calls FindEmptyEnemySlot, which searches0–4 and returns X=5/carry1
if all five are occupied. CastleObject does not inspect carry: it writes ID49,
flag1, Y144 and the castle-star X/page to the returned slot. This replaces the
special pole flag ID48 at5 (3277–3330,3472–3483,3544–3567). The normal six-slot
object loop does dispatch ID49 in slot5 (4090–4100,8037–8084).

Grant a first middle-height shaft contact on update C with incoming moving1.
If replacement is complete by the end of C, FlagpoleSlide's next update executes
NoFPObj, increments engine4→5 and returns without player movement. The shaft
height Y149–159 then remains unchanged: climbable `$25` feet bypass landing,
climbing physics sets vertical speed/force0, and the lower side probe reattaches.
A clean rising grab at pre-X=flag−10 or flag−9 avoids an upward head hit.

The normal grab update sets ClimbSideTimer24; it still decrements during the
empty NoFPObj update. Engine5 forces Right, so the first +14 switch occurs C+24.
This replaces the high flag's61-update wait; it does not itself erase the24-frame
switch wait. Y160/161 would round to160 and reproduce E050's obstruction.

## Wrapped collision and actual source order

At8-2 camera3200–3207, or4-1 camera3351, the wrapped feet sample staircase `$61`
in row176. Y149–159 has low nibble5–15. The head has nonnegative speed and cannot
change this. The foot path checks the solid tile, then tail-jumps to
ImpedePlayerMove with Player_MovingDir **before either side probe**. Retained
moving1 selects counter1: raw0 causes a−1 correction and clears collision bit0.
PlayerEndLevel sets StarFlagTask1; the replacement ID49 executes later in the
same update and advances task2. Thus task2 on **C+24** is a source-supported
conditional result. Moving2 instead clears the other bit and does not satisfy
this immediate-ending gate.

Both positions can load a castle star under ordinary parsing:8-2 needs camera
at least3200 (actual first spawn3201);4-1's actual star loads at3338, below3351.
The metatile pole remains intact when its sprite slot is replaced.

## Conditional time allowance

The existing E043/E050 offset construction lower bound still applies *before*
the grab: grant ideal contacts, maximum acceleration greater than the actual
maximum, free terrain, ordinary small-Mario timers and no other position writer.
It gives contact5487 in4-1 and12427 in8-2. These are lower bounds, not constructed
routes. With a fresh star atY144 and no fireworks, task2→task4 costs clock+33.

| Pre-grab overwrite plus middle-height wrap |4-1|8-2|
|---|---:|---:|
| Ideal earliest contact / clock |5487 /338|12427 /340|
| Task4 lower bound with C+24 ending |5882|12824|
| Earlier interval requires task4 by |5914|12828|
| Optimistic remaining margin |32|4|
| Latest clean no-firework contact in this window |5517 /337|12431 /340|

The4-1 necessary deadline5521 obtained while granting away fireworks is **not**
a clean candidate: its clock336 produces six fireworks. Contact5517/337 is the
latest no-firework value in that window,30 updates beyond the ideal5487. These
allowances include neither the true slot-pressure setup cost nor the excess
over the generous offset envelope. Four frames in8-2 is especially tight.

## Simpler no-wrap case

Pre-grab replacement at middle height still needs switches C+24 and C+48 to
leave the thin shaft. After the second switch, X=flag+11+q, q<1. The ordinary
castle's first right-side stop is pre-X=flag+99 in both levels. With no B and an
expired RunningTimer, grant immediate walking cap24 (1.5px/update), ignoring all
acceleration/falling costs. At least59 further updates are needed, hence
task2≥C+107. Falling from these heights first reaches the base's landing band
Y160–164 if it still overlaps; it supplies no earlier invalid-foot shortcut.

In8-2, the terrain-free no-offset contact bound12351/clock343 gives task4≥12834,
six after12828 even with fireworks ignored. The necessary clean contact deadline
would be12344, before that lower bound. This pre-grab/no-wrap variant is closed.

In4-1, the same generous bound does **not** close it. The necessary clean contact
deadline is **5434/clock340**, with replacement complete by end-of-C:
`5434 +107 +340 +33 =5914`. The clean clock340 window starts5422. R000 actually
grabs5424, but its original low/cache/moving-direction ending takes126 updates;
this107 is only a favorable lower bound. Actual acceleration, height, occupancy
and music must be measured before claiming any improvement.

## A later overwrite can clear the switch timer

If the pole flag survives for at least one actual engine4 slide update after C,
FlagpoleSlide supplies no horizontal input. ClimbingSub then clears
ClimbSideTimer0. Let P be a later update whose ending parser writes Star49 into5.
On P+1 NoFPObj advances engine5 without movement; on **P+2** forced Right can
switch immediately. For P=C+1 this permits a C+3 wrap, provided the one slide
update leaves Y149–159. It also advances the second no-wrap switch to C+27.
This is distinct from the C+24 pre-overwrite case and is not covered by its
no-wrap closure.

There are two additional prerequisites, not free choices. ScrollLock prevents
new camera advance after contact, so the required castle column must already be
pending in the parser/scroll queue. Moreover, FlagpoleCollision erases every
cannon Bill ID51 in slots0–4 before the late allocation. Five occupied slots at
the earlier contact are therefore insufficient unless that pressure survives.
Lakitu/Spinies are not erased by this ID-specific call. For8-2 the star is the
first column of a parser batch;4-1's star is the second, so an actual queue-phase
snapshot matters. No delayed overwrite history has been demonstrated here.

## Required observations before scoring

A bounded prerequisite replay would need to show all five ordinary flags nonzero
at CastleObject, X5 returned, actual slot5 ID48→49, unchanged pole metatile,
engine4→5 through NoFPObj, and the predicted climb timer/Y handoff. Then require
actual wrap, feet `$61`, nibble5–15, moving1, bit0 clearance and same-update task2.
Retain clock/fireworks and the replacement star'sY/state/timer, rather than only
engine5. Continue to correct next-section readiness and full finish if earlier.

Missing pole sound/late win music can affect the later gate: C still queues
Silence, NoFPObj does not play/clear the slide sound, and PlayerEndLevel queues
win music only when Y≥174 with ScrollLock set. A source task4 margin grants no
music obstruction; it is not a measured section saving. Other live enemies also
run before castle allocation. None of those consequences was emulated here.

Continuation cross-check: later background updates resetting collision bits do
**not** reset or cancel task2. RunStarFlagObj9587–9715 uses the global star task,
clock, starY, fireworks and interval timer; it does not require Mario's position,
ScrollLock, continuing bit0 clearance or the old pole flag. Its handler has no
generic offscreen-erasure call. PlayerEndLevel's task5→NextArea check is reached
even when bit0 is set again. Task4 additionally waits for EventMusicBuffer0.

There is nevertheless a player-survival guard outside the star handler:
PlayerHole4428–4466 remains active in engine5. A later pit fall can queue death
music and, after its depth/music checks, replace engine5 with6, losing the route
to NextArea. The4-1 wrap has continuous loaded floor under its stairs and later
walk. The8-2 broken stairs have a gap at3232 and the next solid face at3248;
forced Right after the wrap needs an explicit survival check there. The source
task4 margin does not establish that8-2 completes, nor does continuous4-1 floor
prove its exact music/section timing. No new replay was added for this check.

Source anchors in pinned `prg.asm`: allocation3277–3330/3472–3483;
flag creation3544–3567; order4080–4102; parser4143–4161;
NoFPObj4631–4647; ending4654–4675; timer4716–4722;
climbing4804–4854/4886–4908; flag5466–5507;
slot dispatch8037–8084; star tasks9587–9704;
BG reset11100–11126, feet11180–11240, sides11244–11335;
flag/placement11373–11456; impedance11547–11589;
climbable classification11596–11603; Bill removal3143–3157.
Source SHA256: `01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137`.
No tracked/global files, Git or emulator state were changed.
