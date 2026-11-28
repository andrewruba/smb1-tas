# E139 · Use a two-update hop on the 8-4 turnaround

R000 latches the water pipe on 16549, starts playable water on
16719, and reaches the axe in 17,868 displayed frames. A latch
by 16548 is the first timing gate. Measure the real water split
and independently replay any improvement from power-on through
the displayed axe and ending.

E120 tests two-update turn hops with continuous Left through
the air. E134 allows independent Left and Right on the
one-update hop, and E133 covers the three-update hop from one
starting pose. The two-update hop can give one more aerial
update to reach camera 3345 than the one-update hop. Unlike a
longer hold it can still allow several grounded Left+B updates
before the high return jump. A Right or neutral interval near
the peak can change the camera crossing without committing to
the same full outward and return travel.

Reconstruct E120's 32 capped-force phases and four initial brake
starts 16490–16493 from the original R000 starting movie. Take
the exact observations at 16501. This is 128 declared histories,
including the unchanged prefix control, plus the harness's
parent and restored control. Retain branch poses on the Y128
floor in the fish room with the ordinary side collision mask.

The model uses the existing `X_Physics`, `ImposeFriction`, and
`ScrollHandler` models from E134. Test the six E120 preparations
from 16502, then one fresh jump holding A for exactly two
updates. For a positive cache below 16, 16–24, or at least 25,
the source jump force gives the first descending floor overlap
22, 24, or 22 updates after takeoff, respectively. Before
grounding try all four horizontal masks on each update. After
grounding try all eight combinations of Left, Right and B
through 16532. For identical X and movement state within each
floor-frame group, retain the greatest camera position through
3345. Preserve a corresponding original controller history.

Use E134's relaxed remaining-distance screen and its eight-pixel
margin. The gate is X3404.9375 or farther west on 16548. Use at
most one million states per layer and 30 million transitions per
floor group. Retain the best eight distinct terminal poses per
floor group for native playback. Verify actual loaded destination
2/0, floor timing, position and raw speed. Any real state meeting
the relaxed gate earns a separately defined return test. The
model covers ordinary movement and the specified turn geometry.

Keep raw output under ignored `local/experiments/E139/`. The
game, reset commands and second controller stay as recorded.

```sh
python3 experiments/E139-eight-four-two-update-turn/turn.py outbound
python3 experiments/E139-eight-four-two-update-turn/turn.py screen
python3 experiments/E139-eight-four-two-update-turn/turn.py replay
```

## Observations and replay

All 128 outbound histories give a qualifying initial floor
pose. Their four modeled takeoff and landing groups evaluate
39,366,444 transitions. Two groups reach the destination gate,
with 111,181 modeled terminal positions and movement states.
None retains leftward raw speed 25 on 16532 or passes the
relaxed reach limit on 16548. All 16 selected histories match
the modeled landings, terminal movement and actual game
destination in native playback.

The [best two-update hop](candidates/early-floor.fm2) loads
destination 2/0 on 16515 and lands on 16527 at X3450.3125/Y128
with raw speed −18, four updates before R000's landing. On
16532 Mario is X3443.625/Y128 at raw −23. Even with two raw
speed units added leftward per subsequent update and immediate
use of the resulting displacement, the projected X on 16548
is 3407.625. The last eligible mouth position is 3404.9375,
a remaining **2.6875 pixels**.

Pinned FCEUX 2.8.0 independently replays the selected history
from power-on. All 32 samples in the observation window agree
with native playback across the full 2 KiB of game RAM. No
selected two-update hop earned a return-jump continuation.
There is no water or displayed timing gain. See the [compact
evidence](evidence.json) for hashes and group counts.

```sh
cp experiments/E139-eight-four-two-update-turn/candidates/early-floor.fm2 local/experiments/E139/near.fm2
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie local/experiments/E139/near.fm2 \
  --out local/experiments/E139/fceux-near-repeat --start 16501 --end 16532
```
