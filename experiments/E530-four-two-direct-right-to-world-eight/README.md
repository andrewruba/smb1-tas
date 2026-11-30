# E530 · Jump directly from the right pipe to World 8 in 4-2

Use R000 for timing. The verified 7161 source and E518's fixed
return latch World 8 on 7711, one update past the boundary for
playable 8-1 on 7912. E471 tries short first jumps and scores a
renewed jump from the middle pipe. E486 grants arbitrary
ordinary horizontal preparation and finds X815.1875 at best on
7710 from the closest measured support. The early mouth ends
at X812.9375.

A longer first jump may carry full westward pace above the
middle pipe or hit the roof underneath and descend in the gap
between the middle and left pipes. Check whether one ordinary
first jump can directly pass the middle support, and measure
the closest correct entry. Keep a separate 7710 comparison so
a change in shape or local height is scored independently of
frame-rule progress.

## Bounds

- Authenticate the E442 7657, E471 7658 and E518 7659 right-pipe
  supports from their original-start replays and the E025 room
  terrain. Check stock head, feet and sides in order, and both
  X800/X816 warp mouth samples. Verify each unchanged return.
- From each support, compare a first A edge one to 13 updates
  later, held for 6–32 updates with continuous Left after
  launch. Retain the first two measured restart inputs before
  the launch when applicable, use Left+B elsewhere, and make
  separate dedicated Down trials on 7710–7714. Compare at most
  1,053 modeled schedules and 120,000 ordered movement steps.
  Record the first middle-pipe or left-pipe support, the deepest
  clean pass of the middle before support, and the actual
  alignment at each Down attempt. A new direct path must keep
  live play and camera X770 with warp control 6.
- Test up to six model-selected movies through 7714, within
  25,000 native advances including restored controls. Prefer a
  correct earlier latch, then the best actual middle-free
  return or the last head-limited diagnostic. Preserve both
  ports, commands and simultaneous directions in the original
  prefix and throughout unchanged inputs. Pin one novel direct
  return or the strongest diagnostic in original-start FCEUX.
  Only an actual 7710 World 8 latch qualifies for separate
  7912 playable and calibrated displayed-axe verification.

### Match the direct return to the next mouth update

The first direct comparison from E518 approaches the 7712 mouth
at X813.0625 with Down, two sixteenths east of its edge. Keep
that measured 7659 support and the new direct-jump form. Replace
one of the ordinary ground inputs on 7660–7670 with another
horizontal/B combination. Keep the remaining restart inputs as
in the first grid. Compare first A on 7670 or 7671, held 16–20
updates, and dedicated Down on 7710–7713. Allow 800 modeled
schedules and 50,000 movement updates, then up to two changed
tapes and one restored control within 8,000 native advances.
Pin the strongest actual earlier direct latch in original-start
FCEUX. The frame-rule gate stays 7710.

The selected direct tape latches on 7712. Verify that one original
movie through 7940 and record its first playable 8-1 update,
using the same transition checks as the pinned regular return.

## Results

The ordered movement check matches the three original-start
controls. The first comparison completes 1,053 schedules in
52,926 model steps. It observes 622 underside head contacts,
719 passes beyond the middle pipe while level with or above
its mouth, and 97 direct left-pipe supports. All 97 first take
Down on 7713. Six changed tapes and three restored controls
take 23,646 native advances and agree with the modeled
contacts. Original-start FCEUX matches 56 native samples
for the E518 direct A18 witness. It reaches the left pipe
on 7706 at X828/Y128 and enters World 8 on 7713.

The one-row comparison completes 735 schedules in 41,823
model steps. Sixty reach World 8 on 7712. The
[retained movie](candidates/direct-world-eight-7712.fm2)
uses **Left on 7661**, replacing the original Right, and
starts Left+B+A on 7670 for 16 updates. With the same
launch date and hold as the comparison control, this
change carries **12/16 pixel** of westward progress to
7710 and advances the direct route's Down latch from
7713 to 7712.

| Frame | X | Y | Event |
| --- | ---: | ---: | --- |
| 7688 | 872.25 | 60 | Head hits the roof underside |
| 7697 | 849.75 | 88 | Both feet west of the middle pipe, airborne |
| 7707 | 824.75 | 128 | First support on the World 8 pipe |
| 7710 | 817.25 | 128 | Grounded, raw −40 |
| 7712 | 812.3125 | 128 | Dedicated Down enters World 8 |
| 7933 | | | First playable 8-1 update |

The selected follow-up and restored native tape use 7,824
advances. Original-start FCEUX matches all 56 shared RAM
samples and verifies playable 8-1 on 7933. The direct
route stays 2.0625 pixels east of E518 on 7710. The
ordinary two-jump route still reaches World 8 earliest
on 7711. Neither direct grid saves the frame rule.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E530-four-two-direct-right-to-world-eight
python3 -B "$experiment/direct.py" --play | diff -u "$experiment/evidence.json" -
```
