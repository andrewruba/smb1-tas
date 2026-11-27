# E110 — Land higher on the 1-1 bonus-room wall

R000 first controls the bonus room on 655 at X24/Y48 with
zero horizontal speed and force. It reaches the side pipe on
766, the surface on 1048 and playable 1-2 on 2486. The local
target is pipe entry by 765. Any earlier pipe entry needs an
actual playable 1-2 start by 2465 and ultimately a full verified
finish to establish a frame-rule saving.

E069 reached X13.9375/Y128 on 677 during the first fall.
It varied the inputs before holding Left. A new neutral
update during that leftward motion changes the horizontal
remainder and the update on which Mario first overlaps the
wall. The source calculation predicts a descending foot
at X12.9375/Y112 on 673, then a side correction one pixel
right with raw speed zero and cached speed 19. The left foot
uses X+3 and the wall ends at X15. `DoFootCheck` lands on
a solid sample with low Y nibble below 5. `ImpedePlayerMove`
can change X and clear actual speed after that landing.

## Controller histories

Use the original-start R000 movie and branch after 655.
Use neutral on 656 and Left on 657–673 except for one
neutral update on 663 or 664. Keep a matched continuous-Left
control through 673. A fourth history puts the neutral on 665
and uses Right on 673 to select a different remainder.

For each of the four prefixes, try a fresh Right+B+A on 674
with a one-, six-, 14-, or 32-update A hold, then keep Right+B.
Separately release A and depart on 674 with Right+B or
Left+Right+B. For each of these two departures test an
uninterrupted run and a possible fresh A at 705, 706 or
707 for one, six or fourteen updates. Use Right+B throughout
the remaining updates. This gives 96 changed histories
through 800, plus the automatic direct and restored controls
and a ceiling of 14,865 native updates. Controller 2,
reset and original movie rows outside the edits are inherited.

The walking cap of 24 applies to the immediate jump from
the predicted high contact. The post-contact effective
Right from Left+Right+B may set facing 3 on the ground
before the fall, doubling the later airborne acceleration.
The source-only forecast for the strongest such prefix
is X45.875/Y176 on 704 at raw speed 24. Even granting
two raw units of acceleration per next update and ignoring
the shelf, that floor departure is bounded at X194.875
on 765, short of the X195 side-probe threshold. Use real
game observations to check the two departure mechanisms
and detect any different support or pipe outcome.

Record the initial wall contact, fresh A, bottom and
coin-shelf landings, and engine-2 pipe entry. Replay the
selected high contact and best new departure from power-on
in pinned FCEUX. Measure the surface and 1-2 separately if
an early entry earns that continuation.

```sh
python3 experiments/E110-one-one-high-wall-support/scout.py --check
python3 experiments/E110-one-one-high-wall-support/scout.py
```

Bulk logs and unselected input movies stay under
`local/experiments/E110/`.

## Verified result

All 96 changed histories completed. The three prefixes with
a mid-fall neutral update produce the Y112 foothold on 673
in 72 trials. The [retained high wall jump](candidates/high-wall-jump.fm2)
grounds at X13.9375 with raw speed zero, cached speed 19
and collision mask 253. It accepts the next A and reaches
X14/Y108 on 674. Holding Left on 663 in the matched control
instead triggers a side correction on 672 and leaves Mario
falling at Y112 on 673. The new contact is 16 pixels higher
and four updates earlier than E069's first-fall foothold.

Left+Right+B on 674 sets facing 3 and begins the longer
rightward fall from the wall. This prefix reaches the bottom
on 704 at X45.875/Y176, raw speed 24 and force 48. The
[earliest shelf continuation](candidates/earliest-shelf.fm2)
then jumps on 706 and reaches X52.25/Y128 on 719, twelve
frames after R000's shelf landing. The furthest changed
position on the 765 deadline was X148.9375/Y128.
No changed history entered the side pipe through 800.

Pinned FCEUX 2.8.0 replays both selected movies from
power-on through 800 and matches 1,512 values from 108
native observations. These replays establish the wall
interaction and both departures. [Compact evidence](evidence.json)

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E017-acceleration-physics/physics/trace.py \
  --movie experiments/E110-one-one-high-wall-support/candidates/high-wall-jump.fm2 \
  --out local/experiments/E110/fceux-wall-001 --start 655 --end 800
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E017-acceleration-physics/physics/trace.py \
  --movie experiments/E110-one-one-high-wall-support/candidates/earliest-shelf.fm2 \
  --out local/experiments/E110/fceux-shelf-001 --start 655 --end 800
python3 experiments/E110-one-one-high-wall-support/catalog.py
```
