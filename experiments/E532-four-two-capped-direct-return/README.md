# E532 · Combine the faster right-pipe start with the direct return

R000 is the full-run timing reference. E518's two-jump return
reaches World 8 on 7711. E530's direct jump passes the middle
pipe and enters on 7712, but it is 33/16 pixel farther east
than E518 on 7710. E530 keeps the initial two preparation
rows fixed or changes one grounded row. E486 bounds the
earlier 7710 latch from this support without assuming a
particular jump. Measure which part of its horizontal
allowance is compatible with the new one-jump route.

## Bounds

1. Authenticate the original-start E518 7659 support and the
   E530 direct tape through 7712. Verify the loaded roof and
   pipe tiles against E025 and reproduce the ordered right
   and left pipe movement and head contact. Read the verified
   `OnGroundStateSub`, `X_Physics`, `JumpSwimSub`,
   `HeadChk` and `HandlePipeEntry`. Keep the intended 47/0
   source, warp control 6 and camera X770.
2. Starting from E518's X937.75/Y128, raw −24 pose on 7659,
   vary effective grounded direction and B inputs until a
   fresh A on 7660–7672. Keep each exact right-pipe state,
   including force and facing, and one actual input prefix.
   At the launch compare Left+B+A, Right+B+A, Left+Right+B+A
   and A+B alone. Use Left+B afterward and compare each
   continuous A length 1–32. Keep only paths with both
   lateral directions available.
   Score the 7710 position for the fastest entries and test an
   independent Down on 7710, 7711 and 7712 through the
   ordered pipe probes. A direct route must have no
   intervening middle-pipe or floor support. Allow four
   million total transitions and 90,000 live states per
   date in each of the preparation and direct groups.
   Prune by a favorable westward pace bound for the
   7712 mouth. Report any
   unfinished date without inferring a limit for it.
3. Replay up to four new leaders with a measurable advance
   over E530 or an earlier proper latch, with at most
   8,500 native advances through 7714. Pin one useful
   trajectory from the original start. Score the actual
   earlier World 8 latch by 7710 and playable 8-1 by 7912
   before claiming a saved frame rule. An earlier playable
   split also needs the calibrated displayed axe. Preserve
   FM2 commands, the two controller ports and opposing
   direction inputs. Keep bulk traces under ignored
   `local/experiments/E532/`.

## Results

The ordered calculation completed 308,134 updates. It
excluded 2,087 intermediate supports and found 314 direct
mouth states on 7712. No tested direct state admitted Down
on 7710 or 7711. All four selected paths entered World 8
on 7712 in native replay. Pinned FCEUX from the original
start matched all 56 shared samples for the retained movie.

The [retained movie](candidates/faster-direct.fm2) uses
Left+B on 7660, Left on 7661–7663 and Right on 7664.
It then jumps with Left+A+B on 7665 and holds A through
7679. Mario reaches raw −40 on 7671 at X913.75/Y96 and
regains support on the left pipe on 7707 at X823.75.

| Checkpoint | E530 direct | E532 direct | E518 two jumps |
| --- | ---: | ---: | ---: |
| X on 7710 | 817.25 | 816.25 | 815.1875 |
| World 8 latch | 7712 | 7712 | 7711 |
| Playable 8-1 | 7933 | 7933 | 7933 |

The new preparation gains one pixel on the direct route
by 7710. The 7710 mouth ends at X812.9375. From the
pinned 7710 position, the ordered model gives X813.8125
for an immediate Down on 7711, still 14/16 pixel east of
the mouth. The frame-rule result remains unchanged. E486's
horizontal ceiling is already faster than this direct route
from the same support. An earlier or farther-west first
support could change that bound.

[Compact evidence](evidence.json)

```sh
set -o pipefail
experiment=experiments/E532-four-two-capped-direct-return
python3 -B "$experiment/pace.py" | diff -u "$experiment/evidence.json" -
```
