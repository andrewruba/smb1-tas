# E561 · Compare a sixteenth of westward position on the 7659 support

Use R000 for timing. E518's intended 7161 source reaches
the right pipe at X937.75/Y128 on 7659, raw −24, then
latches World 8 on 7711. E538 changes the earlier 7628–7630
release dates. E553 tests the separate zero-fraction fall.
E556 tunes a later measured support on 7660. E345's
earlier exact roof comparison requires enough return pace
for 7710. That cutoff can omit smaller actual support
improvements.

Start at two actual full-speed earlier roof poses on 7615.
E132's nearest-support movie has force 64 and uses a
B-only preparation on 7620. E345's independent
facing-three route has force 120 and a different turn.
Both reach the same actual 7659 support. Starting before
their fixed later prep might set up a slower 7631
run-off or a different near-lip collision.

## Bounds

- Authenticate the two original-start movies and the
  intended 7161 source prefix. Check their actual 7615
  roots, X770 camera, warp control 6, loaded roof and
  right pipe, and ordered ground and air updates to
  their 7659 cap support.
- From each 7615 root, vary every ordinary non-A
  ground effect to a first dry east release on 7631.
  Vary all four airborne horizontal effects through
  first Y128 right-pipe support on 7659 at raw −24.
  Exclude another roof reland and the independently
  bounded east wall. Require X937.75 or farther west
  to retain the pinned controls. Count actual support
  positions and force states separately. Allow eight
  million ordered moves per origin and 220,000 states
  per layer, with limits reported.
- A 1/16-pixel position improvement earns up to two
  power-on FCEUX tests with their exact controller
  histories. Carry a new support with the unchanged
  E518 return when its movement phase matches. Compare
  X on 7710, actual World 8 and playable 8-1. An early
  7710 latch needs playable 8-1 on 7912 and the
  calibrated displayed axe. Preserve both ports,
  commands and simultaneous directions. Keep bulk
  results under ignored E561.

### Finish the early ground comparison in position bitsets

Both initial passes reach their planned tuple width
on 7627, before the roof release. Preserve that receipt.
Keep the same exact position, full motion tuple, controls,
dated release and required support. Represent each X by
one bit spaced at one sixteenth per horizontal motion
tuple, and recover a ground input predecessor only for a
better physical support. Compare the overlapping layers
against the original pass. Allow 30 million represented
ground moves, 850,000 represented states per layer and
two million predecessor checks per origin. Then run the
same exact air model from the completed release set with
up to 12 million moves and 350,000 live poses per layer.
Keep any interrupted cohort explicit.

## Results

Both original-start archives match all 44 movement
updates from the proposed origin through the right pipe.
The earlier cap states share X929.5625/Y32, speed 40
and vertical fraction 248. Their horizontal forces are
64 and 120.

The tuple passes stop at their planned width on 7627.
The exact position bitsets reproduce all 12 overlapping
layers for each origin and complete through the right
pipe. Every trajectory counted below retains the exact
stock horizontal effects and ordered terrain probes.

| Origin | Represented ground moves | 7631 release states | Air moves | 7659 support X at raw −24 | Landing forces |
| --- | ---: | ---: | ---: | ---: | ---: |
| E132 | 18,964,515 | 82,823 | 955,164 | 937.75 | 14 |
| E345 | 18,491,580 | 82,505 | 953,412 | 937.75 | 14 |

All surviving first supports tie X937.75. The two sets
contain 21 distinct force residues at that X. E486
already grants all force residues at the same 7659
footing in its favorable return calculation. No new
support earns a changed movie or timing replay. The
result covers the two measured earlier cap roots and
the ordinary 7631 release.

[Compact evidence](evidence.json)

```sh
set -o pipefail
experiment=experiments/E561-four-two-frame-7631-sixteenth
mkdir -p local/experiments/E561
python3 -B "$experiment/sixteenth.py" --initial > local/experiments/E561/report.json
python3 -B "$experiment/sixteenth.py" --play | diff -u "$experiment/evidence.json" -
```
