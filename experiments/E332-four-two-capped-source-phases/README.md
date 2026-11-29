# E332 · Vary the capped approach phases before the 4-2 source pipe

E311 reaches the intended source pipe on 7161 and World 8 on 7711.
The target is source pipe 47/0 by 7160, World 8 by 7710 and playable
8-1 by 7912. A full-run gain needs the original-start calibrated axe.

## Starting state and hypothesis

Use the pinned E311 `remake-from-r000.fm2`. On 7142 small Mario is
X1311/Y94, camera X1179, raw and cached speed 40, force 216, facing
and moving east. The observed route covers 2.5 pixels on every update
from 6843 through 7142. E306 grants all ordinary late brake inputs
from the force-216 root. Its best zero-scroll mouth projection on
7160 is X1347.375, 5/8 pixel short of X1348. That experiment fixes
the starting force and facing. E210 grants phases after 7152 and
starts from raw 40, after the earlier brake window used in E306.

Airborne Right at the running cap adds 228 to force without changing
displacement. B alone retains that displacement and omits the force
step. E218 verifies this preparation in an earlier dry stretch.
The pinned E311 trace contains 63 eligible capped updates on
7078–7100, 7102–7114 and 7116–7142, enough to produce every
four-aligned remainder by removing Right on zero to 63 such updates.
Test whether any phase buys the last part of the mouth position.
Test a second arithmetic envelope with either facing to measure the
potential of a different earlier facing setup. Cite that relaxed
choice separately from the controllable coast preparation.

## Bounds and decision gates

Check E311's movie, ROM, emulator and trace hashes. Check every
eligible coast update in the pinned route and match the inherited
E311 original-start trajectory through 7160 using E306's movement
calculation. Replay E306's known bound as a control. Then reuse
E210 movement and E306's deadline comparison from 7142, first with
all 64 four-aligned forces and stock eastward facing, then with
either facing. Keep the farthest X for each identical horizontal
state each update and retain the winning initial force, facing and
earliest position gate. Grant independent grounded input filtering,
both movement routines, legal foot height and the needed camera.
Zero saved whole-pixel scroll and the actual level geometry remain
requirements for any gameplay candidate. Use up to 500,000 states
per layer and 30 million total movement or latch checks per arm.

A qualifying east-facing bound earns a native phase preparation from
E311 through 7142, with an unchanged restoration comparison. Test up
to eight distinct starting forces with qualifying bounds or useful
braking ties, always clearing Right on the last eligible number of
updates and preserving A, B, controller 2 and all movie commands.
Check X, Y, movement state and camera against the pinned route from
7078 on. Screen up to 384 actual brake continuations through 7160,
using supported dates, field changes and controller choices from
the relaxed leaders. Use at most 35,000 native advances over both
stages. A candidate must actually latch with zero saved scroll and
must retain destination 47/0 through descent in the native replay.
Pin that candidate from power-on through the World 8 pipe and
playable 8-1. A qualifying west-facing calculation would first need
a separate bounded experiment to reach that distinct start.

Keep bulk calculations and emulator evidence under
`local/experiments/E332/`. Store compact bounds and selected
candidate movies here.

## Result

The E311 replay checks 299 uninterrupted running-cap updates and
all 63 eligible coast positions. The source model also matches its
18 inherited movement updates through 7160 and reproduces the
5,206,507-check E306 control and its complete report.

All 64 east-facing phases complete **6,376,990** movement or latch
checks. The wider envelope with both facings completes **6,392,657**.
Both give the same position limits:

| Intended source-pipe frame | Maximum X for the entrance-column check | Gap to X1348 |
| ---: | ---: | ---: |
| 7158 | 1342.375 | 5.625 pixels |
| 7159 | 1344.875 | 3.125 pixels |
| 7160 | 1347.375 | 5/8 pixel |

The best bound ties E306's force-216 result. Force zero with the
stock eastward facing also reaches it, but no phase or facing buys
any of the missing 5/8 pixel. A correct source entry from this route
needs more position or a different movement state before the brake,
or a terrain interaction that was outside the calculation. No
starting phase qualified for a new gameplay trial.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E332-four-two-capped-source-phases/phases.py \
  | diff -u experiments/E332-four-two-capped-source-phases/evidence.json -
```
