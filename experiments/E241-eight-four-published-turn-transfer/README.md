# E241 · Transfer the earlier published water-pipe turn to small Mario

R000 starts playable fish room on 16354, loads destination 2/0 on
16515, and enters the water pipe on 16549. The earlier pipe target
is 16548, with correct playable water on 16718. The next score is
the displayed axe and ending from the original power-on.

E240 verified that MrWint's [3665M](https://tasvideos.org/3665M)
and HappyLee and Mars608's [3728M](https://tasvideos.org/3728M)
start the fish room at X3128/Y144 with zero velocity and select
water at elapsed update 160, ahead of R000 by one update. Before
the return jump, MrWint grounds on elapsed 177 at X3441.9375/Y128
and reaches X3440.3125/Y128 at raw −26 one update later. R000 is
X3443.25 at the latter moment, with the same velocity. MrWint's
actual return already lands on the water pipe on elapsed 192,
but on elapsed 194 it is X3406.4375. The mouth needs X3404.9375
or farther west. The two author movies tie playable water.

R000 uses an extra grounded facing change before the return jump.
The leftward acceleration after that preparation can carry the
verified early X advantage, if the faster approach clears the left
side of the water pipe. The pipe's east edge is at X3424.
Small Mario's left probe at X+2/Y+24 can hit it if
he reaches X below 3422 before rising above Y88. A faster western
line can require a different contact timing. Compare the exact
author turn inputs and the possible R000 handoffs in actual play.

## Fixed controller test

Start after R000's original row 16354. Assign controller 1 from one
of the exact source movies, aligned to its verified playable fish
room. Preserve R000's controller 2, commands and remaining rows.
For each donor compare the following ten schedules.

- Preserve elapsed updates 1–195 from the donor, with or without
  the earlier Down on 194.
- Preserve the donor through elapsed 160, 177 or 178. Use the
  inherited R000 return thereafter, with Down on elapsed 194.
- Use the 178 handoff with a one-update horizontal change on
  elapsed 184, 186, 187, 188 or 189. Use neutral on 184/186/188
  and Right on 187/189. Preserve the R000 A and B buttons.

All templates preserve simultaneous directions. Evaluate the 20
changed histories, direct baseline and restored repeat through
16740, with at most 26,000 native advances. Verify actual water
selection, return ground, pipe latch and playable water. Replay
the best earlier section or the strongest new live approach in
pinned FCEUX. If a candidate advances water, retime and replay the
remainder from power-on before claiming a displayed saving.

```sh
python3 -B experiments/E241-eight-four-published-turn-transfer/transfer.py check
python3 -B experiments/E241-eight-four-published-turn-transfer/transfer.py play
```

## Transferred route and timing check

MrWint's [complete fish-room input](candidates/published-turn.fm2)
transfers to small Mario. The first 160 updates select water at
X3456/Y113 and camera X3345. The exact return reaches X3406.4375
on 16548 and latches on 16549. Pinned FCEUX verifies playable water
on 16719. The other author's transfer does not reach the selector
in this small-Mario comparison.

The mixed MrWint/R000 handoffs hit the east edge of the water
pipe on 16541 at Y92. Delaying the crossing with one horizontal
pulse moves that contact to 16542 at Y89 in three histories. On
16542 there are six updates left to the earlier pipe target. At
raw −40 they cover at most 15 pixels. Reaching X3404.9375 on the
deadline requires X3419.9375 or west on 16542. At Y88 or lower on
screen, avoiding the pipe's left-side probe requires X3422 or east.
An ordinary fresh running jump from Y128 on 16534 reaches only Y88
at best on 16542. An earlier takeoff or a different geometry is
needed for that faster handoff.

Reproducing the early turn one update sooner would also require the
previous grounded posture sooner. At elapsed 138 the transferred
movie is X3430.75 at raw 40. To arrive at the original elapsed-155
pose by elapsed 154, grant the cap and two raw units of braking per
update while requiring final raw speed at most 10. The 16 updates
can cover at most 25 pixels, reaching X3455.75, a quarter pixel
short of X3456. This bound keeps the measured 138 root and applies
to an exact one-update advancement of that turn setup.

Determine whether the earlier selection affects the inherited
underwater and final-room inputs after the tied playable arrival.
Replay the one fixed selected movie from power-on with the unchanged
calibrated timing tool to 19000, including the original suffix and
the ending. There are no additional controller changes.

```sh
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy python3 -B scripts/measure_timing.py \
  --movie experiments/E241-eight-four-published-turn-transfer/candidates/published-turn.fm2 \
  --out local/experiments/E241/finish-001 --limit 19000
```

## Verified result

All 20 changed histories and both controls completed. The ten
MrWint policies load water on 16514. Only the exact transfer and
its early-Down check reach playable water, both on 16719. Pinned
FCEUX matches all 2,048 RAM bytes at 197 native observations for
the selected exact transfer, including the first playable water.

The full replay reaches the internal axe on 17867, the displayed
axe on **17,868**, and the ending on 18757. The three PNGs around
the displayed axe match the E001 calibration byte for byte.
This verifies a reusable earlier-selection route in small Mario at
the same full-run time. There is no verified earlier water or finish.

```sh
python3 -B experiments/E241-eight-four-published-turn-transfer/results.py \
  | diff -u experiments/E241-eight-four-published-turn-transfer/evidence.json -
```
