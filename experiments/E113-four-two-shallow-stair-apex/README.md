# E113 — Use a shallow apex at the 4-2 warp-room staircase

R000 reaches playable 8-1 on 7933. E017's verified retimed
route enters the final World 8 pipe on 7714. Entry by 7710
may reach the next level on 7912. The alternative here is a
shorter route through the left stair and roof junction.
An earlier correct 8-1 must survive the full calibrated
power-on replay in pinned FCEUX.

The highest stair is X752–767 with top Y80, and the roof
begins at X768/Y64. Mario's right side samples X+13/Y+24
and his right foot samples X+12/Y+32. The PRG0 jump profile
for cached raw speed 16–24 starts at vertical speed −4, with
fall force 96. With one update of A from Y64 the source
predicts a shallow apex of Y37, already past the window that
would snap feet onto the roof at Y32. While Y is 37–47 and
the right foot overlaps the roof, moving left can produce
one-pixel rightward foot corrections in `ImpedePlayerMove`.

E101 verified rightward corrections to X758.125/Y46 and
ground at X757.1875/Y48. An exact different prefix predicts
X760.25/Y47 on 7559, then a Y48 support at X759.25 on 7560.
A useful route would still need to take the inner probe at
X766, get inside the solid left wall and survive in the
ordinary chamber. Measure the deeper contact independently.

## Fixed shallow-hop scout

Use the original-start E101 `lower-step.fm2` through 7539.
Mario is grounded at X734.5625/Y64 and raw speed 40.
Apply Left+Right+B on 7540 to select raw speed 24 while
setting facing 3. On 7541 apply Left+A or A by itself, and
on 7542 apply Right. Hold A for one or two updates.

Use Left for zero to four updates beginning 7543, then
Right until the chosen correction input on 7554–7557.
Apply Left for one or two updates there, then use neutral
through 7563. This makes 160 changed histories, including
the exact prediction with Left+A7541, Left7543–7545, and
Left7556 alone. There are 11,427 native updates including
both parent controls. Use the stock PRG0 ROM, original
commands and the original controller 2.

Observe X and Y across the first stair edge, the lower
apex, inward foot corrections, highest-step support and
inside chamber position. Replay the measured deepest path
and check the source-predicted contact in pinned FCEUX.
A distinct stable support or actual chamber position can
earn a separately defined jump or entry test.

```sh
python3 experiments/E113-four-two-shallow-stair-apex/scout.py --check
python3 experiments/E113-four-two-shallow-stair-apex/scout.py
```

Bulk observations stay under `local/experiments/E113/`.

## Result

All 160 changed input histories and the parent restoration check
completed. All 160 reached Y37–39, three produced an inward
contact, and 61 found support on the highest stair. None reached
the chamber. The exact predicted input sequence tied for the
furthest contact and was selected for replay.

| Frame | X | Y | Observation |
| ---: | ---: | ---: | --- |
| 7542 | 738.9375 | 56 | Clears the lower stair at raw X speed 24 |
| 7552 | 752.875 | 37 | Shallow apex |
| 7555 | 756.375 | 39 | First side contact clears horizontal speed |
| 7556 | 757.25 | 41 | First inward foot correction |
| 7559 | 760.25 | 47 | Fourth inward foot correction |
| 7560 | 759.25 | 48 | Lands on the stair and moves one pixel west |
| 7563 | 756.25 | 48 | Side contact continues moving Mario west |

The furthest shallow contact is 1.0625 pixels east of the
[E072 native observation](../E072-warp-room-stair-side/README.md)
and 5.75 pixels short of Mario's X766 inner-probe position.
The Y48 landing is 6.75 pixels short. The sequence confirms
that a one-update A press can create four inward corrections
from below the roof. It produced no chamber entry, pipe entry,
or new timing split within the tested horizon.

Pinned FCEUX replayed the [selected movie](candidates/shallow-stair-contact.fm2)
from power-on through 7563. The full 2 KiB of internal RAM
matched the native trial on all 24 changed updates. Read-only
collision observations confirm the four inward corrections on
7556–7559. See the [compact evidence](evidence.json) and
[catalog script](catalog.py).

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E113-four-two-shallow-stair-apex/candidates/shallow-stair-contact.fm2 \
  --out local/experiments/E113/fceux-contact-001 --start 7539 --end 7563
python3 experiments/E113-four-two-shallow-stair-apex/catalog.py
```
