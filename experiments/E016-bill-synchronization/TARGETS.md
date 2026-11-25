# What must synchronize

These are search constraints and measured references, not hypothetical RAM
patches or claimed improvements. The verified disassembly is the pinned,
byte-identical SMB1 PRG0 build described in `../../docs/GAME_CODE.md`.

## Projectile timing and direction

`BulletBillHandler` (`prg.asm:5731`) chooses direction from integer Mario/enemy
positions, then writes horizontal speed$18 or$e8. A rightward cannon Bill moves
1.5 pixels per active frame. Its inherited horizontal fraction can shift the
trajectory by less than a pixel; it does not inherit an arbitrary faster speed.
For the final lower cannon at X3056, acceptance requires floor(MarioX)>=3097.
Ordinary Mario running is2.5 pixels/frame, so a Bill starting behind a full-speed
Mario does not catch him without terrain costs, a slower route or a changed
mechanism. This is a constraint on normal cannon behavior, not an impossibility
proof about every controller-driven glitch.

R000 accepted flight12225 -> Bill stomp12471 -> ending12475. E015's completed
slot-0 route accepted12275 -> stomp12521 -> ending12525. Both examples take246
frames to the stomp and250 to the ending. Use these as approximate alignment
anchors; new fractions, Mario geometry or timing require actual observation.
A direct Mario approach around12362 would require a much earlier Bill than a
one-frame cooldown advance. Separate that stronger synchronization objective
from any smaller verified record-time gain.

## Gameplay timer and fireworks

`RunGameTimer` (`prg.asm:5314`) skips ending engines below8 and death/invalid
vertical states; during ordinary gameplay the control counter reloads24.
`GameTimerFireworks` (`9601`) selects1,3 or6 fireworks for the corresponding
last clock digit, and255 (none) otherwise. The later score countdown must not
be mistaken for a gameplay timer change.

Independent E015 traces establish these anchors in unchanged8-2 timing:

| Gameplay clock | First observed ordinary-gameplay frame | Fireworks if selected |
| --- | ---: | ---: |
|340|12419|none|
|339|12443|none|
|338|12467|none|
|337|12491|none|
|336|12515|6|
|335|12539|none|

Pole processing can preempt that frame's gameplay-timer update. To use the335
window, measure the actual latched clock; do not assume a12539 pole already sees
335. E015's ordinary ascending route latched335 at12543 but lost the Bill-assisted
castle-walk skip. E016 attempts to shift the projectile and approach together.

The winning metric remains correct8-3 readiness before13122, followed by full
run verification. Improving E015's late six-firework candidate is cataloged as
a separate setup result and never reported as a record improvement.
