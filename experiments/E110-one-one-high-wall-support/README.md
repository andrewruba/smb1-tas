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
