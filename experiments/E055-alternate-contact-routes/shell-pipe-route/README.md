# Shell-assisted raised-pipe route audit

Source and retained-state audit, 2026-11-26. Zero new controller histories,
emulator launches or game-state writes. The scope is first-pair paratroopa
demotion/shell transport in8-4, with separate checks of existing two-stomp
coverage and a later-pair bounce. The existing required workflow/source/timing
references and E044/E046/E038 coverage were read before forming these bounds.

`audit.py` pins11 local source/evidence inputs. It reproduces3380 fields across
845 existing gravity transitions,36 fields from the already-run original-start
FCEUX witness, and the selected terrain/contact rows. Counts include repeated
control histories; no replay or new game trial is hidden in those checks.

## First-pair shell transport stops at the intervening pipe

The observed upstream stomp does not create a shell immediately. Source
`EnemyStomped` demotes ID14 to ID0, clears its state and calls InitVStf, which
clears enemy vertical speed and force. It then chooses horizontal speed±8
(half a pixel/update), directed away from Mario. Mario gets vertical speed−4,
but retains his existing gravity/origin/fractions (prg.asm10665–10698,7211–7215).
A later stomp of that ordinary Koopa sets shell state4. A later contact kicks
it at raw speed±48 (3px/update), but neither ordinary shell creation nor kick
provides upward enemy velocity (10462–10466,10509–10553,10683–10698).

The observed relevant states are:

| Existing history/contact | Enemy position after demotion | Mario/gravity |
| --- | --- | --- |
| E044 hold5/6/7, slot0 at16069 |X2194.5/Y172, ID0, vy0, vx+8 |Y168/162/156, gravity144 |
| E044 hold6/7, slot1 at16083 |X2231.5/Y159, ID0, vy0, vx+8 |Y158/151, gravity144 |

Before the target pipe atX2432, the route has another pipe atX2272–2303.
The actual loaded terrain columns142/143 put its top atY160 and body through
Y224. The gap isX2304–2351. Normal enemy side checks sampleY+20 at X orX+16,
turning the enemy on a solid tile (11843–11890,12301–12308). They run before
movement every normal enemy update, independently of the player/enemy collision
parity (8099–8114). At3px/update a shell cannot jump over this16px sample column.
Crossing above that pipe needs enemy Y<=139. Both actual demotions are too low;
clearing their vertical speed prevents their earlier paratroopa bounce from
continuing upward afterward.

This is also more than a poor choice of the measured stomp frame. A normal
floor-launched jumping Koopa starts atY184, vy−3 and vertical force0; its gravity
is28/256. EnemyLanding preserves the positional dummy byte, so the offline
calculation explicitly grants all256 values. The highest apex isY141 (168
phases) or142 (88 phases), still at least2px below the side-probe clearance.
The narrow gravity calculation matches all845 eligible historical first-pair
transitions on the flat floor. Source anchors:6554–6563,6599–6609,6664–6697,
11904–11909 and11919–11935.

Thus ordinary demotion, shell creation and kicking from these floor-launched
first-pair states do not transport a live bounce target across the intervening
pipe. A block-assisted upward launch or a different elevated paratroopa origin
would be a different prerequisite. The terrain between the observed contacts
and the pipe supplies no hittable block under the enemy; the hidden coin at
X2400 is beyond this obstacle. This audit is not a global exclusion of all
earlier enemy transport histories or novel position writers.

## Separate check: two successive Mario stomps were already tried

E044hold6/7 already demote slot0 at16069 and slot1 at16083. Both retain
gravity144 through both bounces, then hit the intervening pipe16099 atY173/167
and lose horizontal speed. Repeating those two-stomp schedules is not a new
mechanic. E044hold5 instead misses slot1 and lands176 on16086.

E046's changed fresh-ground-jump histories retain gravity40 at the first stomp,
but miss slot1 above it. The actual stored collision boxes at16083 are:

| E046 history | Mario box | Slot1 box | Vertical gap |
| --- | --- | --- | ---: |
| j16036-h1→j16065-h32 |[115,141,125,153] |[124,168,136,180] |15px |
| j16037-h1→j16066-h32 |[115,143,125,155] |[124,168,136,180] |13px |

Horizontal overlap exists, but vertical overlap does not. These are retained
box bytes, rather than boxes inferred from the enemy's later post-move Y.
The source's rising-stomp exception cannot operate without a box collision.
Changing gravity40 to falling gravity144 to lower that arc does not restore40
at the second stomp: JumpSwimSub only installs falling gravity, and the stomp
handler does not rewrite gravity (4755–4773,10665–10698). A fresh supported jump
can choose a new gravity profile, but is a separate contact/setup requirement.
This explains why the two existing types of evidence cannot simply be combined;
it does not exhaust all earlier jump histories.

## Separate check: later-pair bounce from the other side

The raised target pipe has topY96 and base rowY144; air beneath it makes an
approach from the right a distinct geometry idea. The already-loaded later
paratroopa pair, however, cannot supply a competitive ordinary bounce from the
existing full-speed16133 prefix.

Grant Mario uninterrupted2.5px/update fromX2346.0625 at16133. Keep the already
loaded slot2's position history, and compare its box before its movement update,
as RunNormalEnemies does. The first possible horizontal overlap is16171:
Mario integerX2441 gives right edge2454, versus enemyX2451+2=2453. Earlier
frames do not overlap even under this optimistic player motion.

The earlier target entry is16183 at MarioY64. Grant a free stomp at the earliest
overlap, constant upward speed−4 with **no gravity**, free reversal and no pipe
obstruction. Under the actual enemy phase, the best resulting16183 Y is107.
Even replacing that vertical phase with the most favorable normal floor-jump
apex141 permits Mario no higher thanY118 at contact (enemy topY+9, Mario
bottomY+32). Twelve freely rising updates yieldY70: still6px below the required
Y64. A later contact only reduces the available ascent time.

This bound is for the retained enemy loading/horizontal history and a bounce
as the new vertical mechanism. An earlier object load, different elevated enemy
origin, a fresh supported jump or another position update is outside its scope.
The source-apex relaxation is deliberately more generous than the real phase;
it is not an asserted reachable contact. No input pilot is justified by this
particular right-side bounce.

## Decision

No new input family is proposed from these three checks. Preserve the source
and exact failure prerequisites: a live enemy must first cross the low pipe
from a different height, or a later bounce must be available substantially
earlier/higher than the retained pair. Existing E044/E046 supports and tied
room arrivals remain unchanged. No faster next room or displayed finish was
measured by this audit.

```sh
python3 experiments/E055-alternate-contact-routes/shell-pipe-route/audit.py
```
