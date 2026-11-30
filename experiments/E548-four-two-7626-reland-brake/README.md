# E548 · Couple the later airborne roof reland to the 4-2 brake

Use R000 for timing. E253 verifies a 7626 roof reland with
vertical fraction 192 and raw +31, then a 7656 right-pipe
support at X955.5625, raw −23. Its continuation varies only
three grounded inputs after already observed relands and then
holds Left. E543 varied earlier air inputs into a different
7625 reland. Earlier braking during the measured E253
flight could set up a slower lip release on 7627 or 7628.

## Bounds

- Authenticate the two pinned E253 controls, the intended
  7161 source prefix and both distinct relands from their
  common 7614 airborne root. Verify the loaded E025 roof,
  camera X770 and warp control 6. Match the stock signed
  vertical movement, feet and sides through 7656.
- Compare all four independent horizontal effects on
  7615–7626, keeping the released A and holding B. Require
  the first normal Y32 reland on 7626 with no side reset.
  Compare every distinct non-A grounded direction/B effect
  through the first ordinary 7627 or 7628 run-off. Then
  compare all four airborne effects through the first Y128
  right-pipe support, excluding the separately bounded east
  wall. On 7655 require X954.125 or less at raw −24, the
  pinned E543 comparator. On 7656 require X955.5625 or less
  at raw −24, which beats E253's speed on the same day.
  Score E538's X948.6875 on 7656 separately. Allow eight
  million movement steps and 220,000 states per layer per
  cohort.
- Replay up to two stronger support paths and a restored
  control in at most 8,000 native advances. Pin at most
  one meaningful fresh support from the original start in
  FCEUX, including both ports, commands and opposing input
  directions. A projected earlier World 8 requires actual
  Down by 7710, playable 8-1 on 7912 and the calibrated
  axe. Keep bulk traces under ignored E548.

### Measure carry under matching return inputs

The selected support is 18/16 pixel west of E253 and has one
more raw westward speed unit. Give both supports a common
Left+B return with one A16 or A17 on 7672–7675. Compare
the 7710 position and try Down on the first update when
both paths can use the correct left pipe. Limit this to 16
modeled trajectories and 1,300 moves through 7724. Pin one
matched pair from the original start and retain the new
movie if the upstream gain survives. The timing comparison
keeps the required 7710 latch unchanged.

The common replays show a grounded candidate at the 7716
mouth. Compare a single dedicated Down on 7716 in that
new movie, preserving every other row. Pin that one
original-start replay through 7724. Check actual World 8
and compare to the 7717 matched control.

## Results

The two authenticated E253 controls match 84 modeled
updates. The airborne comparison takes 10,500 checks
and reaches 1,199 distinct actual 7626 roof reland poses.
The 7627 run-off cohort completes 112,902 moves with
no 7655 support at or west of E543's X954.125 at raw −24.
The 7628 cohort completes 718,964 moves and gives 17
supports at or west of the E253 comparator at raw −24.

The [retained movie](candidates/earlier-brake-world-eight-7716.fm2)
uses Left+B on 7615–7616 and returns to Right+B on
7622–7626. It relands at X954.4375/Y32 with raw +39
on 7626. The rightward run-off on 7628 starts at
X957.3125, raw +22 and facing 3. The changed tape
and restored control take 7,740 native advances.
Pinned FCEUX agrees with all 43 shared RAM samples
through right-pipe support. The new landing is 18/16
pixel farther west and one raw speed unit faster
than E253's.

The matched single A16 on 7673 carries **31/16 pixel**
of westward progress to 7710 and accepts a common Down
on 7717. Both original-start FCEUX replays agree with
all 61 modeled post-support updates through that latch.
The selected tape also accepts a dedicated **Down on
7716** at X812.4375 in separate pinned playback.

| Checkpoint | E253 with common return | E548 |
| --- | ---: | ---: |
| Right-pipe X on 7656 | 955.5625 | 954.4375 |
| Right-pipe raw speed | −23 | −24 |
| X on 7710 with common inputs | 829.3125 | 827.375 |
| Verified World 8 latch | 7717 | 7716 |

The favorable projection from the new support is
X822.9375 on 7710. E538 remains farther west on 7656
at X948.6875 with the same raw speed. No frame rule
is saved by the E548 route.

[Compact evidence](evidence.json)

```sh
set -o pipefail
experiment=experiments/E548-four-two-7626-reland-brake
python3 -B "$experiment/edge.py" --play | diff -u "$experiment/evidence.json" -
```
