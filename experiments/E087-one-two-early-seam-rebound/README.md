# E087 — Rebound immediately from the early 1-2 exit-wall support

R000 crosses X2688 on 3594, enters the World 4 warp pipe on 3766, and starts
playable 4-1 on 3981. Under the measured E011 loading phase, a pipe by 3758
could reach play on 3960. Compare actual playable 4-1 and require the calibrated
original-start displayed finish below 17868 for promotion.

E075's upper-lift route supplies a Y64 wall support on 3571, seven updates
before the stock Y64 support at 3578. It is 4.875 pixels farther left than
that later stock support, and the earlier test let it slip back out of the
wall. The tested single rebound began on 3577 or later from different
near-apex approaches. Other archived E075 contacts ground at X2678.375 on
3575 and X2681.375 on 3578. The latter is 1/16 pixel farther right than
R000 at the same frame and carries a different horizontal force and facing.
Unlike the prior routes, the present family can jump on the first update
after each actual support and use a second fresh A if the first head bump
returns Mario to the footing.

In verified PRG0, `LandPlyr` creates the grounded state needed by
`CheckForJumping`, and a fresh A clears the vertical fractions and picks
a jump profile from cached horizontal speed. Moving direction and actual
speed determine whether `ImpedePlayerMove` rewrites X, while the head probe
may end the upward arc. A jump from the westernmost foothold starts farther
from the ceiling contact and may preserve a different set of positive
corrections. Test which part of the wall can actually be crossed and
retain the movement state and camera through the following platform.

## Fixed native search

Each branch replays its exact stock-ROM parent from power-on. The seed hashes
are checked in `rebound.py`, and the source rows are under the ignored E075
run directories.

| Seed | Completed branch frame | X/Y | Raw/cache speed | Force |
| --- | ---: | --- | --- | ---: |
| `early` | 3571 | 2676.4375/64 | 0/40 | 104 |
| `middle` | 3575 | 2678.375/64 | 0/1 | 132 |
| `stock-clock` | 3578 | 2681.375/64 | 0/1 | 132 |

- Use the four starting updates after each branch for the first takeoff.
  On its first update, use A alone or A with Right, Left, or Left+Right.
  Before the jump and on the remaining jump/hold updates use no steering.
- For two rebounds use a first A hold of one, two or four updates. Try
  the second fresh A alone three to seven updates after the first, with
  at least one released-A update between them. Three updates after the
  second press, start either two or four Left+Right updates, then hold
  Right+B through 3635.
- For a longer single rebound use a first A hold of four, six, eight or
  twelve updates, coast for one or five updates after the hold, then hold
  Right+B through 3635.
- This gives 544 changed histories per seed and two automatic controls per
  batch. The update ceilings are 38,515, 36,335 and 34,700 respectively.
  Observe any earlier X2688 crossing, first raw speed40 beyond it, and
  X/camera position on 3635. Record actual complete warp timing only if a
  surviving contact is competitive with R000's later setup.

```sh
python3 experiments/E087-one-two-early-seam-rebound/rebound.py
python3 experiments/E087-one-two-early-seam-rebound/rebound.py --run early
python3 experiments/E087-one-two-early-seam-rebound/rebound.py --run middle
python3 experiments/E087-one-two-early-seam-rebound/rebound.py --run stock-clock
```

Only controller 1 changes inside the fixed windows. Reset rows and controller
2 are inherited. Trial movies and exhaustive logs stay under ignored
`local/experiments/E087/`.

## Results

Pending the fixed scout.
