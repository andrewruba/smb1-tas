# E176 · Compare the lower lava-gap landing in 8-4

The newer walkathon enters the first 8-4 pipe one frame earlier than the
older walkathon. This read-only comparison uses the three original-start
FCEUX traces from [E085](../E085-eight-four-walkathon-pipes/README.md), the
direct running jump from [E076](../E076-eight-four-shore-jump/README.md), and
the loaded terrain from [E025](../E025-next-route-tests/README.md). It asks
whether the walkathon offers a different support, forward platform carry, or
camera route that could advance the running movie's first pipe. It uses zero
new controller histories or emulator runs.

## Measured comparison

All elapsed frames are relative to the first playable 8-4 update in each
movie. Y is Mario's game position, 32 pixels above a foot landing.

| Movie | Platform support | Lower stop | Normal shore at Y128 | Four-page loopback | Correct pipe | Playable room two |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| R000 | +443 | — | +480, X1190.0625, raw speed 40 | +518 | +524 | +694 |
| E076 direct jump | — | — | +480, X1190.0625, raw speed 40 | +518 | +524 | +694 |
| Older walkathon | +715 | +776 | +800, X1190.4375, raw speed 14 | +859 | +875 | +1045 |
| Newer walkathon | +705 through +715 | +776 | +800, X1191.0625, raw speed 16 | +858 | +874 | +1044 |

The newer walkathon touches the platform ten updates earlier and rides ten
more updates. On 21704 Mario advances 0.5 pixel at raw speed 24, one pixel
less than the usual 1.5-pixel step. The other supported updates have no
displacement beyond ordinary speed. The older walkathon and R000 each leave
after one supported update with zero extra displacement.

Both walkathons next ground briefly at X1187/Y192, speed zero, camera X1076
and side timer 16. The observed terrain has open air through X1199 and a solid
shore column at X1200–1215 down to Y224. The position, cached speed and tile
data agree with the following collision order. Both moves advance to X1188
before contact. The right foot at X1200/Y224 lands first. The side probe at
X1201 then touches the same column, moves Mario back one pixel and clears raw
speed. This is a source reconstruction from archived frame-end positions and
terrain, with no instruction hook for the two walkathon contacts. Relevant
PRG0 routines are `DoFootCheck`, `LandPlyr`, `DoPlayerSideCheck`,
`ImpedePlayerMove` and `BlockBufferCollision`.

Both walkathons leave that low position on the following update and regain
normal shore support on +800. The newer movie is 0.625 pixel farther east
with two more raw speed units at that landing. At +820 it is 1.5625 pixels
ahead. The newer movie reaches the same loopback one update earlier, with
camera X140 in both movies on their respective loopback updates, and enters
the same pipe one update earlier. All four movies take 170 updates from the
pipe to playable room two. The faster walkathon's measured lead lies in the
recovery and subsequent approach.

## Timing discriminator

With the ordinary pipe geometry, the running movie needs X276 by 15746.
R000 and the direct jump each have X273.5625 that update. An alternate
post-gap landing needs at least 2.4375 pixels of additional progress by that
update, or a distinct verified route into the correct room. The low support
requires reaching X1188 before the side correction. On the capped R000 line,
that first happens on 15703, when R000 is already on the normal shore at
X1190.0625 without a slowdown. Substituting the observed low stop would
already cost 3.0625 pixels by 15703 and clear Mario's speed. Even granting
immediate running speed gives X270.5 on 15746 after the loopback, 5.5 pixels
short of the pipe. The platform offers no positive carry during the observed
donor ride.
[E027's platform timing audit](../E027-object-discovery/platform-load-audit.md)
also places the earliest positive platform phase too late for the existing
running approach.

The direct route still reaches room two on 15917 and the calibrated displayed
finish on 17868. The donor data supports closing the low-landing transfer
from the observed approach. Any proposed continuation would need a measured
forward displacement or another way to load the correct room by 15916.

## Reproduction

The [compact comparison](evidence.json) records the frame-level evidence,
terrain bytes, and hashes of the existing inputs. Verify it from the project
root against the archived E025/E076/E085 observations.

```sh
python3 experiments/E176-eight-four-lava-shore-compare/compare.py \
  | diff -u experiments/E176-eight-four-lava-shore-compare/evidence.json -
```
