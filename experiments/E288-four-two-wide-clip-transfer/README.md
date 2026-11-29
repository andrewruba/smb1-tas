# E288 · Carry the wider 4-2 recovery to the final source pipe

The E286 wider route gains 7/16 pixel while retaining 133 integer
camera pixels on 6843. It reaches X563.0, behind the original remake's
X563.5 with 132 camera pixels. The E210 ordinary approach requires
the equivalent of X564.125 on 6843 to enter a frame early. The E286
original-start replay observed only through 6843. It remains unknown
if the wider lead carries into the actual approach, or changes a
collision or the final camera position in a way the arithmetic
comparison did not include.

## Starting states and comparison

Pin the exact three complete R000-category controller histories
from E236, E265 and E286 and their archived full-RAM observations
on 6843. The wide candidate differs from its parent only by an
additional Right at 6814. Both wider movies carry the remake's
suffix. Their inputs after 6798 are identical to the remake outside
that single added Right. In the original source entry, zero horizontal
scroll on the Down update preserves 47/0. One unit of positive saved
scroll can advance the camera repeatedly after the latch, changing
that destination if the parser reaches the later record.

Replay each exact movie from power-on in pinned FCEUX and log all
2 KiB of RAM from 6843 through 7940. The three replays advance at
most 23,820 updates. Check the matched state on 6843, where position
or camera separation changes later, the 7152 approach, saved scroll
and destination during any latch, arrival in the intended 4-2 warp
room, the World 8 pipe and first playable 8-1. Use the existing
read-only FCEUX observer because the public title prefix diverges
in the native harness. Preserve all inputs and movie commands.

The main score is playable 8-1 relative to R000 on 7933. An earlier
correct destination or a distinct near-mouth position that can
satisfy the observed earlier source constraint earns a separately
defined controller follow-up. Run the calibrated full timing check
on the E286 movie if it reaches playable 8-1 with the inherited
suffix. This experiment introduces no further edits to the movies.

## Verified result

All three power-on replays match their archived full RAM at 6843 and
continue through 7940. The wider candidate keeps the full 7/16-pixel
lead over its parent through 7150 and reaches X1335.4375 on 7152,
half a pixel ahead of that parent. It is grounded at raw speed 39
with 133 integer pixels of camera separation on 7152. The remake
is half a pixel farther east on that update.

| Movie | X on 7160 | Source latch | Camera and saved scroll at latch | Playable 8-1 |
| --- | ---: | ---: | --- | ---: |
| E236 remake | 1348.0625 | 7161 | 1216, 0 | 7933 |
| E265 wide parent | 1346.6875 | — | — | — |
| E286 wider shelf | 1347.5625 | 7161 | 1215, +1 | — |

The wider candidate reaches X1348.4375 and takes the pipe on 7161,
one camera pixel farther west than the remake. Its stored +1
continues through the descent. Destination 47/0 changes to 66/8
on 7164, at camera 1218, and the wrong underground room appears
on 7235. The wider parent's inherited Down leaves Mario short of
the mouth. The new input therefore carries a measurable position
advantage to an actual pipe entry. The movie earns no earlier
source or calibrated finish timing.

```sh
python3 -B experiments/E288-four-two-wide-clip-transfer/compare.py check
for seed in remake parent wide; do
  python3 -B experiments/E288-four-two-wide-clip-transfer/compare.py play --seed "$seed"
done
python3 -B experiments/E288-four-two-wide-clip-transfer/compare.py report \
  | diff -u experiments/E288-four-two-wide-clip-transfer/evidence.json -
```
