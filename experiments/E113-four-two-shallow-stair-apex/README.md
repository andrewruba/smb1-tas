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
