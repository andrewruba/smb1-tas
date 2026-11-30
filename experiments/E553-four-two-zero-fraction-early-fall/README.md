# E553 · Turn the zero-fraction 4-2 fall earlier

Use R000 for timing. E538's first 7656 right-pipe support
at X948.6875 uses the ordinary fast fall signature. E543 and
E548 vary later air-to-roof relands with that signature.
E162's actual zero-fraction fall lands one update later
for the same roof release date. Its pinned clear drop
already has X937.75/raw −24 on 7659, with Y127 one pixel
above support. An earlier slower-braked lip crossing and
its additional airborne update could produce a different
first support instead of just changing the landing force.

E162 first varies ground from its measured 7620 cap roots
and steers below Y56 with fixed Left. E345's later exact
zero-fraction comparison targets the earlier World 8 mouth.
This comparison measures smaller actual support changes
from a pinned prefix before 7620.

## Bounds

- Authenticate the E162 original-start zero-fraction roof
  and clear-drop controls. Check the intended 7161 source,
  loaded roof and pipes and both dry fall signatures.
  Match stock ordering of the feet and sides on the
  observed clear fall. Use the actual zero-fraction support
  at 7617, cap X934.5625, as the only new origin.
- Compare all distinct ordinary non-A ground inputs from
  7618 through first east run-off on 7627, 7628 or 7630.
  Then use all four independent airborne horizontal
  effects through the first Y128 right-pipe support,
  excluding the separately bounded east wall or another
  roof reland. Test raw −24 on 7656, 7657 or 7659.
  Compare X951.5 on 7656 against the E197 diagnostic
  and score E538's X948.6875 independently. Use X944.0625
  on 7657 against E131 and X937.75 on 7659 against E122.
  Allow eight million movement steps per release and
  220,000 exact states per layer, with explicit limits.
- A stronger physical support earns one controller tape
  and a restored comparison through 7659 in up to 8,000
  native advances, then one pinned power-on replay.
  Check any retained small gain against the 7710 mouth
  projection. A contender reaching the gate needs actual
  Down by 7710, playable 8-1 on 7912 and calibrated axe
  timing. Preserve both ports, commands and opposing pad
  inputs. Keep bulk output under ignored E553.

### Compare the same zero-fraction route one update earlier

After the three stricter comparison windows close, give
the 7630 release a landing window 15/16 pixel wider. E162's
observed X936.25/frame-7660 support projects X814.75 at
raw −24. An otherwise comparable 7659 support at
X938.6875 or farther west would improve that projection
by at least 1/16 pixel. Use the same measured origin,
release and ordered inputs, with eight million moves and
220,000 states per layer. A survivor earns the previously
bounded physical pin.

## Results

The original-start archives confirm the measured 7617
root at X934.5625/Y32, raw 40, horizontal force 232 and
vertical fraction zero. The ordered calculation matches
40 clear-drop updates in E162. Its 7659 X937.75 pose is
still airborne at Y127. It reaches actual Y128 support
on 7660 at X936.25 and raw −24. The E538 comparator
already has actual Y128 support on 7656.

| Release | Target support | Maximum X at raw −24 | Exact checks | Supports |
| ---: | ---: | ---: | ---: | ---: |
| 7627 | 7656 | 951.5 | 1,162,676 | 0 |
| 7628 | 7657 | 944.0625 | 1,730,643 | 0 |
| 7630 | 7659 | 937.75 | 5,225,725 | 0 |
| 7630 | 7659 | 938.6875 | 6,342,915 | 0 |

All four comparisons finish within their limits. The
zero-fraction control gives a different physical fall
profile, but moving its release one update earlier
cannot carry the measured origin to a support that
improves the existing zero-fraction return projection.
No new controller path qualifies for a changed replay.
The result covers this measured root and the dated
ordinary run-offs in the table.

[Compact evidence](evidence.json)

```sh
set -o pipefail
experiment=experiments/E553-four-two-zero-fraction-early-fall
python3 -B "$experiment/zero.py" --play | diff -u "$experiment/evidence.json" -
```
