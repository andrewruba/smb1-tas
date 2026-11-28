# E223 · Return with a three-update 8-4 turn hop

R000 enters the water pipe on 16549, reaches playable water on
16719 and finishes on displayed axe frame 17868. Test for actual
destination 2/0, its pipe latch by 16548 and playable water by
16718. An earlier water start needs a complete original-start
pinned replay to establish an earlier displayed axe and the ending.

## Measured setup and height

E221's 85 distinct grounded 16501 states come from E213's
alternate outbound jump. First confirm their exact movie input
rows and archived game-state hashes as in E221. That scout
tried four and five A updates. It missed the earlier return by
2.375 pixels under the relaxed calculation and 6.625 pixels in
the closest actual return.

E141 checked a three-update hop from a different outbound
prefix. Its strongest replay lands on 16529 and projects
X3406.375 on 16548, 1.4375 pixels east of the mouth. An
earlier landing from the E213 start can leave more floor
updates to gain westward speed while the camera keeps an
earlier positive step.

Reproduce the landing ages from the dry-game
`CheckForJumping`, `JumpSwimSub` and `ImposeGravity` steps,
counting the A press as age zero. Read the original-start
E025 column observations and verify continuous flat ground
with open space above it in columns 214–219. Only model
Mario between X3422 and X3506.9375 inclusive, so both foot
and side probes remain inside those columns through landing.
The modeled apex and small Mario's head probe clear the
ceiling, and his side probes remain above the floor.
Water selection, actor contact and real landing still require
playback.

| Cached speed at launch | Earliest Mario Y | Floor age | Floor with 16503 / 16504 launch |
| --- | ---: | ---: | --- |
| 0–15 | 99 | 23 | 16526 / 16527 |
| 16–24 | 96 | 26 | 16529 / 16530 |
| 25 or higher | 92 | 23 | 16526 / 16527 |

## Finite controller comparison

From each of the 85 exact original-start states, use one or
two grounded combinations of Left, Right and B, including
released input and simultaneous directions. Make a fresh
three-update A hold on 16503 or 16504. Compare all physically
available cached-speed bands separately. A band without an
eligible prepared state records zero. On each airborne
update use all four directional masks. On the floor use
all eight Left, Right and B masks through 16532. Retain the
furthest camera at equal position and complete horizontal
movement state. Score positions that reach camera X3345,
allowing repeated positive crossings of the same integer pixel.

Prune histories outside the verified floor corridor and
histories more than eight pixels east of the generous
return projection. That projection allows up to two raw
speed units of westward acceleration per update up to cap
40, eventual Y80 support and Down. The mouth is at
X3404.9375 or farther west on 16548. At most six groups
use 30 million model updates and one million retained
states per group. A limit leaves the comparison incomplete.

Test real returns from up to eight of the closest poses
within two pixels of the relaxed cutoff. If none qualifies
within that envelope, test the best camera-eligible pose
of each group. Reuse E221's exact native continuation
from each modeled 16532 pose. Test a fresh Left+B+A
on 16533, or one Right or Left+Right setup on 16533
and the jump on 16534. Hold A for five through eight
updates. Use Left+B after release through 16547 with
or without B-only coasting from 16545. On 16548 use
Down alone or Left+B+Down. Use Down alone on 16549
and 16550. Resume R000 afterward, with at most 384
changed schedules and 149,163 native updates through
16723 including direct and restored R000.

Compare the original 16501 game state, the real turn landing,
the 16532 pose and the first destination selection on each
continued history. Require the change from engine state 8
to 3 at Y80 with destination 2/0, followed by playable
water with engine state 8 and destination 2/0. Verify the
best observed return in pinned FCEUX from power-on.

```sh
python3 experiments/E223-eight-four-three-update-turn/turn.py check
python3 experiments/E223-eight-four-three-update-turn/turn.py screen
python3 experiments/E223-eight-four-three-update-turn/turn.py play
```

Keep generated files and unselected movies under ignored
`local/experiments/E223/`.

## Result

The comparison completes 7,257,468 modeled updates. Neither
launch has a prepared standing pose. The running groups have
177 and 680 distinct prepared poses, but no running launch
reaches a camera-eligible terminal pose within the return
envelope. Both 16–24 groups reach X3444.3125 at raw speed
−24 on 16532. Their most favorable projection is
X3407.8125 on 16548, **2.875 pixels short**.

The two prepared returns supply 96 actual controller
histories. All 96 match the full archived start at 16501,
their predicted 16529 or 16530 landing, and their expected
16532 position, movement and camera. Each advances the
camera to X3345 and selects destination 2/0 on 16516.

The [closest return](candidates/closest-return.fm2) reaches
X3420.3125/Y85 at raw speed −24 on 16548, **15.375 pixels
east** of the water mouth. None of 96 modified histories
latches or reaches playable water through 16723. R000's
direct and restoration comparisons retain entry on 16549
and playable water on 16719. Pinned original-start FCEUX
reproduces the closest return through 16723 and matches
all 31 shared full-RAM observations.

[Compact evidence](evidence.json)

```sh
python3 experiments/E223-eight-four-three-update-turn/catalog.py \
  | diff -u experiments/E223-eight-four-three-update-turn/evidence.json -
```
