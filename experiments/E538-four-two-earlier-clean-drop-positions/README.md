# E538 · Carry the earlier clean 4-2 fall farther west

Use R000 for timing and E131's independently verified early
clean drop, which releases at X957 on 7629, raw +16, and
lands at X944.0625/Y128 at raw −24 on 7657. E534 doesn't
reach this early right-pipe comparator from its slower E278
prefix. E131's seven air policies don't allow a later change
of direction around the actual lip. E266's independent air
comparison prunes paths that cannot tie E122's projected
7710 return. Test for smaller gains at the real 7657 support.

## Bounds

- Authenticate the original-start E131 archive on 7620–7657
  and a fresh original-start control on 7617–7657. Verify the
  exact E122 prefix through the intended 7161 source, the
  locked X770 camera, active warp control 6 and the loaded
  E025 tall shaft and right-pipe terrain. Confirm the older
  E131 release and all ordered movement updates.
- Compare all independent horizontal masks from that exact
  7629 release, including contact checks. Then use the actual
  7617 support, compare every effective ordinary ground
  direction and B input before the first dry 7629 run-off,
  and repeat the same ordered descent through 7657. No fresh
  A, floor reentry or east-wall turn. Retain trajectories at
  X944.0625 or farther west at the first Y128 right-pipe
  support, raw −24. Keep directions, forces and sixteenths
  exactly. Budget eight million checks and 220,000 exact
  states per layer for the wider comparison, and up to
  300,000 checks for the measured-release-only arm.
- Pin up to two improved support movies through the first
  right-pipe landing from the original start. Preserve both
  ports, command bytes and the independent direction pairs.
  At the favorable E486 X940.5 cutoff, verify actual Down
  on 7710, playable 8-1 on 7912 and calibrated axe timing.
  Keep bulk evidence under ignored local E538.

### Adjacent releases with the same original 7617 prefix

The 7629 branch reproduces the same four landing forces
and the same X as the fixed early release. Keep the pinned
7617 branch and compare first dry releases immediately on
either side of that date. For 7628 require a 7656 X at or
west of the E197 X951.5 support and raw −24, a stronger
westward speed than the archived −14. For 7630 require the
E534 7658 comparator X941.3125 or farther west, raw −24.
Use the same ground and air effects, depth, pipe and camera
checks. Allow eight million moves and 220,000 states per
layer per date. Pin at most one qualifying witness per date
through first support. A farther-west or faster support
will be scored separately from the 7710 latch.

## Results

The original-start E131 control matches all 38 shared RAM
samples and all 40 ordered movement updates. Its 7617
root is **X934.5625, raw 40, force 44**, 5/16 pixel east
of E534's E278 root.

The measured 7629 release takes 3,196 checks and reaches
four force phases at X944.0625 on 7657. The earlier ground
comparison takes 4,294,278 checks and reproduces exactly
the same X and four force phases.

| First release | Support frame | Best support X at raw −24 | Exact checks |
| ---: | ---: | ---: | ---: |
| 7628 | 7656 | 948.6875 | 4,624,868 |
| 7629 | 7657 | 944.0625 | 4,294,278 |
| 7630 | 7658 | 941.3125 | 7,278,263 |

The new [7656 support movie](candidates/west-support-7628-from-7617.fm2)
leaves the roof on 7628 at **X957/Y32, raw +19, facing 3,
force 32**. It lands on the right pipe at **X948.6875/Y128,
raw −24 and force 64**. That is one update earlier than
E131's clean fall and 2.8125 pixels west of E197's
same-date support, with 10 more raw units of westward
speed. Original-start FCEUX matches all 39 ordered
updates and preserves camera X770 and warp control 6.

Giving two raw units of westward acceleration per update
up to the running cap projects X817.1875 on 7710 from the
new 7656 support. E197's same-date baseline projects
X826.25. The measured 7657 route still has the stronger
return allowance. The new 7656 support stays 4.25 pixels
east of the X812.9375 mouth under this projection. The
7658 comparison ties the existing E534 support. Neither
new route qualifies for an early pipe or timing replay.

[Compact evidence](evidence.json)

```sh
set -o pipefail
experiment=experiments/E538-four-two-earlier-clean-drop-positions
python3 -B "$experiment/early.py" --play | diff -u "$experiment/evidence.json" -
```
