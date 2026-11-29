# E281 — Audit stock enemies for the fast 8-3 castle ending

R000 starts playable 8-3 on 13122 and playable 8-4 on 15223. An
earlier comparable ending needs the timer write by 14929. E264 identifies
the rising Y165–167 shaft band at X3414–3417. E268 places the last
conditional no-fireworks grab on 14658 if castle task 2 begins on the
following update. E272 verifies that a −3 Bill bounce can make this
contact. E274 verifies underfloor and −4 Koopa-family alternatives in
other levels. Determine what the stock 8-3 actors can supply.

## Read-only comparison

Use the original-start R000 E025 position and loaded-column traces,
the stock `E_GroundArea2` records, and the pinned gameplay source.
Inventory live actors and their spawn positions. For a Hammer Bro,
relax the camera and Mario's approach to the earliest ordinary spawn,
then grant continuous eastward travel through the last useful grab.
For the eastmost Koopa, verify the existing stop on the ordinary floor,
the first pipe barrier and the nearest genuine floor gap. Check
walking into that gap, a hypothetical fast west kick, a low reversal,
and whether an uninterrupted east kick can stay within reach of Mario.
Keep position and timing bounds distinct from archived observations.

The audit spans playable 8-3 through 14658 and checks the ending budget
against the measured 14929 cutoff. It uses zero new input histories or
emulator runs. A future gameplay plan would first need an affordable low
contact or a retained lower footing with a path to the flag. An actual
gain requires playable 8-4 before 15223 and a calibrated finish replay.

## Direct bounce from a stock actor

The enemy stream ends with Hammer Bros at X2832 and X2960. The
eastmost Koopa is at X2192, and the jumping Paratroopas start at X480
and X1488. There is no Beetle or Spiny in the stock 8-3 stream or
the archived active-level inventory. The Piranha at X2696 dispatches
directly to player injury, as do live thrown hammers. The flag and
castle star have dedicated object routines.

The last Hammer Bro spawns on 14231 at X2960/Y184 and camera X2658.
It is at X2975 on 14300, gives Mario a −3 bounce on 14310, and is gone
by 14340. Grant immediate 2.5-pixel running from X40 on 13122,
scrolling with the minimum 80-pixel separation, and immediate parsing
at camera X2657. A hypothetical spawn on 14201 followed by constant
eastward movement at the Bro's 0.25-pixel cap and no despawn still
reaches only X3075.4375 by 14658. Even granting the full horizontal
box overlap and all 26 ordinary rising updates from a −3 bounce at
the minimum gravity of 30/256, Mario reaches at most X3149.9375
during the rise. The last gap starts at X3152 and the shaft at X3414.
Bumping a block beneath a Bro marks it defeated, with no live shell
conversion supplied by that branch.

The X2192 Green Koopa actually becomes a stopped shell at X2163/Y184
on 13984. Mario is then X2153.0625/Y174 with raw +40 and vertical
speed −4. The shell remains at X2163/Y184 through 14062 in R000.
East of the Koopa there is flat ground and no elevated or bumpable
tile before the X2688–2719 pipe. An ordinary Y184 rightward shell's
X+16/Y+20 forward probe hits the pipe body at row Y192. Up to three
pixels of movement before that check give integer shell X2674 at the
limit. A −4 bounce from there allows Mario at most X2773.4375 while
rising, even with the entire box overlap and 35 full-speed updates.
This calculation is for an ordinary floor kick. It grants no effect
from an actor already below the floor.

## Earlier gap and a low-shell reversal

The nearest genuine earlier gap is X2048–2079 in both lower rows.
Its west lip is a pipe that ends at X2047. Its east lip begins the
continuous Y208/Y224 floor at X2080. The Koopa's X+8 foot probe loses
support on a westward crossing below X2072. Grant the earliest
relaxed spawn on 13894 and 0.5-pixel westward walking from the same
update. It cannot begin falling before **14134**. Even placing Mario
at X2083 at that point, just beyond a generous overlap, and granting
an instant low setup and continuous capped running, Mario reaches
only X3393 on 14658. The earliest shaft alignment is **14667**. This
bounds a walking entry followed by a player-dependent setup.

A fast **west** kick changes the budget. An optimistic approach that
grants an instant kick as soon as Mario can get east of the walking
Koopa allows a kick on 13968 and the gap threshold on **13995**. It
omits the stomp, separation, vertical alignment and fall, so those
frames are limits on that simplified setup. A runnable starting point
for a future test is the stopped shell already present after R000
13984. A turn during the bounce could keep Mario near its east side
before the shell revives or is erased.

The code permits a specific low reversal. On losing floor support,
a moving shell gets bit 6, falls, and slows from 3 to 1.5 pixels per
update. From Y184 with zero vertical motion, gravity 61/256 reaches
Y194 by the tenth falling update. Its west side cannot reach the
X2016–2047 pipe before the fifteenth. The pipe therefore supplies no
automatic reversal for this floor-height launch. A descending, eligible
player overlap can stop the shell, apply −4
to Mario and leave the shell in state `$04`. A separated second
contact with Mario west of the shell can set state `$84` and raw +48.
If its low height is already Y194 or below on screen, the terrain
check's byte addition wraps and ordinary background handling exits.
With bit 6 cleared, shell movement can then keep this low height.
The gap may offer such a catch. It needs a real descending contact,
clearance of the overlap latch, an actual kick from the west and a
live resulting state. None is observed in the archived baseline.

Granting a low shell at X2072 and Mario independently near the flag,
the shell alone could reach the donor-style X3395 contact region in
441 eastward updates. A player who actually kicks it from the west
cannot sustain that separation. The shell moves 3 pixels per update
and Mario at most 2.5. Even with equal starting integer X and every
fractional pair, the boxes can still overlap only through update 23.
This bounds one uninterrupted fast east kick. An early low shell
could still matter locally if it gives Mario interior Y192 support
at the X2080 lip or if another verified contact changes the shell's
pace. A supported exit also needs a route across the later
X3152–3327 gap and the rising flag attachment by the ending cutoff.

Source anchors in `prg.asm` include `ProcessEnemyData` (6858–6994),
`MoveHammerBroXDir` (8316–8334), `HandlePECollisions` (10505–10558),
`EnemyStompedPts` and `HandleStompedShellE` (10649–10698),
`EnemyToBGCollisionDet` and `LandEnemyProperly` (11636–11777),
and `ChkForRedKoopa` through `SubtEnemyYPos` (11822–11917).

The [compact evidence](evidence.json) pins the original-start traces,
enemy records, source and E268 timing evidence. The check reads them
without starting an emulator.

```sh
python3 -B experiments/E281-eight-three-stock-enemy-reach/audit.py \
  | diff -u experiments/E281-eight-three-stock-enemy-reach/evidence.json -
```
