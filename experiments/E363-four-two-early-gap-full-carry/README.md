# E363 · Carry the six-frame-earlier 4-2 gap landing through the shelf

E311 reaches the correct source pipe on 7161, the World 8 pipe on
7711 and playable 8-1 on 7933. The comparable earlier route needs
source destination 47/0 by 7160, World 8 by 7710 and playable 8-1 by
7912. The calibrated displayed axe resolves any full-run comparison.

E344 pins a deep eastward foot at X469.125/Y120 and camera X357 on
6788. Three archived native routes reach the Y128 floor by 6790.
That is six updates earlier and four camera pixels farther west
than E349's ordinary floor starts. E344's strongest retained 6843
restart reaches X560.3125 with 119 camera pixels. A second turn against
the brick face or a different jump after temporary support may
extend the held camera while using the earlier floor's travel time.

## Bounded comparison

1. Use E344's pinned original-start `upper-gap-contact.fm2` on 6788
   and up to three distinct earlier floor roots from the hashed
   E344 gap archives, on or before 6790. Verify each actual movie and
   complete archive receipt. Compare E349's checked ordinary player
   step with the available samples from each root. The archived
   roots should share the X480 wall and shelf terrain. Review the
   source `ScrollHandler`, `JumpSwimSub`, `DoFootCheck` and
   `DoPlayerSideCheck`. Preserve the real foot-before-side order,
   collision bits, cache and previous A state. Keep loaded terrain
   separate from any unmodeled head mutation or coin interaction.
2. Search exact controller movement through 6843, including fresh
   A from every checked floor, independent air directions, and
   E349's grounded classes. Preserve simultaneous directions. Use
   the E349 generous running and camera bound to prune states that
   cannot reach X564.125 at raw 40 with 132 integer camera pixels.
   When the current hold is insufficient, require time for an
   ordinary speed-resetting collision and recovery to cap. Admit
   only states inside the verified flat tile buffer and count
   mutable or otherwise unsupported contacts separately. Limit
   each root to 12 million movement advances and 450,000 retained
   states per layer. Report complete or interrupted roots explicitly.
3. Replay up to four distinct joint qualifiers using the local
   native harness with the original movie prefix, both controller
   ports and all commands preserved. Recheck the earlier source
   entry and 47/0 through the descent. Independently verify any
   new split and complete run from power-on in pinned FCEUX. Keep
   unselected movies and raw observations under ignored
   `local/experiments/E363/`.

## Result

The original-start FCEUX foot and all three native floor roots match
15 modeled updates each. The native archive gives three distinct
grounded Y128 states on 6790. All have camera X357, raw speed zero
and the 16-update hold. The pinned foot control touches the excluded
coin at X464/Y192 on 6804. All four modeled comparisons lose the
necessary pace or camera condition before that point.

| Starting state | Modeled movement checks | Largest layer |
| --- | ---: | ---: |
| Pinned inward foot on 6788 | 960,176 | 47,091 |
| Early floor at X469.125, first archived state | 383,248 | 22,383 |
| Early floor at X469.25 | 390,376 | 24,183 |
| Early floor at X469.125, second archived state | 383,000 | 22,373 |

After **2,116,800** movement checks, no ordinary branch remains at
the end of the 6798 update. No limit interrupts the comparison, and
no retained branch reaches a mutable head or unsupported tile
contact before the pace and camera checks eliminate it. The result
covers the measured early gap starts. It supplies no 6843 candidate
or earlier source-pipe timing replay.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
mkdir -p local/experiments/E363
python3 -B experiments/E363-four-two-early-gap-full-carry/gap.py screen \
  > local/experiments/E363/screen.json
python3 -B experiments/E363-four-two-early-gap-full-carry/gap.py report \
  | diff -u experiments/E363-four-two-early-gap-full-carry/evidence.json -
```
