# E049 prerequisite: late 8-1 enemy assistance

Read-only inventory and source audit. **Zero new emulator runs or input
histories.** Measurements are retained R000 E025 visit11 evidence; source bounds
below are not replayed candidate trajectories. `facts.json` pins all inputs.

## What is actually available

The required flag approach is near Mario X6006–6009 with a rising Y165–167
shaft contact. The retained E017 ending audit establishes why this differs from
the ordinary low-cache jump, and why the baseline final corridor itself has no
enemy. This review extends upstream rather than treating that corridor finding
as a general impossibility result.

| Last relevant object | First active frame / position | Last active frame / position | Baseline interaction |
| --- | --- | --- | --- |
| Buzzy Beetle, slot0 |9669 / X4528,Y184|9824 / X4540,Y184|Normal state; changes direction|
| Green Koopa, slot1 |9810 / X4880,Y184|9963 / X4886,Y184|Stomped upstream|
| Green Koopa, slot0 |9984 / X5312,Y184|10121 / X5282,Y184|Stomp changes state0→4 at10045|
| Green Koopa, slot2 |10048 / X5426,Y184|10170 / X5404,Y184|Stomp at10093|
| Green Koopa, slot3 |10048 / X5450,Y184|10177 / X5422,Y184|Stomp at10105; direction changes10128|
| Green Koopa, slot4 |10048 / X5474,Y184|10196 / X5469,Y184|Never stomped; turns right10128|
| Piranha, slot1 |10041 / X5512,Y160|10191 / X5512,Y156|Fixed horizontal position; not stompable|

The final group initially moves left at raw−8 (0.5px/update). Its last Koopa
turns right when it meets the preceding shell; direction/state changes are
measured, while the enemy-to-enemy cause follows the source ordering. At10197
it is no longer active, with Mario X5655.9375 and camera5543. Earlier shell
slots clear on10171 and10178. The independently reviewed offscreen source
computes the ordinary left erase bound as camera−73 for these IDs at these
positions; the observed clear frames agree with losing objects behind Mario.

`enemy-inventory.csv` retains 22 late/special object spans, and
`late-enemy-transitions.csv` retains 15 exact late slot transitions.
These spans end at this inventory's flag-contact cutoff of 10344;
the flag/star rows are not claims that those objects disappear on that frame.
No late red Koopa, flying carrier or Bullet Bill was observed. The last hopping Green
Paratroopa was far upstream: slot1 first appeared8992 atX2832 and had already
been demoted by9057. The complete 8-1 enemy data ends with
`0f13 1b00 cb80 6bbc ff` (`levels/enemies.asm:158–166`): the final mobile group
is followed by the terminator, not a later hidden enemy record. Piranhas and
ending objects can also be created by terrain routines, so that statement is
about the mobile enemy stream, not every object source.

## Actual intervening terrain

The55 loaded columns in `terrain.csv` cover X5184–6063. Each row records the
first observed rendering frame and all13 metatiles; no map is inferred from
appearance alone.

| Span | Loaded collision terrain |
| --- | --- |
|5184–5503|Continuous floor atY208/224; no bumpable blocks beneath the group|
|5504–5535|Pipe topY160 (`12/13`), bodyY176/192 (`14/15`), floor208/224|
|5536–5679|Continuous floor208/224|
|5680–5711|Pipe topY176, body192, floor208/224|
|5712–5743|Floor208/224|
|5744–5759|Pit|
|5760–5775|One-column step top176|
|5776–5791|Pit|
|5792–5807|One-column step top144|
|5808–5823|Pit|
|5824–5839|One-column step top112|
|5840–5855|Pit|
|5856–5887|Top stairY80|
|5888–6015|Flat floor208/224, no baseline mobile enemy|
|6016–6031|Pole shaft throughY176, base192, floor208/224|

## The first physical prerequisite fails for ordinary shell transport

The source facts independently checked by the force reviewer are:

- Stomping an ordinary Koopa/Buzzy sets its state4 and gives **Mario** vy−4;
  it supplies no upward enemy velocity (`prg.asm:10665–10697`).
- Kicking sets enemy state bit7 and horizontal speed±48, or3px/update, with
  no upward impulse (`10462–10463`, `10528–10542`).
- Enemy background collision precedes enemy movement (`8100–8114`). A rightward
  shell atY184 samples `(X+16,Y+20)`: the first pipe body atY192 therefore
  reflects it before its3px step can cross the16px column (`11845–11892`,
  `10885–10898`). There is continuous floor underneath; the ordinary late
  group cannot enter from below or begin falling before that pipe.
- A block bump can launch an enemy, but requires temporary block tile `$23`
  beneath it (`11679` onward, `11710–11737`). Those blocks are absent here.
  Hitting another enemy with a moving shell defeats the victim with state bit5,
  which excludes it from subsequent player collision; it is not a new usable
  bounce carrier. Shell contact has no carry operation.

The second pipe and broken stairs are additional obstacles, not assumed
traversable. Source also reduces a falling shell's horizontal movement to
1.5px/update; falling below the screen eventually erases it. A blanket3px
transport estimate across the pits would therefore overstate its ability.

There is a limited spawning caveat. `HandleGroupEnemies` uses current
screen-right, then+24/+48, rather than the encoded objectX
(`prg.asm:7770–7834`). The final group record is encodedX5472. The parser
only accepts it while screen-right is at most5472 (`PositionEnemyObj`,
`CheckRightExtBounds`, `CheckThreeBytes`). Thus even granting an unproved
enemy-buffer delay, latest group positions are5472/5496/5520. One could
theoretically appear inside the first pipe, but none can spawn beyond the
second pipe5680. Baseline screen-right is5426 at10048, and slots2–4 are free;
delaying activation would require another prerequisite, not merely holding
the last Koopa. No such reachable occupancy setup has been established here.

Even granting that delay and passage through the first pipe, an ordinary final
bounce cannot bridge the remaining distance while still rising. Before the
second pipe, grant a right-moving shell realX up to5667: its forward probe
reflects it at integerX5664 or later, and its preceding3px step cannot exceed
that generous bound. Grant Mario another11px for bounding-box overlap, giving
X5678. The shaft still requires at least328px, or132 updates at raw40. A normal
stomp initializes vy−4; even granting the smallest ordinary land-jump gravity
30/256 (`JumpMForceData`, `prg.asm:4858`), zero fractional carry and no release,
there are at most35 rising updates, covering at most87.5px. Existing gravity
can make this shorter. This conditional bound allows fractions generously and
does not require the first pipe to stop every delayed-spawn setup.

## Cost bounds and decision

For an ordinary walker, grant an immediate free rightward turn, no barriers,
and an unusually generous target enemyX5990 (already left of the actual
flag alignment). From the last observed spawnX5474, 0.5px/update still needs
at least1032 updates. Baseline has only296 updates from that spawn to its flag
contact: at least736 extra updates before contact. The full baseline
flag→StarFlagTask2 phase is126 updates; the comparable earlier 8-2 boundary
needs18 local frames. Thus walking transport cannot pay for itself even
before geometry, acquisition or recovery costs. Retaining the much earlier
hopping Paratroopa at0.5px/update is slower still; demoting it loses its hop.

A shell's optimistic horizontal speed alone would not close the question:
ignoring geometry, the same516px takes172 updates at3px/update, which could fit
alongside Mario. The rejection is the missing vertical transport at the pipes,
not a fabricated time-cost bound. The nominal126−18=108-frame setup allowance
is only a same-clock/ending-path comparison; clock and fireworks must be scored
in an actual candidate before treating it as a strict budget.

**No finite new input family is justified by the ordinary late-Koopa
preservation/kick path.** The smallest missing prerequisite is a usable enemy
on the far side of the second pipe and stairs, or a new controller-reachable
vertical enemy transport operation. This audit does not exclude unrelated
position writers, a different initialization/parser history, or a separately
demonstrated mechanism. It does not claim global optimality.
