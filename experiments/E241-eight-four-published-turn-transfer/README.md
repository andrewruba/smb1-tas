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
