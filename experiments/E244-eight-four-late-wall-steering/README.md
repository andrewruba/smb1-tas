# E244 · Vary every steering update from the later 8-4 wall footing

R000 enters the raised pipe on 16184 and starts playable fish room
on 16354. It finishes on displayed axe frame 17,868. The one-frame
target is the actual raised entry by 16183 and playable fish room by
16353, followed by original-start pinned FCEUX timing through the axe.

E129 and E155 found no earlier entry from the ordinary 16163 Y96
foothold, including 14,592 hypothetical subpixel and force phases.
E102 measured 24 different first Y96 supports on 16164 with running
cache. Their fixed returns included genuine airborne Down on the
deadline, reaching X2433.8125 for a mouth that starts at X2436.
Varying the steering through the whole jump can change the second
wall contact and acceleration without changing the falling schedule.
On an actual landing that begins airborne, the verified control
filter permits Down with Right. From ground it clears Down when
the horizontal direction is also held.

## Measured and relaxed starts

Use the exact E102 controller paths through 16164 and confirm their
first landing against the f16163 observations. Reuse the E155 verified
small-player movement, probes and collision order around the raised
pipe. Require its original 80 checked updates and the pinned E102
delayed-airborne movie to agree with the model in this window.

From each start press fresh A at 16165 for one through six updates.
On each airborne update independently choose neutral, Right, Left or
both. On ground after the jump choose any of those directions with or
without B. On 16180–16183 separately try effective Down alone or
combined with steering if the update starts airborne. Up and B are
included on the entry comparison. Detect actual Y64 landing and both
pipe tiles, and score position at effective Down independently of
the latch. Merge only identical movement and collision states in
the same frame and hold schedule. Prune only when the model's
relaxed forward motion cannot improve the measured E102 cutoff.

Separately grant ordinary stopped first supports on 16164 at every
sixteenth from X2419 through X2420.4375, all force multiples of four,
all three nonzero facings and both running-flag values. Grant cache
40, rightward movement, right side blocked and timer zero. For the
ordinary right-moving west-edge arrival, a pose still outside the
side check on 16163 is at most X2418.9375. The next cap step and
one-pixel west correction give X2420.4375. The relaxed roots test
this approach family only and are never loaded into the emulator.

The measured arm allows four million modeled advances. The relaxed
arm allows five independent partitions of up to five X values, up
to four million advances per partition. The live cap is 350,000 states
at a frame. Report any incomplete group. Replay up to four leading
measured paths in the bounded native harness through 16365. Repeat
the best live route from power-on in pinned FCEUX, even if its entry
ties or trails R000. An earlier actual latch earns a separately timed
continuation to the axe.

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E102-eight-four-delayed-wall-landing/candidates/delayed-airborne-landing.fm2 \
  --out local/experiments/E244/fceux-delayed-control-001 --start 16164 --end 16183
python3 -B experiments/E244-eight-four-late-wall-steering/late.py check
python3 -B experiments/E244-eight-four-late-wall-steering/late.py screen
python3 -B experiments/E244-eight-four-late-wall-steering/late.py replay
```

Keep exhaustive model, replay and save output under
`local/experiments/E244/`.

## Verified result

The model matches the 80 existing E155 updates and all 19 additional
updates of the delayed E102 replay. The 24 measured starts complete
41,840 modeled advances. The 9,216 hypothetical phases complete
7,801,736 more. The closest hypothetical position with effective
Down is X2434.1875, still 1.8125 pixels short.

All four selected measured paths replay in the native game. Pinned
FCEUX verifies the [leading controller movie](candidates/late-steering.fm2)
from power-on and matches 22 native frame snapshots plus both transition
observations. Mario reaches X2434.0625/Y64 on 16183 with effective Down,
a quarter pixel farther than E102's fixed late route. He is already
grounded before that update. Entry occurs on 16185 and playable fish
room starts on 16355, one frame after R000. The earlier ordinary
foothold in E129 retains its 1/16-pixel miss as the stronger route.

[Compact evidence](evidence.json)

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E244-eight-four-late-wall-steering/candidates/late-steering.fm2 \
  --out local/experiments/E244/fceux-leading-001 --start 16164 --end 16365
python3 -B experiments/E244-eight-four-late-wall-steering/late.py report \
  | diff -u experiments/E244-eight-four-late-wall-steering/evidence.json -
```
