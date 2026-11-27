# E102 — Shift the first 8-4 wall landing by one frame

R000 enters the raised pipe on 16184, starts playable fish-room control
on 16354, and finishes at 17,868 displayed frames. E017's closest Down
input on 16183 reaches X2435.9375. The mouth needs X2436–2444 with a
valid foot landing. The goal is actual earlier fish-room control and a
full original-start FCEUX replay with an earlier displayed axe.

E018 verifies that Right+Down survives the input filter if the update
starts airborne. A five-update walljump from the usual 16164 takeoff
starts descending early enough to ground on 16182. Six A updates can
stay airborne through the 16184 pipe latch. Shift the first actual
Y96 wall support from 16163 to 16164 and use a fresh A on 16165. This
could shift the five-update arc onto the 16183 landing. The original
horizontal recovery first presses Right on 16166, leaving room to
shift the A press without necessarily losing a Right update.

Waiting an extra update after the ordinary wall support can erase its
running jump cache. Instead tune the preceding coast and brake. The
verified `DoFootCheck` uses the feet at X+3 and X+12, and `LandPlyr`
accepts the low four bits of Y below 5 on a descending update.
`ImpedePlayerMove` may clear actual speed while preserving cached speed.
Score the actual first support, not just the time of a pressed A.

Branch after 16134 of the [E017 near-miss movie](../E017-acceleration-physics/wall/candidates/pipe-one-sixteenth-short.fm2).
Start the usual jump on 16135 and hold A for 23–29 updates. End the first
Right phase on 16144, 16145, 16146 or 16147, using neutral from that row.
Separately apply one to four Left updates starting 16154–16160. Preserve
scheduled A until its chosen release. Observe through 16165. The 784
controller histories use the unmodified PRG0 ROM, inherit the original
power-on and controller 2, and read emulator state for scoring. Retain
an original-start movie and exact state for each viable first 16164
Y96 support. Keep the normal baseline and restore controls.

```sh
python3 experiments/E102-eight-four-delayed-wall-landing/support.py
```

Raw observations and unselected replays stay in `local/experiments/E102/`.

## Results

The first 784 histories completed with no milestone rows because the
measurement expected entrance page 1. The full observations show the
parser has already loaded entrance 12 at the raised pipe. Those rows
show 72 grounded Y96 supports with running cache on 16164. Repeat the
same rows with the corrected watcher and keep the two archives. The
experiment still distinguishes the current room by Mario's page 9.

[Selected measurements](results.csv).

The corrected scout finds 72 delayed running-cache supports. In all 72,
Mario is still airborne on 16163 and grounds at Y96 on 16164. There are
24 distinct combinations of X, force, cache, facing and collision fields.
Actual speed is zero and cached speed ranges from 33 to 36. The earliest
pose starts at X2419.1875 and the deepest reaches X2420.1875.

### Fresh jump and the pipe latch

Use one original-input representative for each of those 24 measured
states. Jump on 16165 using A alone or A with Right, Left, or Left+Right.
Hold A for four, five or six updates, starting continuous Right on
16166–16169. Follow the usual Left+Right on 16175–16179 and Right+B on
16180–16182. Try Down alone or Right+Down+B on 16183, then Down alone
on 16184–16185. Three 768-history batches verify the actual pipe and
fish-room transitions through 16420. Read before and after the 16183
update to identify an airborne landing independently of timing.

```sh
python3 experiments/E102-eight-four-delayed-wall-landing/landing.py 0
python3 experiments/E102-eight-four-delayed-wall-landing/landing.py 1
python3 experiments/E102-eight-four-delayed-wall-landing/landing.py 2
```

### Joint ground-state check

E017 tested its changed force residues with a fixed early recovery or a
four-update late ground grid. E018 enumerated all four earliest ground
updates from its stock 16174 landing and then modeled their late tails.
Use the archived alternative force, facing and landing observations
from both studies as additional ground starts. Select live, grounded
Y64 with collision mask 255 on each archived frame 16174–16178.
`model.py` uses the previously validated E017 movement step and tries
all eight horizontal/B masks through 16182, then Down alone on 16183.
Merge only identical model movement and X states within each frame.
Discard states outside X2420–2444.9375 or those whose remaining maximum
speed gain cannot reach the known near miss. This mathematical screen
retains its input provenance and does not simulate new collision paths.
Any prediction at X2436 or farther earns real emulator input verification.

```sh
python3 experiments/E102-eight-four-delayed-wall-landing/model.py
```
